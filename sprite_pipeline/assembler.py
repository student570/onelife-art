from __future__ import annotations

import math
from pathlib import Path
from typing import Optional

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from ol_data import ObjectDef, ObjectLayer, OneLifeRepo


def is_layer_visible_at_age(layer: ObjectLayer, age: Optional[float]) -> bool:
    if age is None or age < 0:
        return True
    if layer.age_min < 0 and layer.age_max < 0:
        return True
    return layer.age_min <= age < layer.age_max


def _apply_tint_and_prep(
    img: Image.Image,
    color: tuple[float, float, float],
    multiplicative: bool,
) -> np.ndarray:
    """Return float32 RGBA array in [0, 1]."""
    arr = np.asarray(img, dtype=np.float32) / 255.0
    r, g, b = color
    if abs(r - 1.0) > 1e-3 or abs(g - 1.0) > 1e-3 or abs(b - 1.0) > 1e-3:
        arr[..., 0] *= r
        arr[..., 1] *= g
        arr[..., 2] *= b
    return np.clip(arr, 0.0, 1.0)


def _composite_layer(
    canvas: np.ndarray,
    layer_rgba: np.ndarray,
    dx: int,
    dy: int,
    multiplicative: bool,
) -> None:
    """Alpha or multiplicative blend layer_rgba onto float32 RGBA canvas in-place."""
    ch, cw, _ = canvas.shape
    lh, lw, _ = layer_rgba.shape

    x0 = max(0, dx)
    y0 = max(0, dy)
    x1 = min(cw, dx + lw)
    y1 = min(ch, dy + lh)
    if x0 >= x1 or y0 >= y1:
        return

    src = layer_rgba[y0 - dy : y1 - dy, x0 - dx : x1 - dx]
    dst = canvas[y0:y1, x0:x1]

    sa = src[..., 3:4]
    if multiplicative:
        # OneLife multiplicative blend:
        # RGB = dst.rgb * (1 - sa + sa * src.rgb)  (white or transparent pixels leave dst intact)
        # Alpha = max(dst.a, sa) only where darkening occurs? In GL_DST_COLOR, GL_ONE_MINUS_SRC_ALPHA:
        # Actually OneLife uses premultiplied / standard GL_DST_COLOR, GL_ZERO for multiplicative sprites
        # where transparent regions in TGA are white (1,1,1,0) or alpha-faded to white.
        eff_rgb = 1.0 - sa * (1.0 - src[..., :3])
        dst_rgb = dst[..., :3] * eff_rgb
        # On empty canvas background (alpha=0), keep shadow visible using (1 - eff_rgb) darkness as alpha
        darkness = np.clip(1.0 - eff_rgb.mean(axis=-1, keepdims=True), 0.0, 1.0)
        out_a = np.where(dst[..., 3:4] > 0.01, dst[..., 3:4], np.maximum(dst[..., 3:4], darkness))
        # Where dst had 0 alpha (pure background), render shadow as dark premult/straight color
        out_rgb = np.where(dst[..., 3:4] > 0.01, dst_rgb, src[..., :3])
        canvas[y0:y1, x0:x1, :3] = out_rgb
        canvas[y0:y1, x0:x1, 3:4] = out_a
    else:
        da = dst[..., 3:4]
        out_a = sa + da * (1.0 - sa)
        safe_a = np.where(out_a > 1e-6, out_a, 1.0)
        out_rgb = (src[..., :3] * sa + dst[..., :3] * da * (1.0 - sa)) / safe_a
        canvas[y0:y1, x0:x1, :3] = out_rgb
        canvas[y0:y1, x0:x1, 3:4] = out_a


def render_object(
    repo: OneLifeRepo,
    object_id: int,
    age: Optional[float] = 25.0,
    override_dir: Optional[Path] = None,
    render_scale: float = 1.0,
    highlight_sprite_id: Optional[int] = None,
    highlight_layer_idx: Optional[int] = None,
    bg_color: Optional[tuple[int, int, int, int]] = (245, 245, 245, 255),
    padding: int = 24,
) -> tuple[Image.Image, list[dict]]:
    """
    Render an OneLife object offline.
    Returns (PIL RGBA Image, list of drawn layer bounding-box metadata).
    """
    obj = repo.get_object(object_id)
    if obj is None:
        raise ValueError(f"Object {object_id} not found")

    # Determine visible layers & compute bounding box in logical space (+X right, +Y up)
    drawn_specs = []
    min_x, min_y = 1e9, 1e9
    max_x, max_y = -1e9, -1e9

    for layer in obj.layers:
        if not is_layer_visible_at_age(layer, age):
            continue
        meta = repo.get_sprite_meta(layer.sprite_id)
        if meta is None:
            continue
        loaded = repo.load_sprite_image(layer.sprite_id, override_dir=override_dir)
        if loaded is None:
            continue
        img, src_scale = loaded

        # Target pixel size at render_scale
        base_w = img.width / src_scale
        base_h = img.height / src_scale
        target_w = max(1, int(round(base_w * render_scale)))
        target_h = max(1, int(round(base_h * render_scale)))
        if img.width != target_w or img.height != target_h:
            img = img.resize((target_w, target_h), Image.Resampling.LANCZOS)

        if layer.h_flip:
            img = img.transpose(Image.Transpose.FLIP_LEFT_RIGHT)

        # Anchor in image coords: center of image + (center_x, center_y)
        # In OneLife sprite txt: centerAnchorXOffset, centerAnchorYOffset
        # Sprite center is placed at pos - (cx, -cy) in screen coords (Y down).
        cx = meta.center_x * render_scale * (-1 if layer.h_flip else 1)
        cy = meta.center_y * render_scale

        # Handle rotation around anchor (OneLife rot is in turns, clockwise)
        angle_deg = -layer.rot * 360.0
        if abs(angle_deg) > 1e-3:
            # Rotate around image center, adjusting anchor offset
            rad = math.radians(-angle_deg)
            rcx = cx * math.cos(rad) - cy * math.sin(rad)
            rcy = cx * math.sin(rad) + cy * math.cos(rad)
            cx, cy = rcx, rcy
            img = img.rotate(angle_deg, resample=Image.Resampling.BICUBIC, expand=True)

        # In Y-down screen coordinates, object origin (0,0) is at (0,0),
        # layer anchor is at (pos_x * s, -pos_y * s).
        # Image center is at (anchor_x - cx, anchor_y - cy)
        ax = layer.pos_x * render_scale
        ay = -layer.pos_y * render_scale
        ix0 = ax - cx - img.width / 2.0
        iy0 = ay - cy - img.height / 2.0
        ix1 = ix0 + img.width
        iy1 = iy0 + img.height

        min_x = min(min_x, ix0)
        min_y = min(min_y, iy0)
        max_x = max(max_x, ix1)
        max_y = max(max_y, iy1)

        drawn_specs.append((layer, meta, img, ix0, iy0, ax, ay))

    if not drawn_specs:
        empty = Image.new("RGBA", (128, 128), bg_color or (0, 0, 0, 0))
        return empty, []

    cw = int(math.ceil(max_x - min_x)) + padding * 2
    ch = int(math.ceil(max_y - min_y)) + padding * 2
    ox = -min_x + padding
    oy = -min_y + padding

    canvas = np.zeros((ch, cw, 4), dtype=np.float32)
    if bg_color is not None:
        canvas[..., 0] = bg_color[0] / 255.0
        canvas[..., 1] = bg_color[1] / 255.0
        canvas[..., 2] = bg_color[2] / 255.0
        canvas[..., 3] = bg_color[3] / 255.0

    layer_boxes = []
    highlights = []

    for layer, meta, img, ix0, iy0, ax, ay in drawn_specs:
        dx = int(round(ix0 + ox))
        dy = int(round(iy0 + oy))
        arr = _apply_tint_and_prep(img, layer.color, meta.multiplicative)
        _composite_layer(canvas, arr, dx, dy, meta.multiplicative)

        box_info = {
            "layer_index": layer.index,
            "sprite_id": layer.sprite_id,
            "tag": meta.tag,
            "multiplicative": meta.multiplicative,
            "bbox": [dx, dy, dx + img.width, dy + img.height],
            "anchor_px": [round(ax + ox, 1), round(ay + oy, 1)],
            "color": list(layer.color),
            "age_range": [layer.age_min, layer.age_max],
            "parent": layer.parent,
        }
        layer_boxes.append(box_info)

        if (highlight_sprite_id is not None and layer.sprite_id == highlight_sprite_id) or (
            highlight_layer_idx is not None and layer.index == highlight_layer_idx
        ):
            highlights.append(box_info)

    out_img = Image.fromarray(np.clip(canvas * 255.0, 0, 255).astype(np.uint8), mode="RGBA")

    if highlights:
        draw = ImageDraw.Draw(out_img)
        for h in highlights:
            x0, y0, x1, y1 = h["bbox"]
            draw.rectangle([x0, y0, x1, y1], outline=(230, 40, 40, 255), width=2)
            ax_px, ay_px = h["anchor_px"]
            draw.line([(ax_px - 6, ay_px), (ax_px + 6, ay_px)], fill=(0, 140, 255, 255), width=2)
            draw.line([(ax_px, ay_px - 6), (ax_px, ay_px + 6)], fill=(0, 140, 255, 255), width=2)

    return out_img, layer_boxes


def render_character_ages(
    repo: OneLifeRepo,
    object_id: int,
    ages: list[float] = (0.1, 2.0, 8.0, 15.0, 25.0, 58.0),
    override_dir: Optional[Path] = None,
    render_scale: float = 2.0,
) -> Image.Image:
    panels = []
    max_h = 0
    for age in ages:
        im, _ = render_object(
            repo, object_id, age=age, override_dir=override_dir, render_scale=render_scale
        )
        panels.append((age, im))
        max_h = max(max_h, im.height)

    header_h = 28
    pad = 12
    total_w = sum(im.width for _, im in panels) + pad * (len(panels) + 1)
    total_h = max_h + header_h + pad * 2

    sheet = Image.new("RGBA", (total_w, total_h), (255, 255, 255, 255))
    draw = ImageDraw.Draw(sheet)
    x = pad
    for age, im in panels:
        y = header_h + pad + (max_h - im.height)
        sheet.paste(im, (x, y), im)
        draw.rectangle([x, header_h + pad, x + im.width, header_h + pad + max_h], outline=(220, 220, 220, 255))
        draw.text((x + 6, 8), f"Age {age:g}", fill=(30, 30, 30, 255))
        x += im.width + pad

    return sheet
