from __future__ import annotations

from pathlib import Path
from typing import Optional

from PIL import Image, ImageDraw

from assembler import render_character_ages, render_object
from ol_data import OneLifeRepo


def find_affected_objects(repo: OneLifeRepo, override_dir: Path, max_objects: int = 12) -> list[int]:
    ov_ids = set()
    for ext in ("*.png", "*.tga"):
        for p in override_dir.glob(ext):
            if p.stem.isdigit():
                ov_ids.add(int(p.stem))
    if not ov_ids:
        return []
    affected = []
    for oid in repo.list_object_ids():
        obj = repo.get_object(oid)
        if obj and any(l.sprite_id in ov_ids for l in obj.layers):
            affected.append(oid)
            if len(affected) >= max_objects:
                break
    return affected


def render_comparison_sheet(
    repo: OneLifeRepo,
    override_dir: Path,
    out_path: Path,
    object_ids: Optional[list[int]] = None,
    render_scale: float = 2.0,
) -> Path:
    if not object_ids:
        object_ids = find_affected_objects(repo, override_dir)
    if not object_ids:
        raise ValueError("No affected objects found for comparison")

    rows = []
    for oid in object_ids:
        obj = repo.get_object(oid)
        if obj is None:
            continue
        if obj.person != 0:
            im_orig = render_character_ages(repo, oid, override_dir=None, render_scale=render_scale)
            im_new = render_character_ages(repo, oid, override_dir=override_dir, render_scale=render_scale)
            # Stack vertically for wide character multi-age strips
            w = max(im_orig.width, im_new.width)
            hdr = 26
            row = Image.new("RGBA", (w + 16, im_orig.height + im_new.height + hdr * 2 + 16), (250, 250, 250, 255))
            d = ImageDraw.Draw(row)
            d.text((8, 6), f"Object {oid} ({obj.name}) - ORIGINAL", fill=(30, 30, 30, 255))
            row.paste(im_orig, (8, hdr), im_orig)
            y2 = hdr + im_orig.height + 8
            d.text((8, y2), f"Object {oid} ({obj.name}) - NEW OVERRIDE", fill=(0, 110, 200, 255))
            row.paste(im_new, (8, y2 + hdr), im_new)
            rows.append(row)
        else:
            im_orig, _ = render_object(repo, oid, age=-1, override_dir=None, render_scale=render_scale)
            im_new, _ = render_object(repo, oid, age=-1, override_dir=override_dir, render_scale=render_scale)
            h = max(im_orig.height, im_new.height)
            hdr = 26
            pad = 16
            row = Image.new("RGBA", (im_orig.width + im_new.width + pad * 3, h + hdr + pad), (250, 250, 250, 255))
            d = ImageDraw.Draw(row)
            d.text((pad, 6), f"Object {oid} ({obj.name}) | ORIG vs NEW", fill=(30, 30, 30, 255))
            row.paste(im_orig, (pad, hdr + (h - im_orig.height)), im_orig)
            row.paste(im_new, (pad * 2 + im_orig.width, hdr + (h - im_new.height)), im_new)
            rows.append(row)

    total_w = max(r.width for r in rows) + 16
    total_h = sum(r.height for r in rows) + 16 * (len(rows) + 1)
    sheet = Image.new("RGBA", (total_w, total_h), (235, 235, 235, 255))
    y = 16
    for r in rows:
        sheet.paste(r, (8, y), r)
        y += r.height + 16

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return out_path
