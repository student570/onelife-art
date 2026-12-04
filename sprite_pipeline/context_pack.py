from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw

from assembler import render_character_ages, render_object
from ol_data import OneLifeRepo


def _make_sprite_preview(img: Image.Image, scale: int = 4) -> Image.Image:
    w, h = img.size
    up = img.resize((max(1, w * scale), max(1, h * scale)), Image.Resampling.NEAREST)
    # Checkerboard background so transparency is unmistakable
    bg = Image.new("RGBA", up.size, (235, 235, 235, 255))
    draw = ImageDraw.Draw(bg)
    step = 8
    for y in range(0, up.height, step):
        for x in range(0, up.width, step):
            if ((x // step) + (y // step)) % 2 == 1:
                draw.rectangle([x, y, x + step - 1, y + step - 1], fill=(215, 215, 215, 255))
    bg.paste(up, (0, 0), up)
    return bg


def export_sprite_packet(
    repo: OneLifeRepo,
    sprite_id: int,
    out_dir: Path,
    manifest_entry: Optional[dict] = None,
    max_hosts: int = 3,
) -> Path:
    """Export an Agent-ready redraw work packet for a single sprite."""
    meta = repo.get_sprite_meta(sprite_id)
    if meta is None:
        raise ValueError(f"Sprite {sprite_id} not found")
    loaded = repo.load_sprite_image(sprite_id)
    if loaded is None:
        raise ValueError(f"Sprite TGA {sprite_id} not found")
    orig_img, _ = loaded

    pkt_dir = out_dir / f"sprite_{sprite_id}_{meta.tag.replace(' ', '_')}"
    pkt_dir.mkdir(parents=True, exist_ok=True)

    orig_img.save(pkt_dir / "original_1x.png")
    _make_sprite_preview(orig_img, scale=4).save(pkt_dir / "original_preview_4x.png")

    # Find host objects if not supplied by manifest
    hosts = []
    if manifest_entry and manifest_entry.get("sample_hosts"):
        hosts = manifest_entry["sample_hosts"][:max_hosts]
    else:
        for oid in repo.list_object_ids():
            obj = repo.get_object(oid)
            if obj and any(l.sprite_id == sprite_id for l in obj.layers):
                hosts.append({"object_id": oid, "name": obj.name, "is_person": obj.person != 0})
                if len(hosts) >= max_hosts:
                    break

    # Render context sheet with target sprite highlighted
    panels = []
    for h in hosts:
        obj = repo.get_object(h["object_id"])
        # Pick an age where this sprite is visible
        age = 25.0
        if obj:
            for l in obj.layers:
                if l.sprite_id == sprite_id and l.age_min >= 0:
                    age = (l.age_min + min(l.age_max, l.age_min + 20.0)) / 2.0
                    break
        im, _ = render_object(
            repo,
            h["object_id"],
            age=age,
            render_scale=2.0,
            highlight_sprite_id=sprite_id,
        )
        panels.append((f"obj {h['object_id']}: {h['name']} (age {age:g})", im))

    if panels:
        max_h = max(im.height for _, im in panels)
        pad = 12
        hdr = 26
        total_w = sum(im.width for _, im in panels) + pad * (len(panels) + 1)
        sheet = Image.new("RGBA", (total_w, max_h + hdr + pad * 2), (255, 255, 255, 255))
        draw = ImageDraw.Draw(sheet)
        x = pad
        for label, im in panels:
            sheet.paste(im, (x, hdr + pad + (max_h - im.height)), im)
            draw.text((x + 4, 6), label[:36], fill=(20, 20, 20, 255))
            x += im.width + pad
        sheet.save(pkt_dir / "context_hosts.png")

    spec = {
        "sprite_id": sprite_id,
        "tag": meta.tag,
        "original_size": [orig_img.width, orig_img.height],
        "anchor": [meta.center_x, meta.center_y],
        "multiplicative": meta.multiplicative,
        "is_tinted": manifest_entry.get("is_tinted", False) if manifest_entry else False,
        "strategy": manifest_entry.get("strategy", "context_redraw") if manifest_entry else "context_redraw",
        "hosts": hosts,
        "constraints": {
            "lock_silhouette": True,
            "keep_white_bg_for_mult": meta.multiplicative,
            "keep_neutral_bright_gray_for_tint": bool(manifest_entry.get("is_tinted", False)) if manifest_entry else False,
        },
    }
    (pkt_dir / "spec.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    return pkt_dir


def export_object_packet(
    repo: OneLifeRepo,
    object_id: int,
    out_dir: Path,
    ages: list[float] = (0.1, 2.0, 8.0, 15.0, 25.0, 58.0),
) -> Path:
    """Export full object / character packet with multi-age sheet and layer breakdown."""
    obj = repo.get_object(object_id)
    if obj is None:
        raise ValueError(f"Object {object_id} not found")

    safe_name = obj.name.replace(" ", "_").replace("/", "_")
    pkt_dir = out_dir / f"object_{object_id}_{safe_name}"
    pkt_dir.mkdir(parents=True, exist_ok=True)

    if obj.person != 0:
        sheet = render_character_ages(repo, object_id, ages=list(ages), render_scale=2.0)
        sheet.save(pkt_dir / "character_ages.png")
        im_adult, boxes = render_object(repo, object_id, age=25.0, render_scale=2.0)
        im_adult.save(pkt_dir / "assembled_age25.png")
    else:
        im, boxes = render_object(repo, object_id, age=-1, render_scale=2.0)
        im.save(pkt_dir / "assembled.png")

    layers_info = []
    for l in obj.layers:
        meta = repo.get_sprite_meta(l.sprite_id)
        layers_info.append(
            {
                "layer_index": l.index,
                "sprite_id": l.sprite_id,
                "tag": meta.tag if meta else "?",
                "multiplicative": meta.multiplicative if meta else False,
                "anchor": [meta.center_x, meta.center_y] if meta else [0, 0],
                "pos": [l.pos_x, l.pos_y],
                "rot": l.rot,
                "h_flip": l.h_flip,
                "color": list(l.color),
                "age_range": [l.age_min, l.age_max],
                "parent": l.parent,
                "invis_holding": l.invis_holding,
            }
        )

    spec = {
        "object_id": object_id,
        "name": obj.name,
        "person": obj.person,
        "male": obj.male,
        "clothing": obj.clothing,
        "head_index": obj.head_index,
        "body_index": obj.body_index,
        "num_layers": len(obj.layers),
        "unique_sprite_ids": sorted({l.sprite_id for l in obj.layers}),
        "layers": layers_info,
    }
    (pkt_dir / "object_spec.json").write_text(json.dumps(spec, indent=2, ensure_ascii=False))
    return pkt_dir
