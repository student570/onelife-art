from __future__ import annotations

import json
from collections import Counter, defaultdict
from pathlib import Path

from ol_data import OneLifeRepo


# Known procedural character bases & stick limbs (can be expanded anytime)
OVAL_BASE_SIDS = {53, 54}  # BodyWhite, HeadWhite
LIMB_KEYWORDS = ("arm", "leg", "foot", "navel", "vagina", "penis")


def build_batch_plan(
    repo: OneLifeRepo,
    manifest_path: Path,
    out_path: Path,
    override_dir: Path | None = None,
) -> dict:
    manifest = json.loads(manifest_path.read_text())
    sprites = manifest["sprites"]

    existing_overrides = set()
    if override_dir and override_dir.exists():
        for ext in ("*.png", "*.tga"):
            for p in override_dir.glob(ext):
                if p.stem.isdigit():
                    existing_overrides.add(int(p.stem))

    waves: dict[str, list[dict]] = {
        "wave0_procedural": [],
        "wave1_high_impact_shared": [],
        "wave2_character_features": [],
        "wave3_tinted_bases": [],
        "wave4_mult_overlays": [],
        "wave5_remaining_props": [],
    }

    skipped_unused = 0
    already_done = 0

    for e in sprites:
        sid = e["sprite_id"]
        cat = e["category"]
        tag_l = e["tag"].lower()
        if cat == "unused":
            skipped_unused += 1
            continue

        item = {
            "sprite_id": sid,
            "tag": e["tag"],
            "category": cat,
            "host_count": e["host_count"],
            "multiplicative": e["multiplicative"],
            "is_tinted": e["is_tinted"],
            "width": e["width"],
            "height": e["height"],
            "already_done": sid in existing_overrides,
        }
        if item["already_done"]:
            already_done += 1

        # Route into production waves
        if cat == "shadow_procedural":
            item["op"] = "procedural_shadow"
            waves["wave0_procedural"].append(item)
        elif sid in OVAL_BASE_SIDS:
            item["op"] = "procedural_oval_base"
            waves["wave0_procedural"].append(item)
        elif cat == "person_part" and any(k in tag_l for k in LIMB_KEYWORDS):
            item["op"] = "procedural_vector_limb"
            waves["wave0_procedural"].append(item)
        elif cat == "person_part":
            item["op"] = "character_head_or_feature_img2img"
            waves["wave2_character_features"].append(item)
        elif cat == "tinted_base":
            item["op"] = "tinted_img2img"
            waves["wave3_tinted_bases"].append(item)
        elif cat == "mult_overlay":
            item["op"] = "mult_img2img"
            waves["wave4_mult_overlays"].append(item)
        elif cat == "shared_prop" and e["host_count"] >= 10:
            item["op"] = "shared_prop_img2img"
            waves["wave1_high_impact_shared"].append(item)
        else:
            item["op"] = "prop_img2img"
            waves["wave5_remaining_props"].append(item)

    # Sort each wave by host_count descending (highest visual ROI first!)
    for wname in waves:
        waves[wname].sort(key=lambda x: (-x["host_count"], x["sprite_id"]))

    summary = {k: len(v) for k, v in waves.items()}
    plan = {
        "total_active_sprites": sum(summary.values()),
        "skipped_unused": skipped_unused,
        "already_done_in_overrides": already_done,
        "wave_counts": summary,
        "waves": waves,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(plan, indent=2, ensure_ascii=False))
    return plan
