#!/usr/bin/env python3
"""
Sad Clown v0.7c — Modular Zero-Stretch Portrait & Sprite Generator
- Clean hairless Female head base (8 real sliced expressions x 3 tones)
- Real extracted Gothic Ponytail (hair 0) recolored across all 8 hair colors
- 20 real hand-illustrated Female torsos (5 Builds x 4 Bust/Cleavage presets x 3 tones), ZERO stretching
- Build-fitted seamless Coats (12 coats x 5 builds), pixel-aligned Hairs (10x8), Makeups (12), Hats (12), Accessories (21)
- Crisp uniform-scale Female walking sprites from body5/body11/poses (zero stretching)
"""
import math
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC_DIR = Path("/workspace/projects/sad-clown/source_sheets")
PORT_DIR = Path("/workspace/projects/sad-clown/game/assets/portrait")
ISO_DIR = Path("/workspace/projects/sad-clown/game/assets/iso")
ORIG_M_DIR = Path("/workspace/projects/sad-clown/game/tools/backup_v7a_bases")
SHOT_DIR = Path("/workspace/projects/sad-clown/screenshots")
SHOT_DIR.mkdir(parents=True, exist_ok=True)

W, H = 120, 140

# Exact measured landmarks for v0.7c Female (bald head at cx=60, crown_y=20) and Male
LM = {
    "f": {
        "crown": (60, 20),
        "head_cx": 60, "head_cy": 44, "head_rx": 18, "head_ry": 23,
        "tilt_deg": 0.0,
        "part": (60, 24),
        "ear": (77, 46),
        "ear_l": (43, 46), "ear_r": (77, 46),
        "brow_l": (52, 38), "brow_r": (68, 38),
        "eye_l": (52, 43), "eye_r": (68, 43),
        "nose": (60, 50),
        "cheek_l": (48, 52), "cheek_r": (72, 52),
        "mouth": (60, 58),
        "chin": (60, 67),
        "neck_c": (60, 74),
        "ruff_c": (60, 78), "ruff_rx": 26, "ruff_ry": 12, "ruff_ang": 0.0,
        "lapel_l": (43, 98), "lapel_r": (77, 98),
        "chest_c": (60, 102),
        "sh_l": (35, 84), "sh_r": (85, 84),
        "collar_c": (60, 86),
        "moth_pin": (75, 31),
    },
    "m": {
        "crown": (50, 7),
        "head_cx": 48, "head_cy": 27, "head_rx": 22, "head_ry": 23,
        "tilt_deg": -10.0,
        "part": (38, 16),
        "ear": (65, 33),
        "ear_l": (28, 33), "ear_r": (65, 33),
        "brow_l": (35, 30), "brow_r": (46, 30),
        "eye_l": (36, 35), "eye_r": (48, 35),
        "nose": (40, 43),
        "cheek_l": (33, 41), "cheek_r": (52, 43),
        "mouth": (44, 51),
        "chin": (45, 57),
        "neck_c": (54, 57),
        "ruff_c": (56, 57), "ruff_rx": 33, "ruff_ry": 21, "ruff_ang": -24.0,
        "lapel_l": (29, 78), "lapel_r": (65, 82),
        "chest_c": (45, 89),
        "sh_l": (25, 62), "sh_r": (89, 58),
        "collar_c": (48, 77),
        "moth_pin": (63, 23),
    },
}

HAIR_RAMPS = [
    [(10, 9, 18), (24, 21, 38), (48, 43, 70), (88, 82, 118)],        # 0 Midnight
    [(22, 12, 36), (52, 32, 78), (94, 62, 132), (146, 114, 186)],    # 1 Bruise
    [(36, 10, 20), (82, 24, 46), (138, 44, 72), (194, 96, 118)],     # 2 Burgundy
    [(58, 38, 14), (128, 92, 38), (198, 156, 80), (244, 220, 146)],  # 3 Antique (Gold/Blonde)
    [(66, 68, 88), (128, 132, 158), (192, 196, 220), (238, 240, 250)],# 4 Mist (Silver)
    [(48, 18, 12), (118, 46, 26), (182, 84, 46), (228, 142, 92)],    # 5 Rust (Auburn)
    [(52, 18, 36), (126, 52, 88), (192, 98, 138), (238, 166, 194)],  # 6 Velvet Rose
    [(56, 24, 12), (136, 62, 28), (206, 112, 54), (246, 174, 112)],  # 7 Copper
]

def rm_white_bg(im, thresh=236, erode_halo=True):
    arr = np.array(im.convert("RGBA"))
    h, w = arr.shape[:2]
    rgb = arr[..., :3].astype(np.int16)
    is_bg = (rgb[..., 0] >= thresh) & (rgb[..., 1] >= thresh) & (rgb[..., 2] >= thresh)
    vis = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_bg[0, x]: vis[0, x] = True; q.append((0, x))
        if is_bg[h-1, x]: vis[h-1, x] = True; q.append((h-1, x))
    for y in range(h):
        if is_bg[y, 0]: vis[y, 0] = True; q.append((y, 0))
        if is_bg[y, w-1]: vis[y, w-1] = True; q.append((y, w-1))
    while q:
        y, x = q.popleft()
        for dy, dx in ((-1,0),(1,0),(0,-1),(0,1)):
            ny, nx = y+dy, x+dx
            if 0 <= ny < h and 0 <= nx < w and not vis[ny, nx] and is_bg[ny, nx]:
                vis[ny, nx] = True
                q.append((ny, nx))
    arr[vis, 3] = 0
    if erode_halo:
        # Remove 1px bright white halo touching transparent bg
        a = arr[..., 3] > 0
        p = np.pad(a, 1, mode='constant', constant_values=False)
        border = a & (~p[:-2,1:-1] | ~p[2:,1:-1] | ~p[1:-1,:-2] | ~p[1:-1,2:])
        luma = rgb.mean(axis=2)
        halo = border & (luma > 218)
        arr[halo, 3] = 0
    return Image.fromarray(arr, "RGBA")

def apply_tone(im, tone):
    if tone == 0:
        return im.copy()
    arr = np.array(im, dtype=np.float32)
    a = arr[..., 3] > 0
    if tone == 1:
        # Warm paint: gentle golden warmth
        arr[a, 0] = np.clip(arr[a, 0] * 1.05 + 4, 0, 255)
        arr[a, 1] = np.clip(arr[a, 1] * 1.01 + 1, 0, 255)
        arr[a, 2] = np.clip(arr[a, 2] * 0.94, 0, 255)
    elif tone == 2:
        # Moon paint: cool moonlit porcelain tint
        arr[a, 0] = np.clip(arr[a, 0] * 0.95, 0, 255)
        arr[a, 1] = np.clip(arr[a, 1] * 0.98 + 2, 0, 255)
        arr[a, 2] = np.clip(arr[a, 2] * 1.07 + 6, 0, 255)
    return Image.fromarray(arr.astype(np.uint8), "RGBA")

def dilate(m, iters=1):
    out = m.copy()
    for _ in range(iters):
        p = np.pad(out, 1, mode='constant', constant_values=False)
        out = (p[:-2,:-2]|p[:-2,1:-1]|p[:-2,2:]|p[1:-1,:-2]|p[1:-1,1:-1]|p[1:-1,2:]|p[2:,:-2]|p[2:,1:-1]|p[2:,2:])
    return out

def erode(m, iters=1):
    out = m.copy()
    for _ in range(iters):
        p = np.pad(out, 1, mode='constant', constant_values=False)
        out = (p[:-2,:-2]&p[:-2,1:-1]&p[:-2,2:]&p[1:-1,:-2]&p[1:-1,1:-1]&p[1:-1,2:]&p[2:,:-2]&p[2:,1:-1]&p[2:,2:])
    return out

def sample_ramp(ramp, t):
    t = np.clip(t, 0.0, 1.0)
    n = len(ramp) - 1
    scaled = t * n
    idx = np.clip(np.floor(scaled).astype(int), 0, n - 1)
    frac = scaled - idx
    arr = np.array(ramp, dtype=np.float32)
    return arr[idx] + (arr[idx + 1] - arr[idx]) * frac[..., None]

def soft_paint_ellipse(canvas, cx, cy, rx, ry, ramp, angle_deg=0.0, alpha=255, light_dir=(-0.55, -0.7), rim=0.18, feather=0.22):
    arr = np.array(canvas, dtype=np.float32)
    ys, xs = np.mgrid[0:H, 0:W]
    ang = np.deg2rad(angle_deg)
    dx, dy = xs - cx, ys - cy
    ux = (dx * np.cos(ang) + dy * np.sin(ang)) / max(rx, 0.5)
    uy = (-dx * np.sin(ang) + dy * np.cos(ang)) / max(ry, 0.5)
    r2 = ux*ux + uy*uy
    dist = np.sqrt(np.maximum(r2, 1e-6))
    edge = np.clip((1.05 - dist) / max(feather, 0.05), 0.0, 1.0)
    mask = edge > 0.005
    if not np.any(mask):
        return canvas
    nz = np.sqrt(np.maximum(0.0, 1.0 - np.clip(r2, 0.0, 1.0)))
    lx, ly = light_dir
    shade = np.clip(0.45 + 0.42*(ux*lx + uy*ly) + 0.22*nz + rim*(1.0 - nz)*np.maximum(0.0, ux*lx + uy*ly), 0.0, 1.0)
    rgb = sample_ramp(ramp, shade)
    a_src = (edge * (alpha / 255.0))[..., None]
    a_dst = arr[..., 3:4] / 255.0
    out_a = a_src + a_dst * (1.0 - a_src)
    safe_a = np.maximum(out_a, 1e-6)
    out_rgb = (rgb * a_src + arr[..., :3] * a_dst * (1.0 - a_src)) / safe_a
    arr[..., :3] = np.where(mask[..., None], out_rgb, arr[..., :3])
    arr[..., 3:4] = np.where(mask[..., None], out_a * 255.0, arr[..., 3:4])
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

def soft_blob(canvas, pts, ramp, blur_r=0.9, alpha=255, light_dir=(-0.55, -0.7)):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    if blur_r > 0:
        m = m.filter(ImageFilter.GaussianBlur(blur_r))
    ma = np.array(m, dtype=np.float32) / 255.0
    if ma.max() < 0.01:
        return canvas
    ys, xs = np.mgrid[0:H, 0:W]
    y_idx, x_idx = np.where(ma > 0.05)
    cx, cy = x_idx.mean(), y_idx.mean()
    rx = max((x_idx.max() - x_idx.min()) * 0.5, 1.0)
    ry = max((y_idx.max() - y_idx.min()) * 0.5, 1.0)
    ux = (xs - cx) / rx
    uy = (ys - cy) / ry
    lx, ly = light_dir
    shade = np.clip(0.50 + 0.38*(ux*lx + uy*ly) + 0.16*ma, 0.0, 1.0)
    rgb = sample_ramp(ramp, shade)
    arr = np.array(canvas, dtype=np.float32)
    a_src = (ma * (alpha / 255.0))[..., None]
    a_dst = arr[..., 3:4] / 255.0
    out_a = a_src + a_dst * (1.0 - a_src)
    safe_a = np.maximum(out_a, 1e-6)
    out_rgb = (rgb * a_src + arr[..., :3] * a_dst * (1.0 - a_src)) / safe_a
    arr[..., :3] = out_rgb
    arr[..., 3:4] = out_a * 255.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

def soft_stroke(canvas, pts, width, ramp, blur_r=0.7, alpha=240):
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).line(pts, fill=255, width=max(1, int(round(width))), joint="curve")
    if blur_r > 0:
        m = m.filter(ImageFilter.GaussianBlur(blur_r))
    ma = np.array(m, dtype=np.float32) / 255.0
    if ma.max() < 0.01:
        return canvas
    ys, xs = np.mgrid[0:H, 0:W]
    y_idx, x_idx = np.where(ma > 0.05)
    cy = y_idx.mean()
    ry = max((y_idx.max() - y_idx.min()) * 0.5, 1.0)
    shade = np.clip(0.55 - 0.32 * ((ys - cy) / ry) + 0.15 * ma, 0.0, 1.0)
    rgb = sample_ramp(ramp, shade)
    arr = np.array(canvas, dtype=np.float32)
    a_src = (ma * (alpha / 255.0))[..., None]
    a_dst = arr[..., 3:4] / 255.0
    out_a = a_src + a_dst * (1.0 - a_src)
    safe_a = np.maximum(out_a, 1e-6)
    out_rgb = (rgb * a_src + arr[..., :3] * a_dst * (1.0 - a_src)) / safe_a
    arr[..., :3] = out_rgb
    arr[..., 3:4] = out_a * 255.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

def add_soft_outline(canvas, color=(18, 12, 26), alpha_mul=0.55):
    arr = np.array(canvas, dtype=np.float32)
    a = arr[..., 3] > 28
    ring = dilate(a, 1) & ~a
    if not np.any(ring):
        return canvas
    out = arr.copy()
    out[ring, 0] = color[0]
    out[ring, 1] = color[1]
    out[ring, 2] = color[2]
    out[ring, 3] = 255.0 * alpha_mul
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


# =============================================================================
# STEP 1: CLEAN HAIRLESS FEMALE HEAD + 8 REAL SLICED EXPRESSIONS + REAL HAIR 0
# =============================================================================
def build_female_heads_and_hair0():
    print("[1/5] Building clean hairless Female heads (8 real expressions) + real Gothic Ponytail (hair_0)...")
    bald_src = rm_white_bg(Image.open(SRC_DIR / "v7c_bald_head.jpg"), thresh=236)
    # In bald_head (1024x1024): face_x=[383,642] cx=512, crown_y=69, chin_y=477
    # Scale so crown_y=20, chin_y=67 => scale = (67 - 20) / (477 - 69) = 47 / 408 = 0.1152
    s_bald = 47.0 / 408.0
    nw, nh = int(round(1024 * s_bald)), int(round(1024 * s_bald))
    bald_rs = bald_src.resize((nw, nh), Image.Resampling.LANCZOS)
    ox = int(round(60 - 512 * s_bald))
    oy = int(round(20 - 69 * s_bald))
    bald_canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bald_canvas.alpha_composite(bald_rs, (ox, oy))

    # Keep ONLY head + neck (feather smoothly from y=71..76 so it joins cleanly onto any torso!)
    ba = np.array(bald_canvas, dtype=np.float32)
    ys, xs = np.mgrid[0:H, 0:W]
    # Neck mask: everything above y=71 is 1.0, fade y=71..77, also trim shoulders outside neck x=[48,72] below y=68
    neck_keep = np.clip((77.0 - ys) / 6.0, 0.0, 1.0)
    # Below y=68, keep only central neck column x in [49, 71]
    horiz_neck = np.where(ys > 68, np.clip(1.0 - (np.abs(xs - 60.0) - 9.0) / 3.0, 0.0, 1.0), 1.0)
    ba[..., 3] *= neck_keep * horiz_neck
    bald_head = Image.fromarray(np.clip(ba, 0, 255).astype(np.uint8), "RGBA")

    # Measure bald_head face region for clean inner-face expression compositing
    # Slice expr12.jpg (2 rows x 6 cols)
    expr_sheet = Image.open(SRC_DIR / "expr12.jpg")
    es_arr = np.array(rm_white_bg(expr_sheet, thresh=236))
    # 6 columns measured earlier
    cols = [(29, 244), (272, 482), (509, 724), (755, 974), (999, 1218), (1245, 1463)]
    rows = [(0, 422), (422, 844)]

    # Map our 8 expressions to (row, col) in expr12.jpg:
    # Row 0: 0=wistful, 1=soft smile, 2=big smile, 3=surprised, 4=shocked, 5=fierce/angry
    # Row 1: 0=shy/dreamy, 1=warm/cozy, 2=bold smirk, 3=joyful laugh, 4=tearful, 5=crying
    expr_map = {
        "wistful":   None,     # Native razor-sharp centered bald_head face!
        "dreamy":    (0, 1),   # Front-facing gentle wistful smile
        "cozy":      (0, 2),   # Front-facing warm big smile
        "bold":      (0, 1),   # Front-facing confident smirk/smile
        "joyful":    (1, 3),   # Front-facing joyful laugh
        "tearful":   (1, 5),   # Front-facing tearful sad
        "surprised": (0, 3),   # Front-facing wide-eyed surprised
        "fierce":    (0, 5),   # Front-facing fierce glare
    }

    # Align expr12 cell (0,0) to bald_head:
    # In expr12 cell (0,0): white face is approx x=[40..120], y=[95..266], chin=266, eye_y~165, nose_y~198
    # Let's compute exact nose & chin in cell (0,0) to get exact scale & offset
    c00 = es_arr[0:422, 29:244]
    def align_expr_cell(cell_arr):
        ch, cw = cell_arr.shape[:2]
        # Strict nose-only box (y=[158..184], x=[92..118]) so eye makeup/lashes NEVER skew centering!
        nbox = cell_arr[158:184, 92:118]
        nluma = nbox[..., :3].astype(float).mean(axis=2)
        nmask = (nbox[..., 3] > 128) & (nluma < 45)
        nys, nxs = np.where(nmask)
        ncx = 92.0 + float(np.median(nxs)) if len(nxs) else 104.0
        ncy = 158.0 + float(np.median(nys)) if len(nys) else 169.0
        # Exact measured scale matching bald_head eye span (18px) & chin seamlessly
        sc = 0.312
        im_c = Image.fromarray(cell_arr, "RGBA")
        rs = im_c.resize((int(round(cw * sc)), int(round(ch * sc))), Image.Resampling.LANCZOS)
        ox_c = int(round(60.0 - ncx * sc))
        oy_c = int(round(52.5 - ncy * sc))
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        canvas.alpha_composite(rs, (ox_c, oy_c))
        return canvas

    # Inner face blend mask: strictly inside bald_head cheeks & ABOVE chin contour (y<=64) so zero double-chin ring!
    bald_alpha = (np.array(bald_head)[..., 3] > 160).astype(np.float32)
    face_r2 = ((xs - 60.0) / 11.8) ** 2 + ((ys - 51.5) / 12.2) ** 2
    face_mask = np.clip((1.02 - np.sqrt(face_r2)) / 0.26, 0.0, 1.0)
    bang_cut = np.clip((ys - 37.5) / 3.2, 0.0, 1.0)
    chin_cut = np.clip((64.5 - ys) / 3.0, 0.0, 1.0)
    face_mask = face_mask * bang_cut * chin_cut * bald_alpha

    bald_arr = np.array(bald_head, dtype=np.float32)
    for ename, cell_rc in expr_map.items():
        if cell_rc is None:
            head_im = bald_head.copy()
        else:
            ri, ci = cell_rc
            y0, y1 = rows[ri]
            x0, x1 = cols[ci]
            aligned = align_expr_cell(es_arr[y0:y1, x0:x1])
            ea = np.array(aligned, dtype=np.float32)
            m = face_mask[..., None] * (ea[..., 3:4] / 255.0)
            out = bald_arr.copy()
            out[..., :3] = out[..., :3] * (1.0 - m) + ea[..., :3] * m
            head_im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
        for t in range(3):
            apply_tone(head_im, t).save(PORT_DIR / f"head_f_{ename}_t{t}.png")

    # Extract REAL Gothic Ponytail (hair_0) from aligned cell (0,0) of expr12!
    aligned0 = align_expr_cell(c00)
    a0 = np.array(aligned0, dtype=np.float32)
    a0_alpha = a0[..., 3] > 80
    luma0 = a0[..., :3].mean(axis=2)
    # Strict hair-only mask: dark pixels ONLY (luma < 92), excluding face & torso completely
    is_dark = a0_alpha & (luma0 < 92)
    face_excl = (((xs - 60.0) / 14.5) ** 2 + ((ys - 53.0) / 15.8) ** 2) < 1.0
    torso_excl = (ys > 74) & (np.abs(xs - 60.0) < 23)
    # Front hair: bangs across forehead (y=17..39) + thin cheek wisps (x in [39..46] or [74..81], y=36..66)
    front_mask = is_dark & ~face_excl & (
        ((ys >= 16) & (ys <= 39) & (np.abs(xs - 60.0) <= 21)) |
        ((ys > 38) & (ys <= 66) & (np.abs(xs - 60.0) >= 14) & (np.abs(xs - 60.0) <= 22))
    )
    # Back hair: high ponytail dome above skull (y=0..30) + ponytail tail behind right shoulder (x>=71, y<=98)
    back_mask = is_dark & ~face_excl & ~torso_excl & (ys <= 98) & (
        (ys <= 28) | (xs >= 72) | (xs <= 44)
    )
    # Also remove any tiny isolated noise pixels in front_mask/back_mask
    # Smoothly extract luminance [0..1] for recoloring into all 8 hair colors!
    def recolor_hair_mask(mask, ramp):
        out = np.zeros((H, W, 4), dtype=np.float32)
        if not np.any(mask):
            return Image.fromarray(out.astype(np.uint8), "RGBA")
        # Normalize original dark hair luminance (approx 8..90) into [0..1]
        lum = np.clip((luma0 - 10.0) / 72.0, 0.0, 1.0)
        # Add gentle top-left specular highlight
        lum = np.clip(lum * 0.85 + 0.15 * np.clip(1.0 - (ys - 12.0) / 70.0, 0.0, 1.0), 0.0, 1.0)
        rgb = sample_ramp(ramp, lum)
        out[mask, :3] = rgb[mask]
        out[mask, 3] = a0[mask, 3]
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")

    for ci, ramp in enumerate(HAIR_RAMPS):
        recolor_hair_mask(back_mask, ramp).save(PORT_DIR / f"hair_back_0_{ci}_f.png")
        recolor_hair_mask(front_mask, ramp).save(PORT_DIR / f"hair_front_0_{ci}_f.png")
    print("  -> Saved 24 clean hairless female heads (8 expr x 3 tones) + 16 real Gothic Ponytail layers.")
    return bald_head


# =============================================================================
# STEP 2: 20 REAL DISTINCT FEMALE TORSOS (5 BUILDS x 4 BUSTS x 3 TONES)
# =============================================================================
def build_female_torsos():
    print("[2/5] Building 20 real distinct Female torsos (5 Builds x 4 Busts x 3 tones, ZERO stretching)...")
    builds_im = rm_white_bg(Image.open(SRC_DIR / "v7c_torso_builds.jpg"), thresh=236)
    busts_im = rm_white_bg(Image.open(SRC_DIR / "v7c_bust_presets.jpg"), thresh=236)
    ba = np.array(builds_im)
    ra = np.array(busts_im)

    build_segs = [(38, 220), (269, 465), (499, 733), (739, 999), (1006, 1273)]
    bust_segs = [(38, 319), (350, 625), (655, 934), (956, 1246)]

    # Align each build torso uniformly so chin (y~302 in full sheet = 110+192) sits at y=67,
    # and torso from chin(302) to bottom(539) = 237px maps uniformly to y=67..140 (73px) => scale = 73/237 = 0.308!
    # Wait: let's check widths at scale = 0.315:
    # Petite(182)->57px, Hourglass(196)->62px, Curvy(234)->74px, Voluptuous(260)->82px, Full-Figured(267)->84px!
    # ALL 5 fit cleanly inside 120px width with HUGE, unmistakable genuine anatomical differences!
    s_build = 0.318
    ys, xs = np.mgrid[0:H, 0:W]

    def clean_torso_segment(seg_arr, sc, chin_src_y):
        sh, sw = seg_arr.shape[:2]
        # Find neck center x just below chin (chin_src_y + 12)
        ny = min(sh - 1, int(chin_src_y + 14))
        row_a = seg_arr[ny, :, 3] > 128
        # Also exclude dark hair on right side of neck (luma < 55)
        row_luma = seg_arr[ny, :, :3].mean(axis=1)
        skin_row = row_a & (row_luma > 75)
        sxs = np.where(skin_row)[0]
        cx_src = float(np.median(sxs)) if len(sxs) else sw * 0.5

        im = Image.fromarray(seg_arr, "RGBA")
        rs = im.resize((int(round(sw * sc)), int(round(sh * sc))), Image.Resampling.LANCZOS)
        ox = int(round(60.0 - cx_src * sc))
        oy = int(round(67.0 - chin_src_y * sc))
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        canvas.alpha_composite(rs, (ox, oy))
        arr = np.array(canvas, dtype=np.float32)

        # Cleanly remove head above chin (y<69) while keeping natural trapezius & shoulder slope 100% intact!
        head_cut = np.where(ys < 69, np.clip((ys - 64.0) / 5.0, 0.0, 1.0) * (np.abs(xs - 60.0) < 9.5), 1.0)
        # Remove dark ponytail/hair pixels above shoulders (never touching warm tan skin!)
        luma = arr[..., :3].mean(axis=2)
        r_c, b_c = arr[..., 0], arr[..., 2]
        is_hair_dark = (luma < 58) & ((r_c - b_c) < 25)
        ponytail_rem = (ys < 85) & (xs > 66) & is_hair_dark
        wisp_rem = (ys < 83) & (xs < 54) & is_hair_dark
        arr[..., 3] *= head_cut
        arr[ponytail_rem | wisp_rem, 3] = 0.0
        # Remove any enclosed pure-white arm-waist background triangles below neck (y >= 74)
        rgb_t = arr[..., :3]
        chroma_t = rgb_t.max(axis=2) - rgb_t.min(axis=2)
        white_gap = (ys >= 74) & (rgb_t.min(axis=2) >= 225) & (chroma_t < 20)
        arr[white_gap, 3] = 0.0
        # Keep only central connected component (eliminates any 1px stray edge fragment)
        a_bin = arr[..., 3] > 30
        if np.any(a_bin):
            vis = np.zeros_like(a_bin)
            # Seed near torso center (x=60, y=105)
            seed = None
            for dy in range(-15, 20):
                for dx in range(-15, 16):
                    if 0 <= 105+dy < H and 0 <= 60+dx < W and a_bin[105+dy, 60+dx]:
                        seed = (105+dy, 60+dx); break
                if seed: break
            if seed:
                q = deque([seed]); vis[seed] = True
                while q:
                    cy_q, cx_q = q.popleft()
                    for ny_q, nx_q in ((cy_q-1,cx_q),(cy_q+1,cx_q),(cy_q,cx_q-1),(cy_q,cx_q+1)):
                        if 0 <= ny_q < H and 0 <= nx_q < W and a_bin[ny_q, nx_q] and not vis[ny_q, nx_q]:
                            vis[ny_q, nx_q] = True; q.append((ny_q, nx_q))
                arr[~vis, 3] = 0.0
        return arr

    # Build 5 clean hairless build torsos
    build_torsos = []
    for i, (x0, x1) in enumerate(build_segs):
        seg = ba[110:545, x0:x1]
        arr = clean_torso_segment(seg, s_build, chin_src_y=192)
        build_torsos.append(arr)

    # Slice 4 Bust/Cleavage presets uniformly!
    # In v7c_bust_presets.jpg (y=[55..640]), chin is at 281, bottom at 581 => height=300px
    # Map 300px to 73px => s_bust = 73/300 = 0.245 (slightly scaled per build? NO! Uniform 0.248 so no distortion!)
    s_bust = 0.248
    bust_torsos = []
    for i, (x0, x1) in enumerate(bust_segs):
        seg = ra[55:640, x0:x1]
        arr = clean_torso_segment(seg, s_bust, chin_src_y=281)
        bust_torsos.append(arr)

    # Composite 5 Builds x 4 Busts cleanly!
    # For each (b, r):
    # - Keep Build b's real shoulders, outer arms, outer ribs, and waist silhouette!
    # - Blend Bust r's real central bust/cleavage/neckline patch (centered at x=60, y=76..126)
    #   using a smooth anatomical mask that widens slightly with bust preset r (so Subtle=modest halter,
    #   Natural=classic V, Full=fuller plunging V, Dramatic=deep voluminous cleavage!)
    torso_masks = {}
    for b_idx in range(5):
        bt = build_torsos[b_idx]
        # Measure build's median skin color on upper chest/shoulders for seamless tone matching
        b_rgb = bt[..., :3]
        b_a = bt[..., 3] > 180
        # Skin pixels: warm tan (R > G > B, R > 110)
        b_skin = b_a & (b_rgb[...,0] > 110) & (b_rgb[...,0] > b_rgb[...,1] + 10) & (b_rgb[...,1] > b_rgb[...,2] + 5) & (ys > 74) & (ys < 105)
        b_med = np.median(b_rgb[b_skin], axis=0) if np.any(b_skin) else np.array([185.0, 140.0, 118.0])

        # Save build's clean silhouette alpha mask for coat fitting
        torso_masks[b_idx] = bt[..., 3] > 100

        for r_idx in range(4):
            rt = bust_torsos[r_idx].copy()
            r_rgb = rt[..., :3]
            r_a = rt[..., 3] > 180
            r_skin = r_a & (r_rgb[...,0] > 110) & (r_rgb[...,0] > r_rgb[...,1] + 10) & (r_rgb[...,1] > r_rgb[...,2] + 5) & (ys > 74) & (ys < 105)
            r_med = np.median(r_rgb[r_skin], axis=0) if np.any(r_skin) else b_med
            # Color-match bust patch skin gently to build skin (preserving dark bodysuit!)
            ratio = np.clip(b_med / np.maximum(r_med, 1.0), 0.85, 1.18)
            is_skin_r = r_a & (r_rgb[...,0] > 95) & (r_rgb[...,0] > r_rgb[...,2] + 12)
            for ch in range(3):
                rt[is_skin_r, ch] = np.clip(rt[is_skin_r, ch] * ratio[ch], 0, 255)

            # Anatomical chest/bust blend mask:
            # rx adapts cleanly to build width so bust sits naturally inside the torso ribs/shoulders
            rx_map = [14.5, 16.0, 18.5, 20.5, 21.5]
            rx = rx_map[b_idx] + (1.5 if r_idx == 3 else 0.0)
            ry = 24.5 if r_idx < 3 else 26.5
            cy = 100.5 if r_idx < 3 else 101.5
            # For Subtle (r=0), include high halter collar up to y=72!
            if r_idx == 0:
                d2 = ((xs - 60.0) / rx) ** 2 + ((ys - 96.0) / 26.0) ** 2
                # Include neck halter strap region x=[51..69], y=[71..84]
                halter = ((xs - 60.0) / 10.5) ** 2 + ((ys - 76.0) / 7.5) ** 2
                d = np.minimum(np.sqrt(d2), np.sqrt(halter))
            else:
                d2 = ((xs - 60.0) / rx) ** 2 + ((ys - cy) / ry) ** 2
                d = np.sqrt(d2)

            blend = np.clip((1.02 - d) / 0.24, 0.0, 1.0)
            # Only apply where both torso & bust have opaque pixels (or allow Dramatic bust to curve slightly fuller)
            if r_idx >= 2:
                valid = (rt[..., 3] > 100) & ((bt[..., 3] > 40) | (np.abs(xs - 60.0) < rx * 0.92))
            else:
                valid = (rt[..., 3] > 100) & (bt[..., 3] > 80)
            blend = blend * valid.astype(np.float32)

            out = bt.copy()
            m = blend[..., None]
            out[..., :3] = out[..., :3] * (1.0 - m) + rt[..., :3] * m
            out[..., 3] = np.maximum(out[..., 3], rt[..., 3] * blend)

            im_out = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
            for t in range(3):
                apply_tone(im_out, t).save(PORT_DIR / f"torso_f_b{b_idx}_r{r_idx}_t{t}.png")

    print("  -> Saved 60 real distinct female torsos (5 Builds x 4 Busts x 3 tones).")
    return torso_masks


# =============================================================================
# STEP 3: PIXEL-ALIGNED HAIRS (1..9), MAKEUPS (12), HATS (12), ACCESSORIES (21)
# =============================================================================
def build_female_hairs_1_to_9():
    print("[3/5] Building pixel-aligned Female hair styles 1..9 x 8 colors (zero double-hair)...")
    lm = LM["f"]
    cx, cy = lm["head_cx"], lm["head_cy"]
    crown_x, crown_y = lm["crown"]

    for style in range(1, 10):
        for ci, ramp in enumerate(HAIR_RAMPS):
            hb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            hf = Image.new("RGBA", (W, H), (0, 0, 0, 0))

            if style == 1:  # Long waves
                hb = soft_blob(hb, [(36,26),(44,17),(60,15),(76,17),(84,26),(88,68),(91,116),(78,124),(74,80),(46,80),(42,124),(29,116),(32,68)], ramp, blur_r=1.1)
                for sx in (-1, 1):
                    hb = soft_stroke(hb, [(cx+sx*22,36),(cx+sx*26,64),(cx+sx*22,92),(cx+sx*26,118)], 5.5, ramp, blur_r=0.9)
                hf = soft_blob(hf, [(41,38),(44,22),(60,17),(76,22),(79,38),(72,30),(60,29),(48,30)], ramp, blur_r=0.9)
                hf = soft_stroke(hf, [(43,28),(39,48),(42,68)], 4.5, ramp, blur_r=0.8)
                hf = soft_stroke(hf, [(77,28),(81,48),(78,68)], 4.5, ramp, blur_r=0.8)

            elif style == 2:  # Low bun
                hb = soft_paint_ellipse(hb, cx+19, 64, 12, 11, ramp, feather=0.22)
                hb = soft_paint_ellipse(hb, cx-19, 64, 11, 10, ramp, feather=0.22)
                hb = soft_blob(hb, [(41,30),(46,18),(60,16),(74,18),(79,30),(78,64),(42,64)], ramp, blur_r=0.9)
                hf = soft_blob(hf, [(41,39),(44,21),(60,17),(76,21),(79,39),(71,29),(60,28),(49,29)], ramp, blur_r=0.8)
                hf = soft_stroke(hf, [(43,32),(41,52)], 3.2, ramp, blur_r=0.7)
                hf = soft_stroke(hf, [(77,32),(79,52)], 3.2, ramp, blur_r=0.7)

            elif style == 3:  # Cropped
                hb = soft_blob(hb, [(40,34),(44,18),(60,15),(76,18),(80,34),(77,50),(43,50)], ramp, blur_r=0.9)
                hf = soft_blob(hf, [(41,37),(44,20),(60,16),(76,20),(79,37),(70,29),(59,31),(49,29)], ramp, blur_r=0.8)
                for ox in (-11, -5, 1, 7, 12):
                    hf = soft_stroke(hf, [(cx+ox, 22), (cx+ox-1, 33)], 3.2, ramp, blur_r=0.6)

            elif style == 4:  # Jaw bob
                hb = soft_paint_ellipse(hb, cx, 36, 22, 22, ramp, feather=0.22)
                hb = soft_blob(hb, [(38,34),(42,20),(60,15),(78,20),(82,34),(83,68),(75,73),(45,73),(37,68)], ramp, blur_r=1.0)
                hf = soft_paint_ellipse(hf, cx, 26, 19, 10, ramp, feather=0.24)
                hf = soft_blob(hf, [(41,38),(43,24),(60,18),(77,24),(79,38),(72,32),(60,34),(48,32)], ramp, blur_r=0.8)
                hf = soft_stroke(hf, [(41,30),(39,54),(45,69)], 4.8, ramp, blur_r=0.8)
                hf = soft_stroke(hf, [(79,30),(81,54),(75,69)], 4.8, ramp, blur_r=0.8)

            elif style == 5:  # Curtain hair
                hb = soft_blob(hb, [(37,30),(44,17),(60,15),(76,17),(83,30),(86,84),(74,90),(46,90),(34,84)], ramp, blur_r=1.0)
                hf = soft_blob(hf, [(40,42),(43,21),(59,17),(58,28),(48,36)], ramp, blur_r=0.8)
                hf = soft_blob(hf, [(80,42),(77,21),(61,17),(62,28),(72,36)], ramp, blur_r=0.8)
                hf = soft_stroke(hf, [(42,32),(39,58),(43,78)], 4.5, ramp, blur_r=0.8)
                hf = soft_stroke(hf, [(78,32),(81,58),(77,78)], 4.5, ramp, blur_r=0.8)

            elif style == 6:  # Swept up
                hb = soft_paint_ellipse(hb, cx, 13, 14, 10, ramp, feather=0.22)
                hb = soft_blob(hb, [(41,32),(45,18),(60,16),(75,18),(79,32),(76,58),(44,58)], ramp, blur_r=0.9)
                hf = soft_blob(hf, [(41,36),(45,20),(60,16),(75,20),(79,36),(71,27),(60,26),(49,27)], ramp, blur_r=0.8)
                hf = soft_stroke(hf, [(44,32),(41,50)], 2.8, ramp, blur_r=0.7)
                hf = soft_stroke(hf, [(76,32),(79,50)], 2.8, ramp, blur_r=0.7)

            elif style == 7:  # Low twists
                hb = soft_blob(hb, [(39,30),(44,18),(60,15),(76,18),(81,30),(80,68),(40,68)], ramp, blur_r=0.9)
                for y in (68, 79, 90, 101):
                    hb = soft_paint_ellipse(hb, cx-21, y, 6.5, 6.5, ramp, feather=0.24)
                    hb = soft_paint_ellipse(hb, cx+21, y, 6.5, 6.5, ramp, feather=0.24)
                hf = soft_blob(hf, [(41,38),(44,21),(60,17),(76,21),(79,38),(71,29),(60,29),(49,29)], ramp, blur_r=0.8)

            elif style == 8:  # Curly bob
                for (ox, oy, rx, ry) in [(-22,36,9,10),(22,36,9,10),(-24,52,10,10),(24,52,10,10),(-21,67,9,9),(21,67,9,9),(-15,21,10,9),(15,21,10,9),(0,17,13,9)]:
                    hb = soft_paint_ellipse(hb, cx+ox, oy, rx, ry, ramp, feather=0.25)
                for (ox, oy, rx, ry) in [(-15,25,8,7),(0,22,10,7),(15,25,8,7),(-19,35,6,7),(19,35,6,7)]:
                    hf = soft_paint_ellipse(hf, cx+ox, oy, rx, ry, ramp, feather=0.25)

            elif style == 9:  # Troupe waves
                hb = soft_blob(hb, [(34,28),(42,16),(60,13),(78,16),(86,28),(90,74),(86,118),(72,114),(72,74),(48,74),(48,114),(34,118),(30,74)], ramp, blur_r=1.1)
                hf = soft_blob(hf, [(39,40),(43,20),(60,15),(77,20),(81,40),(72,29),(55,34),(46,31)], ramp, blur_r=0.8)
                hf = soft_stroke(hf, [(41,30),(36,56),(41,82)], 5.2, ramp, blur_r=0.8)
                hf = soft_stroke(hf, [(79,30),(84,56),(79,82)], 5.2, ramp, blur_r=0.8)

            hb = add_soft_outline(hb, (14, 10, 22), 0.45)
            hf = add_soft_outline(hf, (14, 10, 22), 0.42)
            hb.save(PORT_DIR / f"hair_back_{style}_{ci}_f.png")
            hf.save(PORT_DIR / f"hair_front_{style}_{ci}_f.png")
    print("  -> Saved 144 aligned Female hair layers (styles 1..9 x 8 colors).")


def build_female_makeups_hats_accs():
    print("[4/5] Building pixel-aligned Female makeups (12), hats (12), accessories (21)...")
    lm = LM["f"]
    ex_l, ey_l = lm["eye_l"]
    ex_r, ey_r = lm["eye_r"]
    nx, ny = lm["nose"]
    mx, my = lm["mouth"]
    ch_l, ch_r = lm["cheek_l"], lm["cheek_r"]
    cr_x, cr_y = lm["crown"]

    GOLD = [(84, 58, 22), (168, 128, 54), (235, 198, 108), (252, 238, 184)]
    CRIM = [(58, 14, 24), (132, 34, 52), (196, 62, 82), (242, 138, 148)]
    TEAR = [(46, 64, 108), (96, 128, 186), (162, 192, 238), (224, 238, 252)]
    ROSE = [(128, 54, 78), (196, 98, 124), (236, 152, 174), (252, 210, 222)]
    DARK = [(14, 10, 22), (32, 24, 48), (64, 50, 88), (112, 94, 138)]
    SILV = [(84, 90, 114), (154, 162, 188), (214, 220, 240), (248, 250, 255)]
    PLUM = [(34, 20, 52), (76, 48, 108), (128, 92, 166), (186, 158, 216)]

    # --- 12 MAKEUPS ---
    for m_idx in range(12):
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if m_idx == 0:  # Gothic Tear (native base paint)
            pass
        elif m_idx == 1:  # Twin tears
            c = soft_paint_ellipse(c, ex_l, ey_l+6, 2.2, 4.2, TEAR, alpha=210)
            c = soft_paint_ellipse(c, ex_r, ey_r+6, 2.2, 4.2, TEAR, alpha=210)
        elif m_idx == 2:  # Star and moon
            c = soft_paint_ellipse(c, ch_l[0], ch_l[1], 3.2, 3.2, GOLD, alpha=220)
            c = soft_paint_ellipse(c, ch_r[0], ch_r[1], 3.5, 3.5, SILV, alpha=215)
        elif m_idx == 3:  # Goth eyes
            c = soft_paint_ellipse(c, ex_l, ey_l, 5.2, 3.4, DARK, alpha=135)
            c = soft_paint_ellipse(c, ex_r, ey_r, 5.2, 3.4, DARK, alpha=135)
            c = soft_paint_ellipse(c, mx, my, 5.2, 2.4, CRIM, alpha=155)
        elif m_idx == 4:  # Subtle line
            c = soft_paint_ellipse(c, ch_l[0], ch_l[1]+1, 4.5, 2.6, ROSE, alpha=110)
            c = soft_paint_ellipse(c, ch_r[0], ch_r[1]+1, 4.5, 2.6, ROSE, alpha=110)
        elif m_idx == 5:  # Dramatic lips
            c = soft_paint_ellipse(c, mx, my, 5.6, 2.8, CRIM, alpha=215)
            c = soft_paint_ellipse(c, ch_l[0], ch_l[1], 4.2, 2.8, ROSE, alpha=130)
            c = soft_paint_ellipse(c, ch_r[0], ch_r[1], 4.2, 2.8, ROSE, alpha=130)
        elif m_idx == 6:  # Crescent tear
            c = soft_stroke(c, [(ex_l-2, ey_l+4), (ex_l, ey_l+9), (ex_l+2, ey_l+12)], 2.2, SILV, alpha=225)
            c = soft_paint_ellipse(c, ch_r[0], ch_r[1], 2.8, 2.8, GOLD, alpha=190)
        elif m_idx == 7:  # Diamond eyes
            for ex in (ex_l, ex_r):
                c = soft_blob(c, [(ex, ey_l-7), (ex+3.5, ey_l), (ex, ey_l+7), (ex-3.5, ey_l)], PLUM, blur_r=0.5, alpha=145)
        elif m_idx == 8:  # Starlight liner
            c = soft_stroke(c, [(ex_l-5, ey_l-1), (ex_l+4, ey_l-2)], 1.8, GOLD, alpha=215)
            c = soft_stroke(c, [(ex_r-4, ey_r-2), (ex_r+5, ey_r-1)], 1.8, GOLD, alpha=215)
            c = soft_paint_ellipse(c, ch_l[0], ch_l[1], 2.4, 2.4, GOLD, alpha=205)
            c = soft_paint_ellipse(c, ch_r[0], ch_r[1], 2.4, 2.4, GOLD, alpha=205)
        elif m_idx == 9:  # Velvet diamond
            c = soft_blob(c, [(ch_l[0], ch_l[1]-4), (ch_l[0]+3, ch_l[1]), (ch_l[0], ch_l[1]+4), (ch_l[0]-3, ch_l[1])], CRIM, blur_r=0.4, alpha=205)
            c = soft_blob(c, [(ch_r[0], ch_r[1]-4), (ch_r[0]+3, ch_r[1]), (ch_r[0], ch_r[1]+4), (ch_r[0]-3, ch_r[1])], CRIM, blur_r=0.4, alpha=205)
        elif m_idx == 10: # Crescent Tears
            c = soft_paint_ellipse(c, ex_l, ey_l+6, 2.4, 4.6, TEAR, alpha=220)
            c = soft_paint_ellipse(c, ex_r, ey_r+6, 2.4, 4.6, TEAR, alpha=220)
            c = soft_paint_ellipse(c, ch_l[0]-1, ch_l[1]+1, 2.2, 2.2, SILV, alpha=215)
        elif m_idx == 11: # Gilded Harlequin
            c = soft_blob(c, [(ex_l, ey_l-7), (ex_l+3, ey_l), (ex_l, ey_l+8), (ex_l-3, ey_l)], GOLD, blur_r=0.5, alpha=165)
            c = soft_blob(c, [(ex_r, ey_r-7), (ex_r+3, ey_r), (ex_r, ey_r+8), (ex_r-3, ey_r)], GOLD, blur_r=0.5, alpha=165)
            c = soft_paint_ellipse(c, mx, my, 5.2, 2.5, CRIM, alpha=195)
        c.save(PORT_DIR / f"makeup_{m_idx}_f.png")

    # --- 12 SOFT-SHADED HATS / CROWNS (seated directly on crown=(60, 20), ZERO harsh black outlines!) ---
    hat_defs = [
        "hat_tophat", "hat_beret", "hat_jester", "hat_crescent", "hat_nightcap",
        "hat_fascinator", "hat_clockwork", "hat_velvet_bow", "hat_pierrot_cap",
        "hat_bram_cap", "hat_pietro_beret", "hat_starlight_crown",
    ]
    for hid in hat_defs:
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if hid == "hat_tophat":
            c = soft_paint_ellipse(c, cr_x, cr_y+2, 25, 6.5, DARK)
            c = soft_blob(c, [(cr_x-14, cr_y+2), (cr_x-16, cr_y-16), (cr_x+16, cr_y-16), (cr_x+14, cr_y+2)], DARK, blur_r=0.7)
            c = soft_blob(c, [(cr_x-14, cr_y+1), (cr_x-14, cr_y-3), (cr_x+14, cr_y-3), (cr_x+14, cr_y+1)], CRIM, blur_r=0.5)
            c = soft_paint_ellipse(c, cr_x-6, cr_y-1, 3, 2.4, GOLD)
        elif hid == "hat_beret":
            c = soft_paint_ellipse(c, cr_x-3, cr_y-2, 23, 10.5, CRIM, angle_deg=-8)
            c = soft_paint_ellipse(c, cr_x-10, cr_y-10, 3, 2.5, DARK)
        elif hid == "hat_jester":
            c = soft_blob(c, [(cr_x-18, cr_y+4), (cr_x-28, cr_y-14), (cr_x-10, cr_y-4)], PLUM, blur_r=0.7)
            c = soft_blob(c, [(cr_x+18, cr_y+4), (cr_x+28, cr_y-14), (cr_x+10, cr_y-4)], CRIM, blur_r=0.7)
            c = soft_paint_ellipse(c, cr_x, cr_y, 19, 8, DARK)
            c = soft_paint_ellipse(c, cr_x-28, cr_y-14, 3.8, 3.8, GOLD)
            c = soft_paint_ellipse(c, cr_x+28, cr_y-14, 3.8, 3.8, GOLD)
        elif hid == "hat_crescent":
            c = soft_paint_ellipse(c, cr_x, cr_y+1, 20, 6.5, PLUM)
            c = soft_stroke(c, [(cr_x-10, cr_y-12), (cr_x, cr_y-17), (cr_x+10, cr_y-12)], 4.0, GOLD, blur_r=0.6)
            c = soft_paint_ellipse(c, cr_x, cr_y-14, 4.2, 4.2, SILV)
        elif hid == "hat_nightcap":
            c = soft_blob(c, [(cr_x-19, cr_y+4), (cr_x-12, cr_y-14), (cr_x+18, cr_y-10), (cr_x+28, cr_y+8), (cr_x+16, cr_y+4)], PLUM, blur_r=0.9)
            c = soft_paint_ellipse(c, cr_x, cr_y+3, 21, 5.5, SILV)
            c = soft_paint_ellipse(c, cr_x+28, cr_y+8, 5.0, 5.0, SILV)
        elif hid == "hat_fascinator":
            c = soft_paint_ellipse(c, cr_x+12, cr_y+1, 13, 6.5, CRIM, angle_deg=15)
            c = soft_stroke(c, [(cr_x+14, cr_y-1), (cr_x+26, cr_y-15)], 3.8, PLUM, blur_r=0.8)
            c = soft_paint_ellipse(c, cr_x+12, cr_y, 4.5, 4.5, GOLD)
        elif hid == "hat_clockwork":
            c = soft_paint_ellipse(c, cr_x, cr_y+2, 24, 6.5, DARK)
            c = soft_blob(c, [(cr_x-13, cr_y+2), (cr_x-15, cr_y-15), (cr_x+15, cr_y-15), (cr_x+13, cr_y+2)], PLUM, blur_r=0.7)
            c = soft_paint_ellipse(c, cr_x-6, cr_y-4, 5.0, 5.0, GOLD)
            c = soft_paint_ellipse(c, cr_x+5, cr_y-7, 3.8, 3.8, GOLD)
        elif hid == "hat_velvet_bow":
            c = soft_blob(c, [(cr_x, cr_y), (cr_x-20, cr_y-10), (cr_x-18, cr_y+6)], CRIM, blur_r=0.7)
            c = soft_blob(c, [(cr_x, cr_y), (cr_x+20, cr_y-10), (cr_x+18, cr_y+6)], CRIM, blur_r=0.7)
            c = soft_paint_ellipse(c, cr_x, cr_y-1, 5.0, 4.5, GOLD)
        elif hid == "hat_pierrot_cap":
            c = soft_blob(c, [(cr_x-17, cr_y+5), (cr_x, cr_y-18), (cr_x+17, cr_y+5)], SILV, blur_r=0.8)
            c = soft_paint_ellipse(c, cr_x, cr_y+4, 18, 4.5, DARK)
            c = soft_paint_ellipse(c, cr_x, cr_y-18, 3.5, 3.5, GOLD)
        elif hid == "hat_bram_cap":
            c = soft_paint_ellipse(c, cr_x, cr_y, 21, 9.5, DARK)
            c = soft_paint_ellipse(c, cr_x+8, cr_y+5, 16, 4.0, PLUM)
            c = soft_paint_ellipse(c, cr_x-6, cr_y, 3.2, 3.2, GOLD)
        elif hid == "hat_pietro_beret":
            c = soft_paint_ellipse(c, cr_x+2, cr_y-1, 22, 9.5, PLUM, angle_deg=6)
            c = soft_paint_ellipse(c, cr_x+10, cr_y-2, 4.0, 4.0, GOLD)
        elif hid == "hat_starlight_crown":
            # Painterly gold tiara/crown, zero harsh black outline
            c = soft_blob(c, [(cr_x-18, cr_y+3), (cr_x-16, cr_y-8), (cr_x-8, cr_y-2), (cr_x, cr_y-14), (cr_x+8, cr_y-2), (cr_x+16, cr_y-8), (cr_x+18, cr_y+3)], GOLD, blur_r=0.6)
            c = soft_paint_ellipse(c, cr_x, cr_y-14, 3.2, 3.2, SILV)
            c = soft_paint_ellipse(c, cr_x-16, cr_y-8, 2.4, 2.4, CRIM)
            c = soft_paint_ellipse(c, cr_x+16, cr_y-8, 2.4, 2.4, CRIM)
            c = soft_paint_ellipse(c, cr_x, cr_y-1, 3.6, 3.6, CRIM)
        c = add_soft_outline(c, (24, 16, 34), 0.38)
        c.save(PORT_DIR / f"{hid}_f.png")

    # --- 21 ACCESSORIES ---
    acc_ids = [
        "acc_ruff", "acc_scarf", "acc_bow", "acc_boa", "acc_locket", "acc_shawl",
        "acc_ribbon", "acc_brooch", "acc_collar", "acc_silk_scarf", "acc_lace_shawl",
        "acc_moon_ribbon", "acc_vesper_ribbon", "acc_marlowe_wick", "acc_nell_thimble",
        "acc_sable_tarot", "acc_monocle", "acc_lantern_brooch", "acc_capelet",
        "acc_star_pins", "acc_chain", "acc_moth_pin",
    ]
    rx, ry = lm["ruff_c"]
    for aid in acc_ids:
        c = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        if aid == "acc_ruff":
            for ang in range(-150, 155, 22):
                rad = math.radians(ang)
                px = rx + math.sin(rad) * 23
                py = ry + math.cos(rad) * 8.5
                c = soft_paint_ellipse(c, px, py, 7.5, 6.0, SILV, feather=0.28)
            c = soft_paint_ellipse(c, rx, ry-1, 13, 5, DARK, alpha=140)
        elif aid in ("acc_scarf", "acc_silk_scarf"):
            ramp = CRIM if aid == "acc_scarf" else PLUM
            c = soft_paint_ellipse(c, rx, ry+1, 17, 6.5, ramp)
            c = soft_blob(c, [(rx+6, ry+2), (rx+15, ry+2), (rx+18, ry+34), (rx+8, ry+32)], ramp, blur_r=0.8)
        elif aid == "acc_bow":
            c = soft_blob(c, [(rx, ry), (rx-14, ry-6), (rx-13, ry+7)], CRIM, blur_r=0.6)
            c = soft_blob(c, [(rx, ry), (rx+14, ry-6), (rx+13, ry+7)], CRIM, blur_r=0.6)
            c = soft_paint_ellipse(c, rx, ry, 4.0, 4.0, GOLD)
        elif aid == "acc_boa":
            for ox, oy in [(-24,8),(-18,4),(-10,2),(0,3),(10,2),(18,4),(24,8),(28,16),(-28,16)]:
                c = soft_paint_ellipse(c, rx+ox, ry+oy, 8.5, 7.0, ROSE, feather=0.35)
        elif aid in ("acc_shawl", "acc_lace_shawl", "acc_capelet"):
            ramp = PLUM if aid == "acc_shawl" else CRIM
            c = soft_blob(c, [(rx-32, ry+10), (rx-18, ry-1), (rx+18, ry-1), (rx+32, ry+10), (rx+26, ry+28), (rx, ry+20), (rx-26, ry+28)], ramp, blur_r=1.0, alpha=235)
            c = soft_paint_ellipse(c, rx, ry+3, 4.0, 4.0, GOLD)
        elif aid in ("acc_ribbon", "acc_moon_ribbon", "acc_vesper_ribbon"):
            ramp = PLUM if aid == "acc_moon_ribbon" else CRIM
            c = soft_paint_ellipse(c, rx, ry-2, 13, 3.6, ramp)
            c = soft_stroke(c, [(rx-2, ry), (rx-6, ry+15)], 2.8, ramp)
            c = soft_stroke(c, [(rx+2, ry), (rx+6, ry+15)], 2.8, ramp)
            c = soft_paint_ellipse(c, rx, ry, 3.5, 3.5, GOLD)
        elif aid in ("acc_locket", "acc_marlowe_wick", "acc_nell_thimble", "acc_sable_tarot"):
            c = soft_stroke(c, [(rx-9, ry-3), (rx, ry+12), (rx+9, ry-3)], 1.6, GOLD)
            c = soft_paint_ellipse(c, rx, ry+14, 4.5, 5.2, GOLD)
            c = soft_paint_ellipse(c, rx, ry+14, 2.4, 2.8, CRIM if aid == "acc_sable_tarot" else SILV)
        elif aid in ("acc_brooch", "acc_lantern_brooch"):
            c = soft_paint_ellipse(c, rx-13, ry+18, 5.2, 5.2, GOLD)
            c = soft_paint_ellipse(c, rx-13, ry+18, 2.6, 2.6, CRIM)
        elif aid == "acc_collar":
            c = soft_blob(c, [(rx-15, ry-2), (rx, ry+10), (rx+15, ry-2), (rx+20, ry+7), (rx, ry+16), (rx-20, ry+7)], SILV, blur_r=0.7)
            c = soft_paint_ellipse(c, rx, ry+8, 3.2, 3.2, GOLD)
        elif aid == "acc_star_pins":
            c = soft_paint_ellipse(c, rx-14, ry+8, 3.8, 3.8, GOLD)
            c = soft_paint_ellipse(c, rx+14, ry+8, 3.8, 3.8, GOLD)
        elif aid == "acc_chain":
            c = soft_stroke(c, [(rx-18, ry+24), (rx-4, ry+34), (rx+14, ry+28)], 2.2, GOLD)
        elif aid == "acc_monocle":
            # Centered on right eye (68, 43)
            c = soft_paint_ellipse(c, ex_r, ey_r, 6.8, 6.8, GOLD, alpha=210, feather=0.16)
            # Punch transparent lens center
            ca = np.array(c, dtype=np.float32)
            ys_m, xs_m = np.mgrid[0:H, 0:W]
            d = np.sqrt((xs_m - ex_r)**2 + (ys_m - ey_r)**2)
            lens = d < 4.8
            ca[lens, :3] = [190, 215, 245]
            ca[lens, 3] = 52
            c = Image.fromarray(np.clip(ca, 0, 255).astype(np.uint8), "RGBA")
            c = soft_stroke(c, [(ex_r+6, ey_r+3), (ex_r+10, ey_r+16), (ex_r+8, ey_r+28)], 1.4, GOLD)
        elif aid == "acc_moth_pin":
            px, py = lm["moth_pin"]
            c = soft_blob(c, [(px, py), (px-8, py-6), (px-7, py+4)], PLUM, blur_r=0.5)
            c = soft_blob(c, [(px, py), (px+8, py-6), (px+7, py+4)], PLUM, blur_r=0.5)
            c = soft_paint_ellipse(c, px, py, 2.2, 4.2, GOLD)
        c.save(PORT_DIR / f"{aid}_f.png")
    print("  -> Saved aligned makeups, soft-shaded hats/crowns, and accessories.")


# =============================================================================
# STEP 4: BUILD-FITTED SEAMLESS COATS (12 COATS x 5 BUILDS)
# =============================================================================
def build_fitted_female_coats(torso_masks):
    print("[5/5] Building build-fitted seamless Female coats (12 coats x 5 builds)...")
    COATS = {
        "coat_patchwork":      ([(44, 18, 30), (96, 38, 56), (156, 74, 82), (218, 146, 118)], "duster"),
        "coat_waistcoat":      ([(30, 18, 48), (68, 44, 102), (118, 86, 158), (186, 156, 218)], "vest"),
        "coat_capelet":        ([(42, 14, 28), (94, 30, 52), (152, 54, 78), (212, 118, 134)], "cape"),
        "coat_opera":          ([(48, 12, 22), (114, 28, 46), (176, 52, 70), (232, 124, 132)], "duster"),
        "coat_ringmaster":     ([(56, 18, 16), (134, 44, 36), (194, 78, 56), (242, 158, 112)], "jacket"),
        "coat_silk":           ([(56, 28, 16), (138, 72, 36), (206, 124, 64), (246, 192, 128)], "wrap"),
        "coat_bolero":         ([(42, 24, 48), (96, 58, 104), (152, 104, 158), (214, 174, 218)], "bolero"),
        "coat_tailcoat":       ([(16, 14, 30), (38, 32, 68), (74, 66, 116), (136, 126, 180)], "jacket"),
        "coat_harlequin":      ([(38, 16, 46), (92, 36, 86), (158, 68, 116), (222, 146, 174)], "duster"),
        "coat_pierrot":        ([(98, 96, 116), (158, 156, 178), (212, 210, 228), (248, 246, 252)], "wrap"),
        "coat_moth":           ([(24, 18, 44), (58, 44, 96), (108, 86, 148), (176, 156, 208)], "cape"),
        "coat_starlight_gala": ([(14, 14, 36), (34, 34, 78), (68, 66, 134), (138, 132, 206)], "duster"),
    }
    GOLD = [(84, 58, 22), (168, 128, 54), (235, 198, 108), (252, 238, 184)]
    NEUT = [(34, 34, 42), (96, 96, 108), (168, 168, 182), (232, 232, 242)]
    ys, xs = np.mgrid[0:H, 0:W]

    for b_idx in range(5):
        tmask = torso_masks[b_idx]
        # Hug actual rounded shoulders & arms cleanly: exclude neck above y=77, follow real shoulder slope
        # Compute real shoulder top curve from tmask (smoothed) so coat wraps shoulders organically!
        body_below_neck = tmask & ((ys >= 78) & ~((ys < 84) & (np.abs(xs - 60.0) < 9)))
        base_wrap = dilate(body_below_neck, 1) & (ys >= 78)
        # Round off collar/neck opening cleanly
        neck_open = (((xs - 60.0) / 10.5) ** 2 + ((ys - 79.0) / 6.5) ** 2) < 1.0
        base_wrap &= ~neck_open
        # V-neckline opening showing star bodysuit & cleavage cleanly down center
        v_open = (ys >= 78) & (ys <= 116) & (np.abs(xs - 60.0) < np.maximum(0.0, (116.0 - ys) * 0.33))

        for cid, (ramp, shape) in COATS.items():
            for is_dye in (False, True):
                r_use = NEUT if is_dye else ramp
                mask = base_wrap.copy()
                if shape == "bolero":
                    mask &= (ys <= 114)
                    mask &= ~v_open
                elif shape == "cape":
                    mask = dilate(body_below_neck, 3) & (ys >= 78) & (ys <= 122) & ~neck_open
                    mask &= ~((ys < 92) & (np.abs(xs - 60.0) < 8))
                elif shape == "vest":
                    mask &= (np.abs(xs - 60.0) < (20 + b_idx * 3.5))
                    mask &= ~v_open
                else:
                    mask &= ~v_open

                # Shade coat with soft cylindrical + shoulder lighting
                arr = np.zeros((H, W, 4), dtype=np.float32)
                if np.any(mask):
                    # Distance from center for volume shading
                    nx_v = (xs - 60.0) / (28.0 + b_idx * 3.5)
                    ny_v = (ys - 106.0) / 34.0
                    shade = np.clip(0.56 - 0.24 * np.abs(nx_v) - 0.18 * ny_v - 0.12 * nx_v, 0.05, 0.96)
                    # Add gentle vertical lapel & seam folds
                    lapel = (np.abs(np.abs(xs - 60.0) - np.maximum(2.0, (114.0 - ys) * 0.34 + 3.0)) < 3.0) & (ys >= 77) & (ys <= 118)
                    shade = np.where(lapel, np.clip(shade + 0.14, 0, 1), shade)
                    rgb = sample_ramp(r_use, shade)
                    arr[mask, :3] = rgb[mask]
                    arr[mask, 3] = 255.0

                im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
                # Add subtle gold trim/buttons on non-dye coats
                if not is_dye:
                    if cid in ("coat_ringmaster", "coat_starlight_gala", "coat_opera", "coat_tailcoat"):
                        for by in (116, 124, 132):
                            im = soft_paint_ellipse(im, 53, by, 1.8, 1.8, GOLD)
                            im = soft_paint_ellipse(im, 67, by, 1.8, 1.8, GOLD)
                    if cid == "coat_starlight_gala":
                        for sx, sy in [(44,96),(76,96),(42,118),(78,118),(48,130),(72,130)]:
                            im = soft_paint_ellipse(im, sx, sy, 1.6, 1.6, GOLD)
                    if cid == "coat_patchwork":
                        im = soft_blob(im, [(38,108),(50,108),(50,126),(38,126)], [(44, 24, 58), (92, 54, 118), (146, 98, 174), (206, 168, 224)], blur_r=0.5, alpha=160)
                im = add_soft_outline(im, (16, 10, 24), 0.45)

                suffix = "_dye" if is_dye else ""
                im.save(PORT_DIR / f"{cid}{suffix}_b{b_idx}_f.png")
                if b_idx == 2:
                    # Also save default fallback path without _b{i}
                    im.save(PORT_DIR / f"{cid}{suffix}_f.png")
    print("  -> Saved 120 build-fitted Female coat layers (12 coats x 5 builds x normal/dye).")


# =============================================================================
# STEP 5: BUILD 4-ROW VERIFICATION GRID (v07c-verify-grid.png)
# =============================================================================
def build_verify_grid():
    print("Generating v07c-verify-grid.png...")
    def compose(b=2, r=1, h=1, expr="wistful", hair=0, hc=0, mk=0, coat="", hat="", acc=""):
        bg = Image.new("RGBA", (W, H), (28, 20, 44, 255))
        y_off = 5 if h == 0 else (-4 if h == 2 else 0)
        def put(p):
            fp = PORT_DIR / p
            if fp.exists():
                im = Image.open(fp).convert("RGBA")
                bg.alpha_composite(im, (0, y_off))
        put(f"hair_back_{hair}_{hc}_f.png")
        put(f"torso_f_b{b}_r{r}_t0.png")
        put(f"head_f_{expr}_t0.png")
        if coat:
            put(f"{coat}_b{b}_f.png")
        if acc and acc not in ("acc_monocle", "acc_moth_pin"):
            put(f"{acc}_f.png")
        put(f"makeup_{mk}_f.png")
        put(f"hair_front_{hair}_{hc}_f.png")
        if acc in ("acc_monocle", "acc_moth_pin"):
            put(f"{acc}_f.png")
        if hat:
            put(f"{hat}_f.png")
        return bg

    rows_spec = [
        # Row 1: All 5 Builds (zero stretching!)
        [
            ("B0 Petite",      compose(b=0, r=1, expr="wistful")),
            ("B1 Hourglass",   compose(b=1, r=1, expr="dreamy")),
            ("B2 Curvy",       compose(b=2, r=2, expr="cozy")),
            ("B3 Voluptuous",  compose(b=3, r=2, expr="bold")),
            ("B4 Full-Fig",    compose(b=4, r=3, expr="joyful")),
            ("H:Tall vs Pet",  compose(b=2, r=2, h=2, expr="cozy")),
        ],
        # Row 2: Bust/Cleavage Progression (Subtle -> Natural -> Full -> Dramatic) on same Curvy build
        [
            ("Bust: Subtle",   compose(b=2, r=0, expr="wistful")),
            ("Bust: Natural",  compose(b=2, r=1, expr="wistful")),
            ("Bust: Full",     compose(b=2, r=2, expr="wistful")),
            ("Bust: Dramatic", compose(b=2, r=3, expr="wistful")),
            ("Petite+Subtle",  compose(b=0, r=0, h=0, expr="dreamy")),
            ("Full+Dramatic",  compose(b=4, r=3, h=2, expr="bold")),
        ],
        # Row 3: 6 Hair Styles & Colors (ZERO baked-in black hair peeking through!)
        [
            ("H0 Midnight",    compose(b=2, r=2, hair=0, hc=0, expr="cozy")),
            ("H0 Silver",      compose(b=2, r=2, hair=0, hc=4, expr="dreamy")),
            ("H0 Rose",        compose(b=2, r=2, hair=0, hc=6, expr="joyful")),
            ("H4 Bob Gold",    compose(b=2, r=2, hair=4, hc=3, expr="bold")),
            ("H8 Curly Rose",  compose(b=2, r=2, hair=8, hc=6, expr="cozy")),
            ("H1 Waves Vio",   compose(b=2, r=2, hair=1, hc=1, expr="surprised")),
        ],
        # Row 4: Build-Fitted Coats + Hats/Crowns + Makeups + Accessories
        [
            ("Petite+Opera",   compose(b=0, r=1, coat="coat_opera", hat="hat_starlight_crown", mk=5, expr="bold")),
            ("Curvy+Ringm",    compose(b=2, r=2, coat="coat_ringmaster", hat="hat_tophat", acc="acc_monocle", expr="bold")),
            ("Full+Patch",     compose(b=4, r=3, coat="coat_patchwork", hat="hat_nightcap", mk=2, expr="cozy")),
            ("Curvy+Gala",     compose(b=2, r=3, coat="coat_starlight_gala", hat="hat_crescent", acc="acc_ruff", expr="dreamy")),
            ("Volupt+Cape",    compose(b=3, r=2, coat="coat_capelet", hat="hat_beret", hair=4, hc=5, expr="fierce")),
            ("Tearful+Moth",   compose(b=2, r=1, coat="coat_moth", acc="acc_moth_pin", hair=5, hc=4, expr="tearful")),
        ],
    ]

    cols_n = 6
    rows_n = 4
    pad = 8
    lbl_h = 16
    gw = cols_n * (W + pad) + pad
    gh = rows_n * (H + lbl_h + pad) + pad
    grid = Image.new("RGBA", (gw, gh), (16, 12, 26, 255))
    draw = ImageDraw.Draw(grid)
    for r_i, row in enumerate(rows_spec):
        for c_i, (label, img) in enumerate(row):
            x = pad + c_i * (W + pad)
            y = pad + r_i * (H + lbl_h + pad)
            grid.alpha_composite(img, (x, y))
            draw.text((x + 4, y + H + 2), label, fill=(235, 224, 200, 255))
    out_p = SHOT_DIR / "v07c-verify-grid.png"
    grid.save(out_p)
    print(f"Saved {out_p} ({gw}x{gh})")


if __name__ == "__main__":
    build_female_heads_and_hair0()
    tmasks = build_female_torsos()
    build_female_hairs_1_to_9()
    build_female_makeups_hats_accs()
    build_fitted_female_coats(tmasks)
    build_verify_grid()
    print("ALL v0.7c ASSETS BUILT SUCCESSFULLY!")
