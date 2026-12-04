from __future__ import annotations

from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from assembler import is_layer_visible_at_age, render_object
from ol_data import OneLifeRepo
from postprocess import remove_white_bg_floodfill


def split_clay_bowl_front_back(
    repo: OneLifeRepo,
    whole_bowl_path: Path,
    front_sid: int,
    back_sid: int,
    out_dir: Path,
    scale: float = 2.0,
) -> dict:
    """
    Slice ONE single redrawn whole terracotta bowl into paired front (515) and back (525)
    sprites so that `525 (back) + contents + 515 (front)` reassemble into one seamless bowl
    with ZERO double-rim artifact.
    """
    # Render original assembled empty Clay Bowl (object 235) to get exact canvas & layer bboxes
    orig_assembled, boxes = render_object(repo, 235, age=-1, render_scale=scale, bg_color=(0, 0, 0, 0), padding=16)
    box_map = {b["sprite_id"]: b for b in boxes}
    b_back = box_map[back_sid]
    b_front = box_map[front_sid]

    # Compute union foreground bbox of original assembled bowl
    oarr = np.asarray(orig_assembled, dtype=np.uint8)
    ys, xs = np.nonzero(oarr[..., 3] > 20)
    ux0, uy0, ux1, uy1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    uw, uh = ux1 - ux0, uy1 - uy0

    # Load and remove white bg from redrawn whole bowl, then fit tightly to union bbox
    cand = remove_white_bg_floodfill(Image.open(whole_bowl_path).convert("RGBA"))
    carr = np.asarray(cand, dtype=np.uint8)
    cys, cxs = np.nonzero(carr[..., 3] > 20)
    crop = cand.crop((int(cxs.min()), int(cys.min()), int(cxs.max()) + 1, int(cys.max()) + 1))

    # Stretch slightly to match exact original bowl aspect ratio so front & back fit original slots
    crop_fit = crop.resize((uw, uh), Image.Resampling.LANCZOS)

    canvas = Image.new("RGBA", orig_assembled.size, (0, 0, 0, 0))
    canvas.paste(crop_fit, (ux0, uy0), crop_fit)

    # Split line: the front lip curve separates the upper back inner wall (525) from
    # the lower front outer body + front lip (515).
    # In a 3/4 view bowl, the front lip sits around 45% down from the top of the bowl,
    # curving gently downward in the middle (elliptical arc).
    ch, cw = orig_assembled.height, orig_assembled.width
    yy, xx = np.mgrid[0:ch, 0:cw]
    cx = (ux0 + ux1) / 2.0
    rx = max(1.0, uw / 2.0)
    norm_x = np.clip((xx - cx) / rx, -1.0, 1.0)
    # Curved lip y: slightly higher at left/right edges, curving down in center
    lip_y = uy0 + uh * (0.28 + 0.24 * np.sqrt(np.maximum(0.0, 1.0 - norm_x ** 2)))

    full_arr = np.asarray(canvas, dtype=np.uint8)
    front_mask = yy >= (lip_y - 1.5)
    back_mask = yy <= (lip_y + 2.5)  # 4px overlap prevents any seam gap

    front_canvas = full_arr.copy()
    front_canvas[~front_mask, 3] = 0
    back_canvas = full_arr.copy()
    back_canvas[~back_mask, 3] = 0

    # Slice back into each sprite's exact original canvas bbox
    fx0, fy0, fx1, fy1 = b_front["bbox"]
    bx0, by0, bx1, by1 = b_back["bbox"]

    front_sprite = Image.fromarray(front_canvas[fy0:fy1, fx0:fx1], mode="RGBA")
    back_sprite = Image.fromarray(back_canvas[by0:by1, bx0:bx1], mode="RGBA")

    out_dir.mkdir(parents=True, exist_ok=True)
    front_sprite.save(out_dir / f"{front_sid}.png")
    back_sprite.save(out_dir / f"{back_sid}.png")
    return {
        "front_sid": front_sid,
        "back_sid": back_sid,
        "front_size": list(front_sprite.size),
        "back_size": list(back_sprite.size),
    }


def slice_redrawn_head_layers(
    repo: OneLifeRepo,
    object_id: int,
    age: float,
    redrawn_head_path: Path,
    head_sid: int,
    feature_sids: list[int],
    out_dir: Path,
    scale: float = 2.0,
) -> dict:
    """
    Register a single whole-head redrawn image directly onto the original assembled head
    canvas, then back-slice each feature sprite (Hair, Eyes, Mouth, Beard) at its EXACT
    original layer coordinates using soft original-layer guidance masks so reassembly has
    0.0px drift.
    """
    # Render original object at age to get exact pixel boxes for head + feature layers
    orig_full, boxes = render_object(repo, object_id, age=age, render_scale=scale, bg_color=(0, 0, 0, 0), padding=24)
    target_sids = {head_sid, *feature_sids}
    head_boxes = [b for b in boxes if b["sprite_id"] in target_sids]

    # Build original head-only composite on same canvas to compute exact head union bbox
    cw, ch = orig_full.size
    head_only_mask = np.zeros((ch, cw), dtype=bool)
    layer_orig_masks: dict[int, np.ndarray] = {}

    for b in head_boxes:
        sid = b["sprite_id"]
        x0, y0, x1, y1 = b["bbox"]
        im, _ = repo.load_sprite_image(sid)
        im = im.resize((x1 - x0, y1 - y0), Image.Resampling.LANCZOS)
        m = repo.get_sprite_meta(sid)
        arr = np.asarray(im, dtype=np.uint8)
        if m and m.multiplicative:
            lum = 0.299 * arr[..., 0] + 0.587 * arr[..., 1] + 0.114 * arr[..., 2]
            fg = (arr[..., 3] > 20) & (lum < 235)
        else:
            fg = arr[..., 3] > 20
        full_m = np.zeros((ch, cw), dtype=bool)
        full_m[y0:y1, x0:x1] = fg
        layer_orig_masks[sid] = full_m
        head_only_mask |= full_m

    ys, xs = np.nonzero(head_only_mask)
    ux0, uy0, ux1, uy1 = int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1
    uw, uh = ux1 - ux0, uy1 - uy0

    # Load redrawn head, strip white bg, and register onto exact original head union bbox
    cand = remove_white_bg_floodfill(Image.open(redrawn_head_path).convert("RGBA"))
    carr = np.asarray(cand, dtype=np.uint8)
    cys, cxs = np.nonzero(carr[..., 3] > 20)
    crop = cand.crop((int(cxs.min()), int(cys.min()), int(cxs.max()) + 1, int(cys.max()) + 1))
    crop_fit = crop.resize((uw, uh), Image.Resampling.LANCZOS)

    reg_canvas = Image.new("RGBA", (cw, ch), (0, 0, 0, 0))
    reg_canvas.paste(crop_fit, (ux0, uy0), crop_fit)
    reg_arr = np.asarray(reg_canvas, dtype=np.uint8)

    # Identify skin-tone pixels inside the registered head so feature slices (Hair/Beard/Eyes/Mouth)
    # stay clean and let the underlying tintable HeadWhite (54) show through!
    rgb = reg_arr[..., :3].astype(np.float32)
    alpha_fg = reg_arr[..., 3] > 25
    # Estimate bright warm skin tone strictly from sunlit cheek/forehead pixels (lum > 140, R > G > B)
    lum = 0.299 * rgb[..., 0] + 0.587 * rgb[..., 1] + 0.114 * rgb[..., 2]
    warm_skin_cand = alpha_fg & (lum > 140.0) & (rgb[..., 0] > rgb[..., 1] + 10.0) & (rgb[..., 1] > rgb[..., 2] + 10.0)
    skin_samples = rgb[warm_skin_cand]
    if len(skin_samples) > 30:
        skin_med = np.median(skin_samples, axis=0)
    else:
        skin_med = np.array([225.0, 165.0, 110.0], dtype=np.float32)
    skin_dist = np.linalg.norm(rgb - skin_med[None, None, :], axis=-1)
    # Match both lit skin and slightly darker shaded skin (orange-tan hues with R > G > B and lum > 115)
    is_skin = (skin_dist < 48.0) | (
        (lum > 118.0) & (rgb[..., 0] > 155.0) & ((rgb[..., 0] - rgb[..., 2]) > 45.0) & ((rgb[..., 1] - rgb[..., 2]) > 15.0)
    )

    # Back-slice each feature layer using dilated original layer mask + non-skin foreground
    results = {}
    out_dir.mkdir(parents=True, exist_ok=True)
    for b in head_boxes:
        sid = b["sprite_id"]
        if sid not in feature_sids:
            continue
        x0, y0, x1, y1 = b["bbox"]
        omask = layer_orig_masks[sid]
        meta = repo.get_sprite_meta(sid)
        tag_l = (meta.tag.lower() if meta else "")

        # Generous dilation for hair/beard so full curly vector silhouettes aren't clipped
        ksize = 21 if ("hair" in tag_l or "beard" in tag_l) else 11
        dil = Image.fromarray((omask.astype(np.uint8) * 255), mode="L").filter(ImageFilter.MaxFilter(ksize))
        dil_soft = np.asarray(dil.filter(ImageFilter.GaussianBlur(radius=1.5)), dtype=np.float32) / 255.0

        if "hair" in tag_l or "beard" in tag_l:
            # Hair/beard: keep non-skin dark/brown pixels (and prevent hair from covering eyes)
            keep_mask = (~is_skin) & (lum < 145.0)
        elif "mouth" in tag_l:
            keep_mask = (~is_skin) & (lum < 115.0)
        else:
            # Eyes: keep white sclera, dark pupils, and eyebrows (everything non-skin)
            keep_mask = ~is_skin

        keep = dil_soft * keep_mask.astype(np.float32)
        sliced = reg_arr[y0:y1, x0:x1].copy().astype(np.float32)
        sliced[..., 3] = np.clip(sliced[..., 3] * keep[y0:y1, x0:x1], 0, 255)

        meta = repo.get_sprite_meta(sid)
        if meta and meta.multiplicative:
            a = sliced[..., 3:4] / 255.0
            sliced[..., :3] = sliced[..., :3] * a + 255.0 * (1.0 - a)

        out_im = Image.fromarray(np.clip(sliced, 0, 255).astype(np.uint8), mode="RGBA")
        out_im.save(out_dir / f"{sid}.png")
        results[sid] = {"tag": meta.tag if meta else "?", "size": list(out_im.size)}

    return results
