from __future__ import annotations

import json
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Optional

from backends import build_sprite_prompt, create_backend
from context_pack import export_sprite_packet
from ol_data import OneLifeRepo
from postprocess import process_replacement
from procedural import render_clean_oval_base, vectorize_limb_or_line


class BatchOrchestrator:
    def __init__(
        self,
        repo: OneLifeRepo,
        plan_path: Path,
        override_dir: Path,
        work_dir: Path,
        progress_path: Path,
        style_anchor: Optional[Path] = None,
    ):
        self.repo = repo
        self.plan = json.loads(plan_path.read_text())
        self.override_dir = override_dir
        self.work_dir = work_dir
        self.progress_path = progress_path
        self.style_anchor = style_anchor
        self._lock = threading.Lock()
        self.progress = self._load_progress()

    def _load_progress(self) -> dict:
        if self.progress_path.exists():
            return json.loads(self.progress_path.read_text())
        return {"sprites": {}}

    def _save_progress(self) -> None:
        self.progress_path.parent.mkdir(parents=True, exist_ok=True)
        self.progress_path.write_text(json.dumps(self.progress, indent=2, ensure_ascii=False))

    def _record(self, sid: int, status: str, meta: dict) -> None:
        with self._lock:
            self.progress["sprites"][str(sid)] = {"status": status, **meta}
            self._save_progress()

    def _process_one(
        self,
        item: dict,
        backend_name: str,
        model: Optional[str],
        scale: float,
        max_retries: int,
        iou_threshold: float,
        max_drift_px: float,
        skip_existing: bool,
    ) -> dict:
        sid = item["sprite_id"]
        out_path = self.override_dir / f"{sid}.png"

        if skip_existing and out_path.exists():
            cur = self.progress["sprites"].get(str(sid))
            if not cur or cur.get("status") == "done":
                self._record(sid, "done", {"op": item["op"], "skipped_existing": True})
                return {"sprite_id": sid, "status": "skipped_existing"}

        op = item["op"]
        # Deterministic procedural ops (Wave 0)
        if op == "procedural_shadow":
            res = vectorize_limb_or_line(self.repo, sid, out_path, scale=scale, is_shadow=True)
            self._record(sid, "done", res)
            return {"sprite_id": sid, "status": "done", "op": op}
        if op == "procedural_oval_base":
            res = render_clean_oval_base(self.repo, sid, out_path, scale=scale, outline_px=4)
            self._record(sid, "done", res)
            return {"sprite_id": sid, "status": "done", "op": op}
        if op == "procedural_vector_limb":
            res = vectorize_limb_or_line(self.repo, sid, out_path, scale=scale, is_shadow=False)
            self._record(sid, "done", res)
            return {"sprite_id": sid, "status": "done", "op": op}

        # AI img2img ops with automatic context pack + retry + hard QA gate
        backend = create_backend(backend_name, model=model)
        pkt_dir = export_sprite_packet(self.repo, sid, self.work_dir / "packets")
        orig_path = pkt_dir / "original_1x.png"
        ctx_path = pkt_dir / "context_hosts.png"
        prompt = build_sprite_prompt(item)

        last_report = {}
        for attempt in range(1, max_retries + 1):
            raw_out = self.work_dir / "raw" / f"{sid}_try{attempt}.png"
            tmp_processed = self.work_dir / "staging" / f"{sid}_try{attempt}.png"
            try:
                backend.redraw(orig_path, ctx_path, self.style_anchor, prompt, raw_out)
                rep = process_replacement(
                    self.repo,
                    sid,
                    raw_out,
                    tmp_processed,
                    target_scale=scale,
                    is_tinted=item["is_tinted"],
                    auto_align=True,
                    remove_bg=(backend_name != "dryrun"),
                    iou_threshold=iou_threshold,
                    max_drift_px=max_drift_px,
                )
                last_report = rep
                if rep["passed"]:
                    out_path.parent.mkdir(parents=True, exist_ok=True)
                    out_path.write_bytes(tmp_processed.read_bytes())
                    self._record(sid, "done", {"attempts": attempt, **rep})
                    return {"sprite_id": sid, "status": "done", "attempts": attempt, "iou": rep["silhouette_iou"]}
            except Exception as exc:
                last_report = {"error": str(exc)}

        self._record(sid, "manual_review", {"attempts": max_retries, **last_report})
        return {"sprite_id": sid, "status": "manual_review", **last_report}

    def run_wave(
        self,
        wave_name: str,
        backend_name: str = "dryrun",
        model: Optional[str] = None,
        scale: float = 2.0,
        limit: Optional[int] = None,
        workers: int = 4,
        max_retries: int = 3,
        iou_threshold: float = 0.72,
        max_drift_px: float = 2.0,
        skip_existing: bool = True,
    ) -> dict:
        if wave_name not in self.plan["waves"]:
            raise ValueError(f"Unknown wave '{wave_name}'. Available: {list(self.plan['waves'].keys())}")
        items = self.plan["waves"][wave_name]
        if limit is not None:
            items = items[:limit]

        counts = {"done": 0, "skipped_existing": 0, "manual_review": 0}
        with ThreadPoolExecutor(max_workers=max(1, workers)) as ex:
            futs = [
                ex.submit(
                    self._process_one,
                    it,
                    backend_name,
                    model,
                    scale,
                    max_retries,
                    iou_threshold,
                    max_drift_px,
                    skip_existing,
                )
                for it in items
            ]
            for fut in as_completed(futs):
                r = fut.result()
                st = r.get("status", "manual_review")
                counts[st] = counts.get(st, 0) + 1
        return {"wave": wave_name, "processed": len(items), "results": counts}

    def get_status(self) -> dict:
        per_wave = {}
        for wname, items in self.plan["waves"].items():
            c = {"done": 0, "manual_review": 0, "pending": 0}
            for it in items:
                sid = str(it["sprite_id"])
                st = self.progress["sprites"].get(sid, {}).get("status")
                if st == "done" or (self.override_dir / f"{sid}.png").exists():
                    c["done"] += 1
                elif st == "manual_review":
                    c["manual_review"] += 1
                else:
                    c["pending"] += 1
            per_wave[wname] = c
        return per_wave
