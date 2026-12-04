from __future__ import annotations

from collections import deque
from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image

from ol_data import OneLifeRepo


def remove_white_bg_floodfill(img: Image.Image, threshold: int = 240, soft_band: int = 20) -> Image.Image:
    """
    Remove exterior near-white background via 4-connected BFS flood fill from image borders.
    Preserves pure-white interior fills (e.g. BodyWhite, HeadWhite, eyeballs).
    """
    arr = np.asarray(img.convert("RGBA"), dtype=np.uint8).copy()
    h, w, _ = arr.shape
    # If image already has substantial transparency, keep existing alpha
    if (arr[..., 3] < 250).mean() > 0.05:
        return img.convert("RGBA")

    rgb = arr[..., :3].astype(np.int16)
    is_near_white = (rgb[..., 0] >= threshold) & (rgb[..., 1] >= threshold) & (rgb[..., 2] >= threshold)

    visited = np.zeros((h, w), dtype=bool)
    q = deque()

    # Seed from all 4 borders
    for x in range(w):
        for y in (0, h - 1):
            if is_near_white[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))
    for y in range(h):
        for x in (0, w - 1):
            if is_near_white[y, x] and not visited[y, x]:
                visited[y, x] = True
                q.append((y, x))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy - 1, cx), (cy + 1, cx), (cy, cx - 1), (cy, cx + 1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_near_white[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    arr[visited, 3] = 0

    # Soft anti-alias 1px fringe adjacent to removed background
    bg_dilated = np.zeros_like(visited)
    bg_dilated[1:, :] |= visited[:-1, :]
    bg_dilated[:-1, :] |= visited[1:, :]
    bg_dilated[:, 1:] |= visited[:, :-1]
    bg_dilated[:, :-1] |= visited[:, 1:]
    fringe = bg_dilated & (~visited)
    if np.any(fringe):
        lum = (0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2])
        fringe_light = fringe & (lum > threshold - soft_band)
        alpha_scale = np.clip((threshold - lum) / max(1, soft_band), 0.0, 1.0)
        arr[fringe_light, 3] = (alpha_scale[fringe_light] * 255.0).astype(np.uint8)

    return Image.fromarray(arr, mode="RGBA")


def _alpha_mask(arr: np.ndarray, multiplicative: bool) -> np.ndarray:
    if multiplicative:
        a = arr[..., 3] > 15
        lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
        return a & (lum < 245)
    return arr[..., 3] > 15


def _bbox_and_centroid(mask: np.ndarray) -> tuple[Optional[tuple[int, int, int, int]], tuple[float, float]]:
    ys, xs = np.nonzero(mask)
    if len(xs) == 0:
        return None, (mask.shape[1] / 2.0, mask.shape[0] / 2.0)
    bbox = (int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1)
    centroid = (float(xs.mean()), float(ys.mean()))
    return bbox, centroid


def process_replacement(
    repo: OneLifeRepo,
    sprite_id: int,
    candidate_path: Path,
    out_path: Path,
    target_scale: float = 2.0,
    is_tinted: bool = False,
    auto_align: bool = True,
    remove_bg: bool = True,
    iou_threshold: float = 0.55,
    max_drift_px: float = 4.0,
) -> dict:
    meta = repo.get_sprite_meta(sprite_id)
    if meta is None:
        raise ValueError(f"Sprite {sprite_id} not found")
    loaded = repo.load_sprite_image(sprite_id)
    if loaded is None:
        raise ValueError(f"Original TGA for sprite {sprite_id} not found")
    orig_img, _ = loaded

    orig_w, orig_h = orig_img.size
    eff_scale = min(target_scale, 2044.0 / max(1, max(orig_w, orig_h)))
    out_w = max(1, int(round(orig_w * eff_scale)))
    out_h = max(1, int(round(orig_h * eff_scale)))

    orig_up = orig_img.resize((out_w, out_h), Image.Resampling.LANCZOS)
    cand = Image.open(candidate_path).convert("RGBA")
    if remove_bg:
        cand = remove_white_bg_floodfill(cand)

    orig_arr = np.asarray(orig_up, dtype=np.uint8)
    orig_mask = _alpha_mask(orig_arr, meta.multiplicative)
    orig_bbox, orig_centroid = _bbox_and_centroid(orig_mask)

    cand_arr = np.asarray(cand, dtype=np.uint8)
    cand_mask = _alpha_mask(cand_arr, meta.multiplicative)
    cand_bbox, _ = _bbox_and_centroid(cand_mask)

    if auto_align and orig_bbox is not None and cand_bbox is not None:
        cx0, cy0, cx1, cy1 = cand_bbox
        crop = cand.crop((cx0, cy0, cx1, cy1))
        ox0, oy0, ox1, oy1 = orig_bbox
        ow, oh = max(1, ox1 - ox0), max(1, oy1 - oy0)

        scale_fit = min(ow / max(1, crop.width), oh / max(1, crop.height))
        nw = max(1, int(round(crop.width * scale_fit)))
        nh = max(1, int(round(crop.height * scale_fit)))
        crop_resized = crop.resize((nw, nh), Image.Resampling.LANCZOS)

        bg_val = (255, 255, 255, 0) if meta.multiplicative else (0, 0, 0, 0)
        aligned = Image.new("RGBA", (out_w, out_h), bg_val)
        px = int(round(ox0 + (ow - nw) / 2.0))
        py = int(round(oy0 + (oh - nh) / 2.0))
        aligned.paste(crop_resized, (px, py), crop_resized)
    else:
        aligned = cand.resize((out_w, out_h), Image.Resampling.LANCZOS)

    final_arr = np.asarray(aligned, dtype=np.float32)

    if meta.multiplicative:
        a = final_arr[..., 3:4] / 255.0
        final_arr[..., :3] = final_arr[..., :3] * a + 255.0 * (1.0 - a)

    if is_tinted and not meta.multiplicative:
        lum = 0.299 * final_arr[..., 0] + 0.587 * final_arr[..., 1] + 0.114 * final_arr[..., 2]
        fg = final_arr[..., 3] > 20
        if np.any(fg):
            p95 = float(np.percentile(lum[fg], 95))
            if p95 > 10.0:
                lum = np.clip(lum * (248.0 / p95), 0.0, 255.0)
        final_arr[..., 0] = lum
        final_arr[..., 1] = lum
        final_arr[..., 2] = lum

    final_u8 = np.clip(final_arr, 0, 255).astype(np.uint8)
    final_img = Image.fromarray(final_u8, mode="RGBA")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    final_img.save(out_path)

    new_mask = _alpha_mask(final_u8, meta.multiplicative)
    _, new_centroid = _bbox_and_centroid(new_mask)
    inter = int(np.logical_and(orig_mask, new_mask).sum())
    union = int(np.logical_or(orig_mask, new_mask).sum())
    iou = (inter / union) if union > 0 else 1.0
    drift_1x = (
        ((new_centroid[0] - orig_centroid[0]) ** 2 + (new_centroid[1] - orig_centroid[1]) ** 2) ** 0.5
        / max(1e-6, eff_scale)
    )

    passed = (iou >= iou_threshold) and (drift_1x <= max_drift_px)
    return {
        "sprite_id": sprite_id,
        "tag": meta.tag,
        "output_path": str(out_path),
        "output_size": [out_w, out_h],
        "scale_applied": round(eff_scale, 3),
        "multiplicative": meta.multiplicative,
        "is_tinted": is_tinted,
        "silhouette_iou": round(iou, 4),
        "centroid_drift_1x_px": round(drift_1x, 2),
        "passed": passed,
    }
