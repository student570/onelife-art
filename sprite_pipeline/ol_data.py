from __future__ import annotations

import os
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image


@dataclass
class SpriteMeta:
    sprite_id: int
    tag: str
    multiplicative: bool
    center_x: int
    center_y: int
    tga_path: Path


@dataclass
class ObjectLayer:
    index: int
    sprite_id: int
    pos_x: float
    pos_y: float
    rot: float  # rotations in turns (1.0 = 360 deg, clockwise in OneLife)
    h_flip: bool
    color: tuple[float, float, float]
    age_min: float
    age_max: float
    parent: int
    invis_holding: bool = False
    invis_worn: int = 0
    behind_slots: bool = False


@dataclass
class ObjectDef:
    object_id: int
    name: str
    person: int = 0
    male: bool = False
    clothing: str = "n"
    num_slots: int = 0
    head_index: int = -1
    body_index: int = -1
    back_foot_indices: list[int] = field(default_factory=list)
    front_foot_indices: list[int] = field(default_factory=list)
    layers: list[ObjectLayer] = field(default_factory=list)


class OneLifeRepo:
    def __init__(self, data_dir: str | Path):
        self.data_dir = Path(data_dir)
        self.sprites_dir = self.data_dir / "sprites"
        self.objects_dir = self.data_dir / "objects"
        self._sprite_cache: dict[int, SpriteMeta] = {}
        self._object_cache: dict[int, ObjectDef] = {}

    def list_sprite_ids(self) -> list[int]:
        ids = []
        for p in self.sprites_dir.glob("*.txt"):
            if p.stem.isdigit():
                ids.append(int(p.stem))
        return sorted(ids)

    def list_object_ids(self) -> list[int]:
        ids = []
        for p in self.objects_dir.glob("*.txt"):
            if p.stem.isdigit():
                ids.append(int(p.stem))
        return sorted(ids)

    def get_sprite_meta(self, sprite_id: int) -> Optional[SpriteMeta]:
        if sprite_id in self._sprite_cache:
            return self._sprite_cache[sprite_id]
        txt_path = self.sprites_dir / f"{sprite_id}.txt"
        tga_path = self.sprites_dir / f"{sprite_id}.tga"
        if not txt_path.exists():
            return None
        first_line = txt_path.read_text(errors="replace").splitlines()[0].strip()
        parts = [tok for tok in first_line.split() if "=" not in tok]
        if len(parts) < 4:
            return None
        tag = " ".join(parts[:-3])
        mult = int(parts[-3]) == 1
        cx = int(parts[-2])
        cy = int(parts[-1])
        meta = SpriteMeta(
            sprite_id=sprite_id,
            tag=tag,
            multiplicative=mult,
            center_x=cx,
            center_y=cy,
            tga_path=tga_path,
        )
        self._sprite_cache[sprite_id] = meta
        return meta

    def load_sprite_image(
        self, sprite_id: int, override_dir: Optional[Path] = None
    ) -> Optional[tuple[Image.Image, float]]:
        """Return (RGBA Image, scale_factor_relative_to_original)."""
        orig_path = self.sprites_dir / f"{sprite_id}.tga"
        if not orig_path.exists():
            return None
        orig_img = Image.open(orig_path).convert("RGBA")
        if override_dir is not None:
            for ext in (".png", ".tga"):
                cand = Path(override_dir) / f"{sprite_id}{ext}"
                if cand.exists():
                    ov_img = Image.open(cand).convert("RGBA")
                    scale = ov_img.width / max(1, orig_img.width)
                    return ov_img, scale
        return orig_img, 1.0

    def get_object(self, object_id: int) -> Optional[ObjectDef]:
        if object_id in self._object_cache:
            return self._object_cache[object_id]
        txt_path = self.objects_dir / f"{object_id}.txt"
        if not txt_path.exists():
            return None
        lines = [l.strip() for l in txt_path.read_text(errors="replace").splitlines()]
        if len(lines) < 2:
            return None
        name = lines[1]
        obj = ObjectDef(object_id=object_id, name=name)

        cur: Optional[dict] = None
        layer_idx = -1

        def flush_layer():
            nonlocal cur
            if cur is None:
                return
            obj.layers.append(
                ObjectLayer(
                    index=cur["index"],
                    sprite_id=cur["sprite_id"],
                    pos_x=cur.get("pos_x", 0.0),
                    pos_y=cur.get("pos_y", 0.0),
                    rot=cur.get("rot", 0.0),
                    h_flip=cur.get("h_flip", False),
                    color=cur.get("color", (1.0, 1.0, 1.0)),
                    age_min=cur.get("age_min", -1.0),
                    age_max=cur.get("age_max", -1.0),
                    parent=cur.get("parent", -1),
                    invis_holding=cur.get("invis_holding", False),
                    invis_worn=cur.get("invis_worn", 0),
                    behind_slots=cur.get("behind_slots", False),
                )
            )
            cur = None

        for line in lines[2:]:
            if line.startswith("person="):
                obj.person = int(line.split("=", 1)[1].split(",")[0])
            elif line.startswith("male="):
                obj.male = line.split("=", 1)[1].split(",")[0] == "1"
            elif line.startswith("clothing="):
                obj.clothing = line.split("=", 1)[1].strip()
            elif line.startswith("numSlots="):
                obj.num_slots = int(line.split("=", 1)[1].split("#")[0])
            elif line.startswith("spriteID="):
                flush_layer()
                layer_idx += 1
                cur = {"index": layer_idx, "sprite_id": int(line.split("=", 1)[1])}
            elif cur is not None:
                if line.startswith("pos="):
                    px, py = line.split("=", 1)[1].split(",")
                    cur["pos_x"], cur["pos_y"] = float(px), float(py)
                elif line.startswith("rot="):
                    cur["rot"] = float(line.split("=", 1)[1])
                elif line.startswith("hFlip="):
                    cur["h_flip"] = line.split("=", 1)[1] == "1"
                elif line.startswith("color="):
                    r, g, b = line.split("=", 1)[1].split(",")
                    cur["color"] = (float(r), float(g), float(b))
                elif line.startswith("ageRange="):
                    a1, a2 = line.split("=", 1)[1].split(",")
                    cur["age_min"], cur["age_max"] = float(a1), float(a2)
                elif line.startswith("parent="):
                    cur["parent"] = int(line.split("=", 1)[1])
                elif line.startswith("invisHolding="):
                    parts = dict(kv.split("=") for kv in line.split(",") if "=" in kv)
                    cur["invis_holding"] = parts.get("invisHolding", "0") == "1"
                    cur["invis_worn"] = int(parts.get("invisWorn", "0"))
                    cur["behind_slots"] = parts.get("behindSlots", "0") == "1"
                elif line.startswith("headIndex="):
                    flush_layer()
                    obj.head_index = int(line.split("=", 1)[1])
                elif line.startswith("bodyIndex="):
                    flush_layer()
                    obj.body_index = int(line.split("=", 1)[1])
                elif line.startswith("backFootIndex="):
                    flush_layer()
                    vals = line.split("=", 1)[1]
                    obj.back_foot_indices = [int(x) for x in vals.split(",") if x and x != "-1"]
                elif line.startswith("frontFootIndex="):
                    flush_layer()
                    vals = line.split("=", 1)[1]
                    obj.front_foot_indices = [int(x) for x in vals.split(",") if x and x != "-1"]
            else:
                if line.startswith("headIndex="):
                    obj.head_index = int(line.split("=", 1)[1])
                elif line.startswith("bodyIndex="):
                    obj.body_index = int(line.split("=", 1)[1])
                elif line.startswith("backFootIndex="):
                    vals = line.split("=", 1)[1]
                    obj.back_foot_indices = [int(x) for x in vals.split(",") if x and x != "-1"]
                elif line.startswith("frontFootIndex="):
                    vals = line.split("=", 1)[1]
                    obj.front_foot_indices = [int(x) for x in vals.split(",") if x and x != "-1"]

        flush_layer()
        self._object_cache[object_id] = obj
        return obj
