from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from ol_data import OneLifeRepo


OUTLINE_BROWN = (66, 32, 16)  # #422010 colored dark-brown vector outline


def render_clean_oval_base(
    repo: OneLifeRepo,
    sprite_id: int,
    out_path: Path,
    scale: float = 2.0,
    outline_px: int = 5,
) -> dict:
    """
    Reconstruct a clean, anti-aliased 2x vector oval base (e.g. HeadWhite 54, BodyWhite 53)
    locked to the original TGA's exact silhouette bounding box, with colored dark-brown outline
    and 2-step cel shading in neutral bright white/gray so engine `color` tinting works cleanly.
    """
    loaded = repo.load_sprite_image(sprite_id)
    if loaded is None:
        raise ValueError(f"Sprite {sprite_id} not found")
    orig, _ = loaded
    ow, oh = orig.size
    w, h = int(round(ow * scale)), int(round(oh * scale))

    orig_up = orig.resize((w, h), Image.Resampling.LANCZOS)
    arr = np.asarray(orig_up, dtype=np.uint8)
    ys, xs = np.nonzero(arr[..., 3] > 20)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())

    # Supersample 4x for razor-sharp vector anti-aliasing
    ss = 4
    sw, sh = w * ss, h * ss
    sx0, sy0, sx1, sy1 = x0 * ss, y0 * ss, x1 * ss, y1 * ss
    op = outline_px * ss

    img = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Outer colored dark-brown outline silhouette
    draw.ellipse([sx0, sy0, sx1, sy1], fill=(*OUTLINE_BROWN, 255))

    # 2. Inner bright neutral white fill (for clean engine skin tinting)
    ix0, iy0, ix1, iy1 = sx0 + op, sy0 + op, sx1 - op, sy1 - op
    draw.ellipse([ix0, iy0, ix1, iy1], fill=(252, 249, 245, 255))

    # 3. 2-step cel-shading crescent on bottom-left (top-left lighting -> shadow on bottom-right/left rim)
    shade_layer = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    sdraw = ImageDraw.Draw(shade_layer)
    sdraw.ellipse([ix0, iy0, ix1, iy1], fill=(214, 206, 198, 255))
    # Punch out lit area shifted toward top-right/top-left
    bw, bh = ix1 - ix0, iy1 - iy0
    sdraw.ellipse(
        [ix0 + int(bw * 0.14), iy0 - int(bh * 0.08), ix1 + int(bw * 0.08), iy1 - int(bh * 0.10)],
        fill=(0, 0, 0, 0),
    )
    # Clip shade to inner ellipse and alpha-composite (not overwrite!)
    mask = Image.new("L", (sw, sh), 0)
    ImageDraw.Draw(mask).ellipse([ix0, iy0, ix1, iy1], fill=255)
    shade_clipped = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    shade_clipped.paste(shade_layer, (0, 0), mask)
    img = Image.alpha_composite(img, shade_clipped)

    # 4. Crisp top-left highlight arc
    hi = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    hdraw = ImageDraw.Draw(hi)
    hdraw.ellipse(
        [ix0 + int(bw * 0.18), iy0 + int(bh * 0.08), ix0 + int(bw * 0.58), iy0 + int(bh * 0.28)],
        fill=(255, 255, 255, 160),
    )
    hi_clipped = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    hi_clipped.paste(hi, (0, 0), mask)
    img = Image.alpha_composite(img, hi_clipped)

    out = img.resize((w, h), Image.Resampling.LANCZOS)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out.save(out_path)
    return {"sprite_id": sprite_id, "mode": "procedural_oval_base", "size": [w, h]}


def vectorize_limb_or_line(
    repo: OneLifeRepo,
    sprite_id: int,
    out_path: Path,
    scale: float = 2.0,
    is_shadow: bool = False,
) -> dict:
    """
    Smooth and re-ink jagged 1x stick limbs, feet, mouth, or dithered shadows into clean 2x
    anti-aliased vector strokes in colored dark brown (or soft translucent shadow for shadows).
    """
    meta = repo.get_sprite_meta(sprite_id)
    loaded = repo.load_sprite_image(sprite_id)
    if meta is None or loaded is None:
        raise ValueError(f"Sprite {sprite_id} not found")
    orig, _ = loaded
    ow, oh = orig.size
    w, h = int(round(ow * scale)), int(round(oh * scale))

    orig_up = orig.resize((w, h), Image.Resampling.BICUBIC)
    arr = np.asarray(orig_up, dtype=np.float32)

    if is_shadow:
        # Smooth soft vector elliptical shadow from original shadow footprint
        lum = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]) / 255.0
        a = arr[..., 3] / 255.0
        darkness = (1.0 - lum) * a
        ys, xs = np.nonzero(darkness > 0.08)
        out = Image.new("RGBA", (w, h), (255, 255, 255, 0))
        if len(xs) > 0:
            x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())
            d = ImageDraw.Draw(out)
            d.ellipse([x0, y0, x1, y1], fill=(185, 175, 168, 220))
            out = out.filter(ImageFilter.GaussianBlur(radius=3.5))
            oarr = np.asarray(out, dtype=np.float32)
            oa = oarr[..., 3:4] / 255.0
            oarr[..., :3] = oarr[..., :3] * oa + 255.0 * (1.0 - oa)
            out = Image.fromarray(np.clip(oarr, 0, 255).astype(np.uint8), mode="RGBA")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out.save(out_path)
        return {"sprite_id": sprite_id, "mode": "procedural_shadow", "size": [w, h]}

    # Extract darkness/opacity mask, smooth it cleanly, and re-ink in colored dark brown
    if meta.multiplicative:
        lum = (0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]) / 255.0
        strength = np.clip((1.0 - lum) * (arr[..., 3] / 255.0) * 1.35, 0.0, 1.0)
    else:
        strength = np.clip(arr[..., 3] / 255.0, 0.0, 1.0)

    mask_im = Image.fromarray((strength * 255.0).astype(np.uint8), mode="L")
    # Gentle smooth + crisp S-curve threshold for smooth vector anti-aliased edges
    mask_im = mask_im.filter(ImageFilter.GaussianBlur(radius=1.1))
    m = np.asarray(mask_im, dtype=np.float32) / 255.0
    m = np.clip((m - 0.28) / 0.42, 0.0, 1.0)

    out_arr = np.zeros((h, w, 4), dtype=np.float32)
    out_arr[..., 0] = OUTLINE_BROWN[0]
    out_arr[..., 1] = OUTLINE_BROWN[1]
    out_arr[..., 2] = OUTLINE_BROWN[2]
    out_arr[..., 3] = m * 255.0

    if meta.multiplicative:
        a = out_arr[..., 3:4] / 255.0
        out_arr[..., :3] = out_arr[..., :3] * a + 255.0 * (1.0 - a)

    out = Image.fromarray(np.clip(out_arr, 0, 255).astype(np.uint8), mode="RGBA")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out.save(out_path)
    return {"sprite_id": sprite_id, "mode": "procedural_vector_limb", "size": [w, h]}


def derive_clay_bowl_back_rim(
    repo: OneLifeRepo,
    front_bowl_path: Path,
    back_sprite_id: int,
    out_path: Path,
    scale: float = 2.0,
) -> dict:
    """
    Derive a style-matched back inner rim (525) for ClayBowl from the redrawn front bowl (515)
    locked to 525's exact original bounding box.
    """
    loaded = repo.load_sprite_image(back_sprite_id)
    if loaded is None:
        raise ValueError(f"Sprite {back_sprite_id} not found")
    orig, _ = loaded
    ow, oh = orig.size
    w, h = int(round(ow * scale)), int(round(oh * scale))
    orig_up = orig.resize((w, h), Image.Resampling.LANCZOS)
    oarr = np.asarray(orig_up, dtype=np.uint8)
    ys, xs = np.nonzero(oarr[..., 3] > 20)
    x0, y0, x1, y1 = int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())

    # Draw clean terracotta inner-back rim ellipse matching 515's palette
    ss = 4
    sw, sh = w * ss, h * ss
    sx0, sy0, sx1, sy1 = x0 * ss, y0 * ss, x1 * ss, y1 * ss
    im = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    op = 4 * ss
    d.ellipse([sx0, sy0, sx1, sy1], fill=(*OUTLINE_BROWN, 255))
    d.ellipse([sx0 + op, sy0 + op, sx1 - op, sy1 - op], fill=(166, 70, 28, 255))
    # Slightly darker interior shadow
    d.ellipse([sx0 + op * 2, sy0 + op * 2, sx1 - op * 2, sy1 - op], fill=(138, 54, 20, 255))

    out = im.resize((w, h), Image.Resampling.LANCZOS)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out.save(out_path)
    return {"sprite_id": back_sprite_id, "mode": "procedural_clay_rim", "size": [w, h]}
