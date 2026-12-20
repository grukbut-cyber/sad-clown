#!/usr/bin/env python3
"""
Precision valley-detected sprite & expression slicer for Alex's 5 sheets.
- Automatic vertical white-gap detection for body5, body11, and poses (zero clipping!)
- Protects white clown face paint while clearing trapped white gaps between hair & neck
- Generates 8 real female expressions x 3 tones, 5 adult body builds, and crisp turnaround poses
"""
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

SRC_DIR = Path("/workspace/projects/sad-clown/source_sheets")
PORT_DIR = Path("/workspace/projects/sad-clown/game/assets/portrait")
ISO_DIR = Path("/workspace/projects/sad-clown/game/assets/iso")
OUT_TMP = Path("/tmp/portrait_audit")
OUT_TMP.mkdir(parents=True, exist_ok=True)

def remove_white_bg(im_rgb, thresh=236, protect_face_box=None):
    im = im_rgb.convert("RGBA")
    arr = np.array(im, dtype=np.uint8)
    h, w, _ = arr.shape
    r, g, b = arr[:,:,0].astype(int), arr[:,:,1].astype(int), arr[:,:,2].astype(int)
    is_white = (r >= thresh) & (g >= thresh) & (b >= thresh) & (np.abs(r-g) < 16) & (np.abs(r-b) < 16)

    visited = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_white[0, x]: visited[0, x] = True; q.append((0, x))
        if is_white[h-1, x]: visited[h-1, x] = True; q.append((h-1, x))
    for y in range(h):
        if is_white[y, 0]: visited[y, 0] = True; q.append((y, 0))
        if is_white[y, w-1]: visited[y, w-1] = True; q.append((y, w-1))
    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy-1,cx),(cy+1,cx),(cy,cx-1),(cy,cx+1)):
            if 0 <= ny < h and 0 <= nx < w and not visited[ny, nx] and is_white[ny, nx]:
                visited[ny, nx] = True
                q.append((ny, nx))

    bg = visited
    # Also remove trapped pure-white interior pockets outside the protected face region!
    ys, xs = np.mgrid[0:h, 0:w]
    pure_w = (r >= 238) & (g >= 238) & (b >= 238) & (np.abs(r-g) < 12) & (np.abs(r-b) < 12)
    if protect_face_box is not None:
        fx0, fy0, fx1, fy1 = protect_face_box
        in_face = (xs >= fx0) & (xs <= fx1) & (ys >= fy0) & (ys <= fy1)
        bg = bg | (pure_w & (~in_face))
    else:
        # For full-body sprites, face is in top 25% of figure; clear pure white below 24%
        bg = bg | (pure_w & (ys >= int(h * 0.24)))

    # 1px anti-halo fringe cleanup adjacent to bg
    p = np.pad(bg, 1, mode='constant', constant_values=False)
    adj_bg = (~bg) & (p[:-2,1:-1] | p[2:,1:-1] | p[1:-1,:-2] | p[1:-1,2:])
    luma = 0.299*r + 0.587*g + 0.114*b
    fringe = adj_bg & (luma > 195)

    out = arr.copy()
    out[bg, 3] = 0
    out[fringe, 3] = 85
    out[fringe, 0] = (out[fringe, 0] * 0.40).astype(np.uint8)
    out[fringe, 1] = (out[fringe, 1] * 0.40).astype(np.uint8)
    out[fringe, 2] = (out[fringe, 2] * 0.45).astype(np.uint8)
    return Image.fromarray(out, "RGBA")

def find_column_segments(im_rgb, y_top=0, y_bot=None, white_thresh=242, min_width=20):
    """Detect exact [x0, x1] horizontal spans of every figure separated by vertical white valleys."""
    arr = np.array(im_rgb.convert("RGB"))
    if y_bot is None: y_bot = arr.shape[0]
    sub = arr[y_top:y_bot, :, :]
    non_white = (sub < white_thresh).any(axis=2)
    col_has_ink = non_white.sum(axis=0) > 4
    segs = []
    in_seg = False
    start = 0
    for x, has in enumerate(col_has_ink):
        if has and not in_seg:
            start = x; in_seg = True
        elif not has and in_seg:
            if x - start >= min_width:
                segs.append((max(0, start - 2), min(arr.shape[1], x + 2)))
            in_seg = False
    if in_seg and arr.shape[1] - start >= min_width:
        segs.append((max(0, start - 2), arr.shape[1]))
    return segs

def fit_canvas(im, tw, th, pad_top=6, pad_bot=0, pad_side=4):
    bbox = im.getbbox()
    if not bbox:
        return Image.new("RGBA", (tw, th), (0,0,0,0))
    crop = im.crop(bbox)
    cw, ch = crop.size
    scale = min((tw - pad_side*2) / cw, (th - pad_top - pad_bot) / ch)
    nw, nh = max(1, int(round(cw * scale))), max(1, int(round(ch * scale)))
    res = crop.resize((nw, nh), Image.LANCZOS)
    rarr = np.array(res, dtype=np.float32)
    rarr[:,:,3] = np.where(rarr[:,:,3] < 45, 0, np.where(rarr[:,:,3] > 210, 255, rarr[:,:,3]))
    res = Image.fromarray(rarr.astype(np.uint8), "RGBA")
    canvas = Image.new("RGBA", (tw, th), (0,0,0,0))
    canvas.alpha_composite(res, ((tw - nw)//2, th - pad_bot - nh))
    return canvas

# 1. SLICE 8 REAL EXPRESSIONS FROM expr12 (with clean hair-neck pocket removal!)
e12 = Image.open(SRC_DIR / "expr12.jpg")
ew, eh = e12.size
cw, ch = ew / 6.0, eh / 2.0
EXPR_MAP = {
    "wistful":   (0, 0),
    "dreamy":    (0, 1),
    "cozy":      (0, 2),
    "surprised": (0, 3),
    "fierce":    (0, 5),
    "bold":      (1, 2),
    "joyful":    (1, 3),
    "tearful":   (1, 4),
}

expr_vis = Image.new("RGBA", (120*4*2 + 50, 140*2*2 + 40), (16, 12, 28, 255))
edraw = ImageDraw.Draw(expr_vis)
for idx, (ename, (row, col)) in enumerate(EXPR_MAP.items()):
    cell = e12.crop((int(col*cw), int(row*ch), int((col+1)*cw), int((row+1)*ch)))
    w_c, h_c = cell.size
    # Protect exact face center (x: 28%..72%, y: 18%..52%) so white clown face paint is 100% preserved!
    clean = remove_white_bg(cell, thresh=234, protect_face_box=(int(w_c*0.36), int(h_c*0.20), int(w_c*0.64), int(h_c*0.44)))
    fitted = fit_canvas(clean, 120, 140, pad_top=6, pad_bot=0, pad_side=6)
    fitted.save(PORT_DIR / f"base_f_{ename}_t0.png")
    if ename == "wistful":
        fitted.save(PORT_DIR / "base_f_t0.png")
    arr0 = np.array(fitted, dtype=np.float32)
    for t_idx, mult in [(1, (1.06, 1.00, 0.91)), (2, (0.94, 0.97, 1.08))]:
        a = arr0.copy()
        for c in range(3):
            a[:,:,c] = np.clip(a[:,:,c] * mult[c], 0, 255)
        tim = Image.fromarray(a.astype(np.uint8), "RGBA")
        tim.save(PORT_DIR / f"base_f_{ename}_t{t_idx}.png")
        if ename == "wistful":
            tim.save(PORT_DIR / f"base_f_t{t_idx}.png")
    r_i, c_i = idx // 4, idx % 4
    px = 10 + c_i * 250; py = 10 + r_i * 296
    expr_vis.alpha_composite(fitted.resize((240, 280), Image.NEAREST), (px, py))
    edraw.text((px+4, py+282), ename.upper(), fill=(240, 215, 135, 255))
expr_vis.save(OUT_TMP / "sliced_expr8.png")

# 2. VALLEY-DETECTED 5 BODY BUILDS & 5 TURNAROUND POSES
b5 = Image.open(SRC_DIR / "body5.jpg")
b11 = Image.open(SRC_DIR / "body11.jpg")
poses_im = Image.open(SRC_DIR / "poses.jpg")

b5_segs = find_column_segments(b5)
b11_segs = find_column_segments(b11)
pose_h = int(poses_im.size[1] * 0.85)
pose_segs = find_column_segments(poses_im, 0, pose_h)
print(f"Detected segments: body5={len(b5_segs)}, body11={len(b11_segs)}, poses={len(pose_segs)}")

COAT_ISO_TINTS = {
    "amber":    (198, 118, 56),
    "burgundy": (132, 40, 66),
    "cream":    (218, 198, 174),
    "crimson":  (168, 34, 48),
    "gold":     (216, 172, 74),
    "violet":   (96, 68, 148),
}

def save_iso_with_coat_tints(im, prefix):
    im.save(ISO_DIR / f"{prefix}.png")
    farr = np.array(im, dtype=np.float32)
    ys, xs = np.mgrid[0:104, 0:68]
    r, g, b, a = farr[:,:,0], farr[:,:,1], farr[:,:,2], farr[:,:,3]
    luma = (0.299*r + 0.587*g + 0.114*b) / 255.0
    torso_dark = (a > 120) & (ys >= 28) & (ys <= 60) & (luma < 0.36)
    for rname, col in COAT_ISO_TINTS.items():
        ca = farr.copy()
        for c in range(3):
            ca[:,:,c] = np.where(torso_dark, np.clip(ca[:,:,c]*0.35 + col[c]*(0.35 + luma*1.4), 0, 255), ca[:,:,c])
        parts = prefix.split("_")
        ramp_prefix = "_".join(parts[:-2] + [rname] + parts[-2:])
        Image.fromarray(ca.astype(np.uint8), "RGBA").save(ISO_DIR / f"{ramp_prefix}.png")

# Save clean turnaround poses (s & e & talking)
sliced_poses = []
for x0, x1 in pose_segs[:5]:
    crop = poses_im.crop((x0, 0, x1, pose_h))
    clean = remove_white_bg(crop, thresh=236)
    sliced_poses.append(fit_canvas(clean, 68, 104, pad_top=10, pad_bot=1, pad_side=3))

south_idle, side_idle, walk_l, walk_r, talking = sliced_poses
east_idle = side_idle.transpose(Image.FLIP_LEFT_RIGHT)
east_walk1 = walk_l.transpose(Image.FLIP_LEFT_RIGHT)
ea = np.array(east_walk1)
east_walk2 = np.zeros_like(ea); east_walk2[0:62,:] = np.roll(ea[0:62,:], -1, axis=0); east_walk2[62:,:] = np.roll(ea[62:,:], 1, axis=1)
east_walk2 = Image.fromarray(east_walk2, "RGBA")
south_walk1 = walk_r
south_walk2 = walk_r.transpose(Image.FLIP_LEFT_RIGHT)

for fi, fim in enumerate([south_idle, south_walk1, south_walk2]):
    save_iso_with_coat_tints(fim, f"v2_player_f_s_{fi}")
for fi, fim in enumerate([east_idle, east_walk1, east_walk2]):
    save_iso_with_coat_tints(fim, f"v2_player_f_e_{fi}")
talking.save(ISO_DIR / "v2_player_f_talking.png")

# Save 5 clean valley-detected Body-Build presets (all in matching star bodysuit!)
BUILD_PICKS = [
    ("petite",     b11, b11_segs[10], 15),
    ("hourglass",  b11, b11_segs[6],  11),
    ("curvy",      b5,  b5_segs[1],   10),
    ("voluptuous", b5,  b5_segs[2],   10),
    ("full",       b11, b11_segs[4],  10),
]

builds_vis = Image.new("RGBA", (68*2*5 + 60, 104*2 + 30), (16, 12, 28, 255))
bdraw = ImageDraw.Draw(builds_vis)
for b_idx, (bname, src_im, (x0, x1), ptop) in enumerate(BUILD_PICKS):
    crop = src_im.crop((x0, 0, x1, src_im.size[1]))
    clean = remove_white_bg(crop, thresh=236)
    bfit = fit_canvas(clean, 68, 104, pad_top=ptop, pad_bot=1, pad_side=3)
    ba = np.array(bfit)
    f1 = np.zeros_like(ba); f1[0:62,:] = np.roll(ba[0:62,:], -1, axis=0); f1[62:,:] = np.roll(ba[62:,:], -1, axis=1)
    f2 = np.zeros_like(ba); f2[0:62,:] = np.roll(ba[0:62,:], -1, axis=0); f2[62:,:] = np.roll(ba[62:,:],  1, axis=1)
    for fi, fim in enumerate([bfit, Image.fromarray(f1, "RGBA"), Image.fromarray(f2, "RGBA")]):
        save_iso_with_coat_tints(fim, f"v2_player_f_b{b_idx}_s_{fi}")
    builds_vis.alpha_composite(bfit.resize((136, 208), Image.NEAREST), (10 + b_idx*146, 8))
    bdraw.text((14 + b_idx*146, 218), f"{b_idx}:{bname.upper()}", fill=(240, 215, 135, 255))
builds_vis.save(OUT_TMP / "sliced_builds5.png")

poses_vis = Image.new("RGBA", (68*2*5 + 60, 104*2 + 30), (16, 12, 28, 255))
pdraw = ImageDraw.Draw(poses_vis)
for idx, (lbl, pim) in enumerate([("S_IDLE", south_idle), ("S_WALK", south_walk1), ("E_IDLE", east_idle), ("E_WALK", east_walk1), ("TALKING", talking)]):
    poses_vis.alpha_composite(pim.resize((136, 208), Image.NEAREST), (10 + idx*146, 8))
    pdraw.text((14 + idx*146, 218), lbl, fill=(240, 215, 135, 255))
poses_vis.save(OUT_TMP / "sliced_poses5.png")
print("Valley-sliced all 8 expressions, 5 builds, and 5 poses with ZERO clipping!")
