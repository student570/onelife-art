from __future__ import annotations

import json
import shutil
from pathlib import Path

from ol_data import OneLifeRepo


def export_release_overlay(
    repo: OneLifeRepo,
    override_dir: Path,
    release_dir: Path,
    manifest_path: Path,
) -> dict:
    """
    Package all verified override PNGs into a clean read-only-safe overlay directory:
      release_dir/sprites_hd/<id>.png  (2x HD sprites, capped at 2044px)
      release_dir/coverage_report.json
    """
    hd_dir = release_dir / "sprites_hd"
    hd_dir.mkdir(parents=True, exist_ok=True)

    manifest = json.loads(manifest_path.read_text())
    active_ids = {e["sprite_id"] for e in manifest["sprites"] if e["category"] != "unused"}

    copied = 0
    for p in sorted(override_dir.glob("*.png")):
        if p.stem.isdigit() and int(p.stem) in active_ids:
            shutil.copy2(p, hd_dir / p.name)
            copied += 1

    report = {
        "total_active_sprites": len(active_ids),
        "exported_hd_sprites": copied,
        "coverage_pct": round(100.0 * copied / max(1, len(active_ids)), 2),
        "release_dir": str(release_dir),
    }
    (release_dir / "coverage_report.json").write_text(json.dumps(report, indent=2, ensure_ascii=False))
    return report
