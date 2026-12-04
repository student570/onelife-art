#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from assembler import render_character_ages, render_object
from batch_plan import build_batch_plan
from compare import render_comparison_sheet
from context_pack import export_object_packet, export_sprite_packet
from export_overlay import export_release_overlay
from manifest import build_manifest
from ol_data import OneLifeRepo
from orchestrator import BatchOrchestrator
from postprocess import process_replacement


def main() -> int:
    parser = argparse.ArgumentParser(description="OneLifeData7-2 Full Sprite Replacement Pipeline")
    parser.add_argument("--data-dir", default="OneLifeData7-2", help="Path to read-only OneLifeData7-2 repo")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_man = sub.add_parser("manifest", help="Scan repo and build sprite routing manifest")
    p_man.add_argument("--out", default="sprite_pipeline/output/manifest.json")

    p_plan = sub.add_parser("plan", help="Partition all 2,379 active sprites into 6 production waves")
    p_plan.add_argument("--manifest", default="sprite_pipeline/output/manifest.json")
    p_plan.add_argument("--override-dir", default="sprite_pipeline/output/overrides")
    p_plan.add_argument("--out", default="sprite_pipeline/output/batch_plan.json")

    p_run = sub.add_parser("run-wave", help="Run a production wave with resume, retry & hard QA gate")
    p_run.add_argument("--wave", required=True, help="Wave name (e.g. wave0_procedural, wave1_high_impact_shared)")
    p_run.add_argument("--backend", default="dryrun", choices=["dryrun", "gemini", "openai"])
    p_run.add_argument("--model", default=None)
    p_run.add_argument("--plan", default="sprite_pipeline/output/batch_plan.json")
    p_run.add_argument("--override-dir", default="sprite_pipeline/output/overrides")
    p_run.add_argument("--work-dir", default="sprite_pipeline/output/work")
    p_run.add_argument("--progress", default="sprite_pipeline/output/progress.json")
    p_run.add_argument("--style-anchor", default="sprite_pipeline/raw_candidates/style_anchor_male1008.jpg")
    p_run.add_argument("--scale", type=float, default=2.0)
    p_run.add_argument("--limit", type=int, default=None)
    p_run.add_argument("--workers", type=int, default=4)
    p_run.add_argument("--max-retries", type=int, default=3)
    p_run.add_argument("--iou-threshold", type=float, default=0.72)
    p_run.add_argument("--max-drift", type=float, default=2.0)
    p_run.add_argument("--force", action="store_true", help="Re-run even if override already exists")

    p_st = sub.add_parser("status", help="Show per-wave completion & manual_review counts")
    p_st.add_argument("--plan", default="sprite_pipeline/output/batch_plan.json")
    p_st.add_argument("--override-dir", default="sprite_pipeline/output/overrides")
    p_st.add_argument("--progress", default="sprite_pipeline/output/progress.json")

    p_exp = sub.add_parser("export-overlay", help="Package verified overrides into release_overlay/sprites_hd")
    p_exp.add_argument("--override-dir", default="sprite_pipeline/output/overrides")
    p_exp.add_argument("--manifest", default="sprite_pipeline/output/manifest.json")
    p_exp.add_argument("--out-dir", default="sprite_pipeline/output/release_overlay")

    p_ren = sub.add_parser("render", help="Render an object (or character multi-age strip)")
    p_ren.add_argument("--object-id", type=int, required=True)
    p_ren.add_argument("--age", type=float, default=25.0)
    p_ren.add_argument("--multi-age", action="store_true")
    p_ren.add_argument("--override-dir", default=None)
    p_ren.add_argument("--highlight-sprite", type=int, default=None)
    p_ren.add_argument("--scale", type=float, default=2.0)
    p_ren.add_argument("--out", required=True)

    p_pack = sub.add_parser("pack", help="Export Agent redraw work packet for a sprite or object")
    p_pack.add_argument("--sprite-id", type=int, default=None)
    p_pack.add_argument("--object-id", type=int, default=None)
    p_pack.add_argument("--manifest", default="sprite_pipeline/output/manifest.json")
    p_pack.add_argument("--out-dir", default="sprite_pipeline/output/work_packets")

    p_post = sub.add_parser("postprocess", help="Align, normalize, and QA a replacement sprite")
    p_post.add_argument("--sprite-id", type=int, required=True)
    p_post.add_argument("--input", required=True)
    p_post.add_argument("--out", required=True)
    p_post.add_argument("--scale", type=float, default=2.0)
    p_post.add_argument("--tinted", action="store_true")
    p_post.add_argument("--no-align", action="store_true")

    p_cmp = sub.add_parser("compare", help="Generate Original vs New regression contact sheet")
    p_cmp.add_argument("--override-dir", required=True)
    p_cmp.add_argument("--object-ids", type=int, nargs="*", default=None)
    p_cmp.add_argument("--scale", type=float, default=2.0)
    p_cmp.add_argument("--out", default="sprite_pipeline/output/compare_sheet.png")

    args = parser.parse_args()
    repo = OneLifeRepo(args.data_dir)

    if args.cmd == "manifest":
        m = build_manifest(repo, Path(args.out))
        print(json.dumps({"objects": m["total_objects"], "sprites": m["total_sprites"], "categories": m["category_counts"]}, ensure_ascii=False))
        return 0

    if args.cmd == "plan":
        p = build_batch_plan(repo, Path(args.manifest), Path(args.out), Path(args.override_dir))
        print(json.dumps({"total_active": p["total_active_sprites"], "already_done": p["already_done_in_overrides"], "waves": p["wave_counts"]}, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "run-wave":
        anchor = Path(args.style_anchor) if args.style_anchor and Path(args.style_anchor).exists() else None
        orch = BatchOrchestrator(
            repo,
            Path(args.plan),
            Path(args.override_dir),
            Path(args.work_dir),
            Path(args.progress),
            style_anchor=anchor,
        )
        res = orch.run_wave(
            args.wave,
            backend_name=args.backend,
            model=args.model,
            scale=args.scale,
            limit=args.limit,
            workers=args.workers,
            max_retries=args.max_retries,
            iou_threshold=args.iou_threshold,
            max_drift_px=args.max_drift,
            skip_existing=not args.force,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "status":
        orch = BatchOrchestrator(repo, Path(args.plan), Path(args.override_dir), Path("sprite_pipeline/output/work"), Path(args.progress))
        print(json.dumps(orch.get_status(), indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "export-overlay":
        rep = export_release_overlay(repo, Path(args.override_dir), Path(args.out_dir), Path(args.manifest))
        print(json.dumps(rep, indent=2, ensure_ascii=False))
        return 0

    if args.cmd == "render":
        ov = Path(args.override_dir) if args.override_dir else None
        out_p = Path(args.out)
        out_p.parent.mkdir(parents=True, exist_ok=True)
        if args.multi_age:
            im = render_character_ages(repo, args.object_id, override_dir=ov, render_scale=args.scale)
        else:
            im, _ = render_object(repo, args.object_id, age=args.age, override_dir=ov, render_scale=args.scale, highlight_sprite_id=args.highlight_sprite)
        im.save(out_p)
        print(f"Rendered {out_p} ({im.size})")
        return 0

    if args.cmd == "pack":
        manifest_map = {}
        mp = Path(args.manifest)
        if mp.exists():
            mdata = json.loads(mp.read_text())
            manifest_map = {e["sprite_id"]: e for e in mdata.get("sprites", [])}
        if args.sprite_id is not None:
            pkt = export_sprite_packet(repo, args.sprite_id, Path(args.out_dir), manifest_map.get(args.sprite_id))
            print(f"Sprite packet exported: {pkt}")
        elif args.object_id is not None:
            pkt = export_object_packet(repo, args.object_id, Path(args.out_dir))
            print(f"Object packet exported: {pkt}")
        else:
            print("Specify --sprite-id or --object-id", file=sys.stderr)
            return 2
        return 0

    if args.cmd == "postprocess":
        report = process_replacement(repo, args.sprite_id, Path(args.input), Path(args.out), target_scale=args.scale, is_tinted=args.tinted, auto_align=not args.no_align)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["passed"] else 1

    if args.cmd == "compare":
        out_p = render_comparison_sheet(repo, Path(args.override_dir), Path(args.out), object_ids=args.object_ids, render_scale=args.scale)
        print(f"Comparison sheet written to {out_p}")
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
