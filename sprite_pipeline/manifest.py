from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path
from PIL import Image

from ol_data import OneLifeRepo


def build_manifest(repo: OneLifeRepo, out_path: Path) -> dict:
    sprite_ids = repo.list_sprite_ids()
    object_ids = repo.list_object_ids()

    sprite_hosts: dict[int, list[dict]] = defaultdict(list)
    sprite_tinted: set[int] = set()
    sprite_person_usage: set[int] = set()

    for oid in object_ids:
        obj = repo.get_object(oid)
        if obj is None:
            continue
        seen_in_obj = set()
        for layer in obj.layers:
            sid = layer.sprite_id
            r, g, b = layer.color
            if abs(r - 1.0) > 1e-3 or abs(g - 1.0) > 1e-3 or abs(b - 1.0) > 1e-3:
                sprite_tinted.add(sid)
            if obj.person != 0:
                sprite_person_usage.add(sid)
            if sid not in seen_in_obj:
                seen_in_obj.add(sid)
                sprite_hosts[sid].append(
                    {
                        "object_id": oid,
                        "name": obj.name,
                        "is_person": obj.person != 0,
                        "male": obj.male,
                    }
                )

    entries = []
    cat_counts = Counter()

    for sid in sprite_ids:
        meta = repo.get_sprite_meta(sid)
        if meta is None:
            continue
        w, h = 0, 0
        if meta.tga_path.exists():
            with Image.open(meta.tga_path) as im:
                w, h = im.size

        hosts = sprite_hosts.get(sid, [])
        is_tinted = sid in sprite_tinted
        is_person = sid in sprite_person_usage
        tag_lower = meta.tag.lower()

        if not hosts:
            category = "unused"
            strategy = "skip"
        elif meta.multiplicative and ("shadow" in tag_lower):
            category = "shadow_procedural"
            strategy = "procedural_script"
        elif is_person:
            category = "person_part"
            strategy = "character_anchored_redraw"
        elif is_tinted:
            category = "tinted_base"
            strategy = "context_redraw_plus_desat_norm"
        elif meta.multiplicative:
            category = "mult_overlay"
            strategy = "context_redraw_plus_white_bg_norm"
        elif len(hosts) >= 2:
            category = "shared_prop"
            strategy = "multi_host_context_redraw"
        else:
            category = "unique_prop"
            strategy = "single_host_context_redraw"

        cat_counts[category] += 1
        entries.append(
            {
                "sprite_id": sid,
                "tag": meta.tag,
                "width": w,
                "height": h,
                "anchor": [meta.center_x, meta.center_y],
                "multiplicative": meta.multiplicative,
                "is_tinted": is_tinted,
                "is_person_part": is_person,
                "host_count": len(hosts),
                "sample_hosts": hosts[:5],
                "category": category,
                "strategy": strategy,
            }
        )

    manifest = {
        "repo_dir": str(repo.data_dir),
        "total_objects": len(object_ids),
        "total_sprites": len(entries),
        "category_counts": dict(cat_counts),
        "sprites": entries,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False))
    return manifest
