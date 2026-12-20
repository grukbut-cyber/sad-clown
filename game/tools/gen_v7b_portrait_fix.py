#!/usr/bin/env python3
"""
v0.7b Goth-Circus Base Female + Clean Male Base + Full Customization & Dynamic Expressions Generator.
"""
import math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

PORT_DIR = Path("/workspace/projects/sad-clown/game/assets/portrait")
ORIG_M_DIR = Path("/workspace/projects/sad-clown/game/tools/backup_v7a_bases")
ORIG_F_DIR = Path("/workspace/projects/sad-clown/game/tools/backup_v7b_goth_f")
SHOT_DIR = Path("/workspace/projects/sad-clown/screenshots")
SHOT_DIR.mkdir(parents=True, exist_ok=True)
W, H = 120, 140

LM = {
    "f": {
        "crown": (57, 17),
        "head_cx": 57, "head_cy": 45, "head_rx": 20, "head_ry": 24,
        "tilt_deg": 0.0,
        "part": (57, 25),
        "ear": (76, 46),
        "brow_l": (49, 39), "brow_r": (65, 39),
        "eye_l": (49, 44), "eye_r": (66, 44),
        "nose": (57, 52),
        "cheek_l": (46, 53), "cheek_r": (68, 53),
        "mouth": (57, 61),
        "chin": (57, 68),
        "neck_c": (57, 74),
        "ruff_c": (57, 77), "ruff_rx": 28, "ruff_ry": 13, "ruff_ang": 0.0,
        "lapel_l": (40, 96), "lapel_r": (74, 96),
        "chest_c": (57, 102),
        "sh_l": (33, 83), "sh_r": (83, 83),
        "collar_c": (57, 86),
        "moth_pin": (74, 34),
    },
    "m": {
        "crown": (50, 7),
        "head_cx": 48, "head_cy": 27, "head_rx": 22, "head_ry": 23,
        "tilt_deg": -10.0,
        "part": (38, 16),
        "ear": (65, 33),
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

def close(m, iters=2):
    return erode(dilate(m, iters), iters)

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
    mask = ma > 0.02
    cy, cx = ys[mask].mean(), xs[mask].mean()
    ry = max(2.0, (ys[mask].max() - ys[mask].min()) * 0.55)
    rx = max(2.0, (xs[mask].max() - xs[mask].min()) * 0.55)
    lx, ly = light_dir
    shade = np.clip(0.48 + 0.42*(((xs-cx)/rx)*lx + ((ys-cy)/ry)*ly) + 0.14*(ma - 0.5), 0.0, 1.0)
    rgb = sample_ramp(ramp, shade)
    arr = np.array(canvas, dtype=np.float32)
    a_src = (ma * (alpha / 255.0))[..., None]
    a_dst = arr[..., 3:4] / 255.0
    out_a = a_src + a_dst * (1.0 - a_src)
    safe_a = np.maximum(out_a, 1e-6)
    arr[..., :3] = (rgb * a_src + arr[..., :3] * a_dst * (1.0 - a_src)) / safe_a
    arr[..., 3:4] = out_a * 255.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

def soft_stroke(canvas, pts, width, ramp, alpha=255, blur_r=0.7):
    m = Image.new("L", (W, H), 0)
    d = ImageDraw.Draw(m)
    d.line(pts, fill=255, width=width, joint="curve")
    for px, py in pts:
        r = width * 0.45
        d.ellipse([px-r, py-r, px+r, py+r], fill=255)
    if blur_r > 0:
        m = m.filter(ImageFilter.GaussianBlur(blur_r))
    ma = np.array(m, dtype=np.float32) / 255.0
    if ma.max() < 0.01:
        return canvas
    ys, xs = np.mgrid[0:H, 0:W]
    mask = ma > 0.02
    cy, cx = ys[mask].mean(), xs[mask].mean()
    ry = max(2.0, (ys[mask].max() - ys[mask].min()) * 0.6)
    rx = max(2.0, (xs[mask].max() - xs[mask].min()) * 0.6)
    shade = np.clip(0.45 - 0.35*((xs-cx)/rx) - 0.35*((ys-cy)/ry) + 0.15*ma, 0.0, 1.0)
    rgb = sample_ramp(ramp, shade)
    arr = np.array(canvas, dtype=np.float32)
    a_src = (ma * (alpha / 255.0))[..., None]
    a_dst = arr[..., 3:4] / 255.0
    out_a = a_src + a_dst * (1.0 - a_src)
    safe_a = np.maximum(out_a, 1e-6)
    arr[..., :3] = (rgb * a_src + arr[..., :3] * a_dst * (1.0 - a_src)) / safe_a
    arr[..., 3:4] = out_a * 255.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

def alpha_blend_layer(base_im, top_im):
    out = base_im.copy()
    out.alpha_composite(top_im)
    return out

def sample_patch_color(arr, cx, cy, r=2):
    x0, x1 = max(0, int(cx)-r), min(W, int(cx)+r+1)
    y0, y1 = max(0, int(cy)-r), min(H, int(cy)+r+1)
    patch = arr[y0:y1, x0:x1, :3]
    return tuple(int(round(v)) for v in patch.mean(axis=(0,1)))

def draw_star(im, cx, cy, r, ramp, alpha=230):
    pts = [(cx + math.cos(k*math.pi/4.0)*(r if k%2==0 else r*0.38), cy + math.sin(k*math.pi/4.0)*(r if k%2==0 else r*0.38)) for k in range(8)]
    return soft_blob(im, pts, ramp, blur_r=0.35, alpha=alpha)

def draw_crescent(im, cx, cy, r, ramp, alpha=230):
    im = soft_paint_ellipse(im, cx, cy, r, r, ramp, alpha=alpha)
    arr = np.array(im, dtype=np.float32)
    ys, xs = np.mgrid[0:H, 0:W]
    d = np.sqrt((xs - (cx + r*0.42))**2 + (ys - (cy - r*0.18))**2)
    arr[:,:,3] *= np.clip((d - r*0.72) / 0.9, 0.0, 1.0)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

def draw_diamond(im, cx, cy, rx, ry, ramp, alpha=190):
    return soft_blob(im, [(cx, cy-ry), (cx+rx, cy), (cx, cy+ry), (cx-rx, cy)], ramp, blur_r=0.45, alpha=alpha)

GOLD_RAMP = [(84,56,22), (144,104,42), (198,154,72), (238,206,124), (252,238,186)]
SILVER_RAMP = [(66,72,94), (116,124,152), (168,176,202), (214,220,238), (244,246,252)]
SATIN_DARK = [(14,10,22), (28,22,42), (48,38,68), (74,62,98), (110,96,134)]
GOTH_TUNIC = [(18,15,24), (36,30,46), (58,48,72), (86,74,104), (122,108,142)]

# ---------------------------------------------------------------------------
# Segment pristine original male AND new goth female portraits
# ---------------------------------------------------------------------------
def segment_male():
    im = Image.open(ORIG_M_DIR / "base_m_t0.png").convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    r, g, b, a = arr[:,:,0]/255.0, arr[:,:,1]/255.0, arr[:,:,2]/255.0, arr[:,:,3]
    ys, xs = np.mgrid[0:H, 0:W]
    solid = a > 20
    luma = 0.299*r + 0.587*g + 0.114*b
    warmth = r - b

    lm = LM["m"]
    rcx, rcy = lm["ruff_c"]
    ang = np.deg2rad(lm["ruff_ang"])
    dx, dy = xs - rcx, ys - rcy
    rx_t = dx*np.cos(ang) - dy*np.sin(ang)
    ry_t = dx*np.sin(ang) + dy*np.cos(ang)
    ruff_zone = ((rx_t / (lm["ruff_rx"] + 2.0))**2 + (ry_t / (lm["ruff_ry"] + 1.5))**2) <= 1.0
    face_ell = ((xs - 45.0)/20.0)**2 + ((ys - 34.0)/22.5)**2 <= 1.0
    ruff_mask = solid & ruff_zone & (~face_ell) & (luma > 0.16) & (warmth > 0.05)
    ruff_mask = close(ruff_mask, 2) & solid & ruff_zone & (~face_ell)
    shirt_zone = (xs >= 30) & (xs <= 60) & (ys >= 76) & (ys <= 129)
    shirt_mask = shirt_zone & (luma > 0.22) & (g > 0.16) & (warmth > 0.05)
    shirt_mask = close(shirt_mask, 3) & shirt_zone & solid & (~ruff_mask)
    belt_mask = (xs >= 30) & (xs <= 56) & (ys >= 127) & solid
    coat_mask = ((ys >= 48) | ((ys >= 42) & (xs >= 70))) & solid & (~ruff_mask) & (~face_ell) & (~shirt_mask) & (~belt_mask)
    hair_mask = solid & (ys <= 38) & ((luma < 0.32) | (ys <= 11)) & (~((ys >= 14) & (xs >= 31) & (xs <= 60) & (luma > 0.28)))
    hair_mask = hair_mask & (~((ys >= 26) & (xs >= 30) & (xs <= 68))) & (~ruff_mask)
    return {"im": im, "arr": arr, "a": a, "luma": luma, "solid": solid,
            "coat": coat_mask, "shirt": shirt_mask, "ruff": ruff_mask, "hair": hair_mask, "belt": belt_mask}

def segment_female_goth():
    im = Image.open(ORIG_F_DIR / "base_f_t0.png").convert("RGBA")
    arr = np.array(im, dtype=np.float32)
    r, g, b, a = arr[:,:,0]/255.0, arr[:,:,1]/255.0, arr[:,:,2]/255.0, arr[:,:,3]
    ys, xs = np.mgrid[0:H, 0:W]
    solid = a > 20
    luma = 0.299*r + 0.587*g + 0.114*b
    face_ell = ((xs - 57.0)/16.5)**2 + ((ys - 50.0)/17.5)**2 <= 1.0
    ear_neck = ((xs >= 46) & (xs <= 68) & (ys >= 65) & (ys <= 82))
    hair_mask = solid & (luma < 0.24) & (~face_ell) & (~ear_neck) & (ys <= 78)
    # Sculpted symmetric open-front coat silhouette over her shoulders (y>=79) & arms framing the star-print bodysuit!
    body_below = solid & (ys >= 79)
    center_v = (ys >= 79) & (xs > (44 - (ys - 80)*0.03)) & (xs < (70 + (ys - 80)*0.03))
    coat_mask = dilate(body_below, 2) & (~center_v) & (ys >= 79)
    neck_cut = ((xs - 57.0)/14.0)**2 + ((ys - 74.0)/10.0)**2 <= 1.0
    coat_mask = coat_mask & (~neck_cut) & (~face_ell)
    return {"im": im, "arr": arr, "a": a, "luma": luma, "solid": solid,
            "coat": coat_mask, "shirt": np.zeros_like(solid), "ruff": np.zeros_like(solid),
            "hair": hair_mask, "belt": np.zeros_like(solid)}

SEG = {"f": segment_female_goth(), "m": segment_male()}

# ---------------------------------------------------------------------------
# 0. CLEAN BASES: Keep new goth base_f_t0..2, build goth-circus under-tunic base_m_t0..2
# ---------------------------------------------------------------------------
def gen_bases():
    # Ensure base_f_t0..2 are pristine copies from ORIG_F_DIR
    for t in (0, 1, 2):
        Image.open(ORIG_F_DIR / f"base_f_t{t}.png").save(PORT_DIR / f"base_f_t{t}.png")

    # Build clean goth-circus dark star-trimmed under-tunic base_m_t0..2 (NO baked coat, NO baked ruff!)
    ys, xs = np.mgrid[0:H, 0:W]
    seg = SEG["m"]
    lm = LM["m"]
    sh_l, sh_r = lm["sh_l"], lm["sh_r"]
    ncx, ncy = lm["neck_c"]
    ccx, ccy = lm["collar_c"]
    chx, chy = lm["chin"]

    for t in (0, 1, 2):
        orig = Image.open(ORIG_M_DIR / f"base_m_t{t}.png").convert("RGBA")
        oarr = np.array(orig, dtype=np.float32)
        skin_mid = sample_patch_color(oarr, chx + 9, chy - 6, 2)
        skin_sh  = tuple(max(0, int(c*0.68)) for c in skin_mid)
        skin_hi  = tuple(min(255, int(c*1.12)) for c in skin_mid)
        skin_ramp = [skin_sh, skin_mid, skin_hi]

        keep_head = seg["solid"] & (~seg["ruff"]) & (~seg["coat"]) & (~seg["shirt"]) & (~seg["belt"])
        head_im = Image.fromarray(np.clip(np.where(keep_head[..., None], oarr, 0.0), 0, 255).astype(np.uint8), "RGBA")

        body_im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        torso_pts = [
            (sh_l[0] - 16, H), (sh_l[0] - 10, sh_l[1] + 22), (sh_l[0] - 2, sh_l[1] + 2),
            (ncx - 16, ncy + 2), (ncx + 14, ncy - 4), (sh_r[0] - 2, sh_r[1] - 2),
            (sh_r[0] + 12, sh_r[1] + 18), (sh_r[0] + 16, H),
        ]
        body_im = soft_blob(body_im, torso_pts, GOTH_TUNIC, blur_r=1.0, alpha=255, light_dir=(-0.6, -0.5))
        barr = np.array(body_im, dtype=np.float32)
        t_solid = barr[:,:,3] > 20
        rib = 0.05 * np.sin((xs - ccx) * 1.1)
        side_sh = np.clip((xs - (ccx - 10)) / 58.0, 0.0, 1.0) * 0.25
        for c in range(3):
            barr[:,:,c] = np.where(t_solid, np.clip(barr[:,:,c] * (1.0 + rib - side_sh), 0, 255), barr[:,:,c])
        orig_torso = dilate(seg["coat"] | seg["shirt"] | seg["belt"], 1) | (
            (ys >= ncy - 2) & (ys <= ncy + 22) & (xs >= sh_l[0] - 2) & (xs <= sh_r[0] + 2)
        )
        barr[:,:,3] = np.where(orig_torso, barr[:,:,3], 0.0)
        body_im = Image.fromarray(np.clip(barr, 0, 255).astype(np.uint8), "RGBA")

        # Natural painted neck
        neck_pts = [(chx-3, chy-4), (chx+16, chy-12), (ncx+12, ncy+8), (ccx+4, ccy-6), (ccx-8, ccy-7), (chx-5, chy+4)]
        body_im = soft_blob(body_im, neck_pts, skin_ramp, blur_r=0.9, alpha=255, light_dir=(-0.5, -0.6))
        body_im = soft_paint_ellipse(body_im, chx+5, chy+1, 10, 4.5, [skin_sh, skin_mid], angle_deg=-15, alpha=150)

        # Gold-trimmed goth-circus tunic neckline & subtle gold stars!
        body_im = soft_stroke(body_im, [(ncx-14, ncy+4), (ccx-6, ccy-4), (ccx+5, ccy-5), (ncx+14, ncy+1)], 2, GOLD_RAMP, alpha=220, blur_r=0.5)
        for sx, sy in [(ccx-14, ccy+14), (ccx+12, ccy+12), (ccx-4, ccy+28), (ccx+18, ccy+34), (ccx-18, ccy+38)]:
            body_im = draw_star(body_im, sx, sy, 2.3, GOLD_RAMP, alpha=190)

        final_m = alpha_blend_layer(body_im, head_im)
        final_m.save(PORT_DIR / f"base_m_t{t}.png")
    print("Saved goth base_f_t0..2 and goth-circus under-tunic base_m_t0..2.")

# ---------------------------------------------------------------------------
# 1. COATS (12 distinct seamless coats x 2 genders + dye bases)
# ---------------------------------------------------------------------------
COAT_SPECS = {
    "coat_patchwork":     {"ramp": [(20,14,32), (44,26,56), (72,42,82), (104,64,108), (138,96,136)], "style": "patchwork"},
    "coat_waistcoat":     {"ramp": [(26,12,28), (58,24,54), (96,40,80), (134,64,108), (176,108,144)], "style": "waistcoat"},
    "coat_capelet":       {"ramp": [(30,10,18), (68,20,34), (112,34,50), (154,56,68), (196,94,98)], "style": "capelet"},
    "coat_opera":         {"ramp": [(34,8,16), (82,16,30), (136,28,46), (178,48,62), (216,96,100)], "style": "opera"},
    "coat_ringmaster":    {"ramp": [(38,10,14), (96,20,26), (154,34,38), (194,58,52), (230,114,92)], "style": "ringmaster"},
    "coat_silk":          {"ramp": [(12,22,36), (24,48,72), (42,84,114), (74,126,154), (126,178,198)], "style": "silk"},
    "coat_bolero":        {"ramp": [(38,18,12), (88,42,24), (144,74,40), (188,112,62), (226,158,102)], "style": "bolero"},
    "coat_moth":          {"ramp": [(22,20,36), (52,48,76), (92,86,124), (142,134,174), (194,186,218)], "style": "moth"},
    "coat_harlequin":     {"ramp": [(18,14,24), (38,30,48), (66,52,82), (98,80,116), (142,122,158)],
                           "alt_ramp": [(36,12,24), (82,24,46), (132,40,68), (174,68,94), (210,112,132)], "style": "harlequin"},
    "coat_pierrot_cape":  {"ramp": [(10,14,34), (22,32,74), (40,58,118), (74,98,162), (132,156,208)], "style": "pierrot"},
    "coat_brass_tailcoat":{"ramp": [(24,20,16), (54,44,32), (92,74,50), (136,110,72), (186,154,104)], "style": "tailcoat"},
    "coat_starlight_gala":{"ramp": [(10,12,36), (22,28,76), (38,50,122), (66,86,168), (118,144,214)], "style": "gala"},
}

def gen_coats():
    ys, xs = np.mgrid[0:H, 0:W]
    for g in ("f", "m"):
        seg = SEG[g]
        lm = LM[g]
        coat_m = seg["coat"]
        slx, sly = lm["sh_l"]; srx, sry = lm["sh_r"]
        lx, ly = lm["lapel_l"]; rx, ry = lm["lapel_r"]
        cx, cy = lm["chest_c"]; ncx, ncy = lm["neck_c"]

        if g == "m":
            luma = seg["luma"]
            c_luma = luma[coat_m]
            lo, hi = np.percentile(c_luma, 5), np.percentile(c_luma, 96)
            norm_l = np.clip((luma - lo) / max(hi - lo, 0.08), 0.0, 1.0)
            coat_alpha = np.where(coat_m, seg["a"], 0.0)
        else:
            # Smooth sculpted 3D velvet lighting field over female shoulders, arms & lapels (zero skin texture bleed!)
            # Directional light from top-left (-0.55, -0.6) + soft arm cylindrical shading
            arm_l = np.exp(-((xs - 24.0)/16.0)**2) * 0.25
            arm_r = np.exp(-((xs - 84.0)/22.0)**2) * 0.30
            fold = 0.07 * np.sin((xs - 50.0)*0.22 + (ys - 70.0)*0.08)
            norm_l = np.clip(0.58 - (xs - 50.0)*0.0048 - (ys - 72.0)*0.0035 + arm_l + arm_r + fold, 0.08, 0.96)
            # Soft feathered alpha edge on coat_m
            m_im = Image.fromarray((coat_m.astype(np.uint8) * 255), "L").filter(ImageFilter.GaussianBlur(0.65))
            coat_alpha = np.array(m_im, dtype=np.float32)

        weave = 0.025 * np.sin(xs * 0.9 + ys * 0.4) * np.cos(ys * 0.8)
        norm_l = np.clip(norm_l + weave, 0.0, 1.0)

        def add_bridge(im, ramp):
            if g == "f":
                # Clean tailored shawl-collar lapels framing the open center front
                im = soft_stroke(im, [(slx+4, sly-2), (lx+5, ly+8), (lx+3, H)], 5, ramp[1:], alpha=245, blur_r=0.7)
                im = soft_stroke(im, [(srx-12, sry-1), (rx-4, ry+8), (rx-2, H)], 6, ramp[1:], alpha=245, blur_r=0.7)
                return im
            bridge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            bridge = soft_blob(bridge, [(slx-2, sly+6), (slx+2, sly-3), (ncx-12, ncy+4), (lx+3, ly+4), (slx+2, sly+16)], ramp, blur_r=0.8, alpha=245)
            bridge = soft_blob(bridge, [(ncx+12, ncy-2), (srx-2, sry-4), (srx+4, sry+10), (rx+6, ry+4), (rx-2, ry-8)], ramp, blur_r=0.8, alpha=245)
            barr = np.array(bridge, dtype=np.float32)
            barr[:,:,3] = np.where(ys >= ncy - 1, barr[:,:,3], 0.0)
            return alpha_blend_layer(Image.fromarray(np.clip(barr, 0, 255).astype(np.uint8), "RGBA"), im)

        dye_ramp = [(18,16,28), (48,46,66), (92,88,116), (146,142,172), (208,204,226)]
        dye_arr = np.zeros((H, W, 4), dtype=np.float32)
        dye_arr[:,:,:3] = sample_ramp(dye_ramp, norm_l)
        dye_arr[:,:,3] = coat_alpha
        add_bridge(Image.fromarray(np.clip(dye_arr, 0, 255).astype(np.uint8), "RGBA"), dye_ramp).save(PORT_DIR / f"coat_patchwork_dye_{g}.png")

        for cid, spec in COAT_SPECS.items():
            rgb = sample_ramp(spec["ramp"], norm_l)
            arr = np.zeros((H, W, 4), dtype=np.float32)
            arr[:,:,:3] = rgb
            arr[:,:,3] = coat_alpha
            style = spec["style"]
            if style == "harlequin":
                alt_rgb = sample_ramp(spec["alt_ramp"], norm_l)
                right_half = (xs > cx + 4) & (coat_alpha > 20)
                diamond = (((xs + ys) // 7 + (xs - ys) // 7) % 2 == 0) & right_half
                arr[:,:,:3] = np.where(right_half[..., None], alt_rgb, arr[:,:,:3])
                arr[:,:,:3] = np.where(diamond[..., None], arr[:,:,:3] * 0.78 + 20, arr[:,:,:3])
            elif style == "bolero":
                q = (np.abs(((xs + ys) % 10) - 5) <= 0.7) | (np.abs(((xs - ys) % 10) - 5) <= 0.7)
                arr[:,:,:3] = np.where((q & (coat_alpha > 20))[..., None], arr[:,:,:3] * 0.80, arr[:,:,:3])
            elif style == "silk":
                sheen = np.exp(-((xs - 0.65*ys - 22.0) / 14.0)**2) * 0.35
                arr[:,:,:3] = np.where((coat_alpha > 20)[..., None], np.clip(arr[:,:,:3] + sheen[..., None]*120, 0, 255), arr[:,:,:3])

            im = add_bridge(Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA"), spec["ramp"])
            det = Image.new("RGBA", (W, H), (0, 0, 0, 0))

            if style == "patchwork":
                det = soft_blob(det, [(82,92),(98,90),(100,110),(84,112)], [(64,22,26),(116,42,40),(158,68,54)], blur_r=0.6, alpha=210)
                det = soft_blob(det, [(18,88),(28,88),(26,104),(16,103)], [(64,22,26),(116,42,40),(158,68,54)], blur_r=0.6, alpha=200)
            elif style == "waistcoat":
                det = soft_stroke(det, [(lx+2, ly-6), (lx+1, ly+20), (lx-2, ly+46)], 4, SATIN_DARK, alpha=230, blur_r=0.6)
                det = soft_stroke(det, [(rx+4, ry-12), (rx-3, ry+14), (rx-8, ry+46)], 5, SATIN_DARK, alpha=230, blur_r=0.6)
                det = soft_stroke(det, [(cx+12, cy+16), (cx+22, cy+23), (cx+32, cy+18)], 2, GOLD_RAMP, alpha=235, blur_r=0.4)
            elif style == "capelet":
                cape_pts = [(slx-10, sly+18), (slx-2, sly-3), (cx, cy-18), (srx+4, sry-3), (srx+12, sry+22),
                            (srx+4, sry+34), (rx+8, ry+18), (cx+4, cy+12), (lx-4, ly+14), (slx-10, sly+26)]
                det = soft_blob(det, cape_pts, spec["ramp"], blur_r=0.9, alpha=240)
                det = soft_stroke(det, [(slx-8, sly+24), (lx-2, ly+14), (cx+4, cy+12), (rx+8, ry+18), (srx+10, sry+26)], 2, GOLD_RAMP, alpha=210, blur_r=0.5)
                det = soft_paint_ellipse(det, cx+2, cy-12, 3.2, 3.2, GOLD_RAMP, alpha=245)
            elif style == "opera":
                det = soft_stroke(det, [(lx+1, ly-8), (lx-1, ly+18), (lx-4, ly+50)], 6, SATIN_DARK, alpha=240, blur_r=0.7)
                det = soft_stroke(det, [(rx+6, ry-14), (rx-2, ry+14), (rx-8, ry+48)], 7, SATIN_DARK, alpha=240, blur_r=0.7)
                det = soft_stroke(det, [(rx+10, ry-12), (rx+2, ry+14), (rx-4, ry+48)], 2, GOLD_RAMP, alpha=210, blur_r=0.4)
            elif style == "ringmaster":
                det = soft_paint_ellipse(det, slx, sly+1, 8.5, 4.0, GOLD_RAMP, angle_deg=-25, alpha=245)
                det = soft_paint_ellipse(det, srx-4, sry+3, 10.5, 4.6, GOLD_RAMP, angle_deg=22, alpha=245)
                for by in (ly+8, ly+20, ly+32):
                    det = soft_stroke(det, [(rx-4, by), (rx+12, by-2)], 2, GOLD_RAMP, alpha=235, blur_r=0.35)
                    det = soft_paint_ellipse(det, rx-4, by, 2.2, 2.2, GOLD_RAMP, alpha=250)
                    det = soft_paint_ellipse(det, lx-1, by+2, 2.0, 2.0, GOLD_RAMP, alpha=240)
            elif style == "silk":
                det = soft_stroke(det, [(lx+2, ly-6), (lx, ly+22), (lx-3, ly+50)], 2, GOLD_RAMP, alpha=220, blur_r=0.45)
                det = soft_stroke(det, [(rx+4, ry-12), (rx-2, ry+14), (rx-8, ry+48)], 2, GOLD_RAMP, alpha=220, blur_r=0.45)
                det = soft_paint_ellipse(det, rx-1, ry+4, 3.0, 3.0, SILVER_RAMP, alpha=240)
            elif style == "bolero":
                det = soft_stroke(det, [(lx+2, ly-6), (lx-1, ly+22), (lx-3, ly+48)], 3, [(160,126,92),(212,182,142),(242,224,194)], alpha=220, blur_r=0.5)
                det = soft_stroke(det, [(rx+4, ry-12), (rx-2, ry+14), (rx-8, ry+48)], 3, [(160,126,92),(212,182,142),(242,224,194)], alpha=220, blur_r=0.5)
            elif style == "moth":
                cape_pts = [(slx-10, sly+16), (slx, sly-3), (cx, cy-18), (srx+4, sry-3), (srx+12, sry+24),
                            (srx+6, sry+36), (rx+10, ry+22), (cx+4, cy+10), (lx-4, ly+14), (slx-10, sly+26)]
                det = soft_blob(det, cape_pts, spec["ramp"], blur_r=0.9, alpha=230)
                det = soft_paint_ellipse(det, srx-4, sry+16, 5.2, 4.0, GOLD_RAMP, angle_deg=15, alpha=220)
                det = soft_paint_ellipse(det, srx-4, sry+16, 2.3, 2.0, SATIN_DARK, alpha=235)
                det = soft_paint_ellipse(det, slx-1, sly+12, 3.6, 3.0, GOLD_RAMP, angle_deg=-15, alpha=210)
                det = soft_paint_ellipse(det, slx-1, sly+12, 1.6, 1.4, SATIN_DARK, alpha=230)
            elif style == "harlequin":
                for by in (ly+8, ly+22, ly+36):
                    det = soft_paint_ellipse(det, rx-3, by, 2.5, 2.5, SILVER_RAMP, alpha=245)
            elif style == "pierrot":
                cape_pts = [(slx-10, sly+20), (slx-1, sly-3), (cx, cy-18), (srx+4, sry-3), (srx+12, sry+26),
                            (srx+8, sry+38), (rx+8, ry+24), (cx+4, cy+12), (lx-4, ly+16), (slx-10, sly+28)]
                det = soft_blob(det, cape_pts, spec["ramp"], blur_r=0.9, alpha=235)
                det = soft_stroke(det, [(slx-8, sly+26), (lx-2, ly+16), (cx+4, cy+12), (rx+8, ry+24), (srx+10, sry+30)], 2, SILVER_RAMP, alpha=220, blur_r=0.45)
                det = soft_paint_ellipse(det, cx+2, cy-12, 3.0, 3.0, SILVER_RAMP, alpha=245)
            elif style == "tailcoat":
                det = soft_stroke(det, [(rx+4, ry-12), (rx-2, ry+14), (rx-8, ry+46)], 5, [(30,22,16),(58,42,28),(88,66,44)], alpha=230, blur_r=0.6)
                for by in (ly+6, ly+18, ly+30, ly+42):
                    det = soft_paint_ellipse(det, rx-2, by, 2.3, 2.3, GOLD_RAMP, alpha=250)
                    det = soft_paint_ellipse(det, rx+7, by+1, 2.1, 2.1, GOLD_RAMP, alpha=245)
            elif style == "gala":
                det = soft_stroke(det, [(lx+2, ly-8), (lx-1, ly+20), (lx-4, ly+50)], 5, SATIN_DARK, alpha=235, blur_r=0.6)
                det = soft_stroke(det, [(rx+6, ry-14), (rx-2, ry+14), (rx-8, ry+48)], 6, SATIN_DARK, alpha=235, blur_r=0.6)
                det = soft_stroke(det, [(rx+10, ry-12), (rx+2, ry+14), (rx-4, ry+48)], 2, GOLD_RAMP, alpha=240, blur_r=0.4)
                det = soft_stroke(det, [(lx+5, ly-6), (lx+2, ly+20), (lx-1, ly+48)], 2, GOLD_RAMP, alpha=225, blur_r=0.4)
                det = soft_paint_ellipse(det, srx-4, sry+2, 9.5, 4.0, GOLD_RAMP, angle_deg=20, alpha=235)
                det = soft_paint_ellipse(det, slx, sly+1, 7.5, 3.5, GOLD_RAMP, angle_deg=-22, alpha=230)
                det = soft_paint_ellipse(det, rx+2, ry+4, 3.2, 3.2, GOLD_RAMP, alpha=250)
                for sx, sy in [(rx+14, ry+20), (rx+18, ry+34), (rx+8, ry+30), (lx-8, ly+26)]:
                    det = soft_paint_ellipse(det, sx, sy, 1.5, 1.5, GOLD_RAMP, alpha=235)

            if style in ("capelet", "moth", "pierrot"):
                im = alpha_blend_layer(im, det)
            else:
                clip_m = (np.array(im)[:,:,3] > 20)
                d_arr = np.array(det, dtype=np.float32)
                d_arr[:,:,3] = np.where(clip_m, d_arr[:,:,3], 0.0)
                im = alpha_blend_layer(im, Image.fromarray(np.clip(d_arr, 0, 255).astype(np.uint8), "RGBA"))
            im.save(PORT_DIR / f"{cid}_{g}.png")
    print("Generated 12 seamless coats x 2 genders + dye bases.")

# ---------------------------------------------------------------------------
# 2. HAIRS (10 styles x 8 colors x 2 genders)
# ---------------------------------------------------------------------------
HAIR_PALETTES = [
    [(12,10,24), (24,22,46), (42,40,74), (68,66,108), (104,104,146)],   # 0 Midnight
    [(24,14,34), (50,28,68), (84,48,108), (122,78,148), (164,124,186)], # 1 Bruise
    [(32,10,20), (68,20,38), (112,34,58), (156,58,82), (196,100,118)],  # 2 Burgundy
    [(52,36,18), (102,72,34), (156,116,56), (206,166,94), (240,212,148)],# 3 Antique
    [(58,56,74), (106,104,128), (156,154,178), (202,200,220), (236,236,246)],# 4 Mist
    [(40,16,12), (88,36,24), (140,62,38), (186,96,60), (224,142,102)],  # 5 Rust
    [(44,18,30), (94,42,64), (148,74,100), (196,118,140), (232,168,184)],# 6 Velvet Rose
    [(48,20,10), (108,46,20), (168,82,36), (216,128,62), (246,178,108)],# 7 Copper
]

def gen_hairs():
    for g in ("f", "m"):
        seg = SEG[g]
        lm = LM[g]
        hair_m = seg["hair"]
        luma = seg["luma"]
        hl = luma[hair_m]
        lo, hi = np.percentile(hl, 5), np.percentile(hl, 96)
        norm_h = np.clip((luma - lo) / max(hi - lo, 0.08), 0.0, 1.0)
        hair_alpha = np.where(hair_m, seg["a"], 0.0)
        crx, cry = lm["crown"]
        ex, ey = lm["ear"]
        px, py = lm["part"]

        for hc, ramp in enumerate(HAIR_PALETTES):
            base_h = np.zeros((H, W, 4), dtype=np.float32)
            base_h[:,:,:3] = sample_ramp(ramp, norm_h)
            base_h[:,:,3] = hair_alpha
            base_h_im = Image.fromarray(np.clip(base_h, 0, 255).astype(np.uint8), "RGBA")

            for hs in range(10):
                back = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                # Style 0 + Midnight on Female preserves her exact pristine iconic gothic ponytail untouched!
                if g == "f" and hs == 0 and hc == 0:
                    front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                    back.save(PORT_DIR / f"hair_back_{hs}_{hc}_{g}.png")
                    front.save(PORT_DIR / f"hair_front_{hs}_{hc}_{g}.png")
                    continue

                front = base_h_im.copy()
                if hs == 0:  # Gothic Ponytail (f) / Side Part (m)
                    if g == "m":
                        front = soft_stroke(front, [(px-8, py+7), (px-2, py-1), (crx+8, cry+4), (ex+2, ey-8)], 6, ramp, alpha=220, blur_r=0.8)
                elif hs == 1:  # Long waves
                    back = soft_stroke(back, [(ex+6, ey-10), (ex+16, ey+10), (ex+18, ey+34), (ex+12, ey+52)], 13, ramp, alpha=245, blur_r=1.0)
                    back = soft_stroke(back, [(px-14, py+12), (px-18, py+30), (px-16, py+50)], 8, ramp, alpha=235, blur_r=0.9)
                    front = soft_stroke(front, [(px-10, py+6), (px+2, py-2), (crx+12, cry+8), (ex+5, ey-2)], 6, ramp, alpha=230, blur_r=0.8)
                elif hs == 2:  # Low bun
                    back = soft_paint_ellipse(back, ex+11, ey-2, 11, 11, ramp, alpha=248)
                    back = soft_paint_ellipse(back, ex+13, ey-4, 7, 7, ramp[1:], alpha=200)
                elif hs == 3:  # Cropped
                    front = soft_paint_ellipse(front, crx+1, cry+5, 18, 8.5, ramp, angle_deg=-8, alpha=235)
                elif hs == 4:  # Jaw bob
                    back = soft_stroke(back, [(ex+6, ey-8), (ex+12, ey+6), (ex+6, ey+18)], 10, ramp, alpha=245, blur_r=0.9)
                    back = soft_stroke(back, [(px-13, py+10), (px-15, py+24), (px-10, py+36)], 7, ramp, alpha=235, blur_r=0.8)
                    front = soft_stroke(front, [(ex+3, ey+2), (ex+5, ey+12), (ex-2, ey+19)], 6, ramp, alpha=235, blur_r=0.8)
                elif hs == 5:  # Curtain hair
                    front = soft_stroke(front, [(px, py+2), (px-10, py+10), (px-13, py+24)], 5, ramp, alpha=235, blur_r=0.7)
                    front = soft_stroke(front, [(px+2, py+2), (px+14, py+10), (ex-3, ey+6)], 5, ramp, alpha=235, blur_r=0.7)
                elif hs == 6:  # Swept up
                    front = soft_paint_ellipse(front, crx+2, cry+1, 16, 9, ramp, angle_deg=-12, alpha=245)
                    front = soft_paint_ellipse(front, crx-1, cry-1, 10, 5.5, ramp[1:], angle_deg=-14, alpha=215)
                elif hs == 7:  # Low twists
                    back = soft_stroke(back, [(ex+6, ey-6), (ex+11, ey+14), (ex+7, ey+38)], 8, ramp, alpha=245, blur_r=0.8)
                    back = soft_stroke(back, [(px-12, py+12), (px-15, py+28), (px-12, py+46)], 7, ramp, alpha=235, blur_r=0.8)
                    for ty in range(0, 26, 7):
                        front = soft_paint_ellipse(front, ex+6, ey+8+ty, 3.4, 3.0, ramp, alpha=230)
                elif hs == 8:  # Curly bob
                    for qx, qy in [(ex+10, ey-8), (ex+13, ey+2), (ex+11, ey+12), (ex+5, ey+19), (px-14, py+14), (px-15, py+25)]:
                        back = soft_paint_ellipse(back, qx, qy, 6.4, 6.4, ramp, alpha=245)
                    for qx, qy in [(crx-9, cry+7), (crx, cry+4), (crx+10, cry+6), (ex+4, ey-4), (ex+3, ey+7)]:
                        front = soft_paint_ellipse(front, qx, qy, 5.8, 5.2, ramp, alpha=230)
                elif hs == 9:  # Troupe waves
                    back = soft_stroke(back, [(ex+7, ey-8), (ex+17, ey+8), (ex+13, ey+26), (ex+18, ey+46)], 12, ramp, alpha=248, blur_r=0.9)
                    front = soft_paint_ellipse(front, crx+2, cry+4, 17, 8, ramp, angle_deg=-10, alpha=240)

                back.save(PORT_DIR / f"hair_back_{hs}_{hc}_{g}.png")
                front.save(PORT_DIR / f"hair_front_{hs}_{hc}_{g}.png")
    print("Generated 10 hair styles x 8 colors x 2 genders.")

# ---------------------------------------------------------------------------
# 3. MAKEUPS (12 styles x 2 genders)
# ---------------------------------------------------------------------------
TEAR_RAMP = [(84,112,168), (134,168,218), (196,222,248), (242,248,255)]
GOTH_RAMP = [(24,14,34), (56,28,70), (96,52,114)]
CRIMSON_RAMP = [(78,16,30), (136,28,48), (188,54,74), (226,108,122)]
BLUSH_RAMP = [(156,64,78), (206,104,114), (236,154,158)]

def gen_makeups():
    for g in ("f", "m"):
        lm = LM[g]
        elx, ely = lm["eye_l"]; erx, ery = lm["eye_r"]
        clx, cly = lm["cheek_l"]; crx, cry = lm["cheek_r"]
        mx, my = lm["mouth"]; nx, ny = lm["nose"]
        for mk in range(12):
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if mk == 0:
                if g == "m":
                    im = soft_stroke(im, [(erx, ery+3.5), (erx+0.5, ery+8.0)], 2, TEAR_RAMP, alpha=220, blur_r=0.45)
                    im = soft_paint_ellipse(im, erx+0.5, ery+8.5, 1.6, 2.0, TEAR_RAMP, alpha=235)
                else:
                    # Female base already has signature crimson vertical tear + star nose! Add subtle pearlescent shimmer
                    im = soft_paint_ellipse(im, erx+0.5, ery+7.8, 1.3, 1.6, CRIMSON_RAMP[1:], alpha=160)
            elif mk == 1:
                im = soft_stroke(im, [(erx, ery+3.5), (erx+0.5, ery+8.0)], 2, TEAR_RAMP, alpha=220, blur_r=0.45)
                im = soft_paint_ellipse(im, erx+0.5, ery+8.5, 1.5, 1.9, TEAR_RAMP, alpha=235)
                im = soft_stroke(im, [(elx-0.5, ely+3.5), (elx-0.5, ely+7.5)], 2, TEAR_RAMP, alpha=210, blur_r=0.45)
                im = soft_paint_ellipse(im, elx-0.5, ely+8.0, 1.4, 1.8, TEAR_RAMP, alpha=225)
            elif mk == 2:
                im = draw_star(im, clx, cly+1, 3.0, GOLD_RAMP, alpha=235)
                im = draw_crescent(im, crx+2, cry+1, 2.8, SILVER_RAMP, alpha=230)
            elif mk == 3:
                im = soft_paint_ellipse(im, elx, ely, 4.5, 2.8, GOTH_RAMP, alpha=160)
                im = soft_paint_ellipse(im, erx, ery, 5.2, 3.0, GOTH_RAMP, alpha=160)
                im = soft_paint_ellipse(im, mx, my, 4.8, 1.8, [(54,14,28),(96,24,46),(132,38,62)], alpha=180)
            elif mk == 4:
                im = soft_stroke(im, [(erx, ery-4.0), (erx, ery-1.5)], 1, GOTH_RAMP, alpha=190, blur_r=0.3)
                im = soft_stroke(im, [(erx, ery+2.5), (erx, ery+6.2)], 1, GOTH_RAMP, alpha=195, blur_r=0.3)
                im = soft_stroke(im, [(elx, ely-3.8), (elx, ely-1.5)], 1, GOTH_RAMP, alpha=180, blur_r=0.3)
                im = soft_stroke(im, [(elx, ely+2.5), (elx, ely+5.8)], 1, GOTH_RAMP, alpha=185, blur_r=0.3)
            elif mk == 5:
                im = soft_paint_ellipse(im, mx, my, 5.0, 2.0, CRIMSON_RAMP, alpha=215)
                im = soft_paint_ellipse(im, crx+1, cry+1, 5.2, 3.6, BLUSH_RAMP, alpha=95)
                im = soft_paint_ellipse(im, clx, cly+1, 4.0, 3.0, BLUSH_RAMP, alpha=85)
            elif mk == 6:
                im = draw_crescent(im, crx+1, cry+1, 3.2, TEAR_RAMP, alpha=235)
                im = soft_paint_ellipse(im, erx+1, ery+5.5, 1.2, 1.4, TEAR_RAMP, alpha=210)
            elif mk == 7:
                im = draw_diamond(im, erx, ery-3.8, 2.2, 2.5, GOTH_RAMP, alpha=180)
                im = draw_diamond(im, erx, ery+4.5, 2.5, 2.9, GOTH_RAMP, alpha=185)
                im = draw_diamond(im, elx, ely-3.5, 1.9, 2.3, GOTH_RAMP, alpha=170)
                im = draw_diamond(im, elx, ely+4.2, 2.1, 2.7, GOTH_RAMP, alpha=175)
            elif mk == 8:
                im = soft_stroke(im, [(erx-4, ery-1.5), (erx+3, ery-2.0), (erx+6.5, ery-3.5)], 1, GOLD_RAMP, alpha=220, blur_r=0.35)
                im = soft_stroke(im, [(elx-4, ely-2.0), (elx+2, ely-1.5)], 1, GOLD_RAMP, alpha=210, blur_r=0.35)
                im = draw_star(im, erx+6.5, ery-1.5, 2.3, GOLD_RAMP, alpha=230)
            elif mk == 9:
                im = draw_diamond(im, erx, ery+4.5, 2.6, 3.2, CRIMSON_RAMP, alpha=195)
                im = draw_diamond(im, elx, ely+4.2, 2.2, 2.8, CRIMSON_RAMP, alpha=185)
                im = soft_paint_ellipse(im, nx, ny-0.5, 2.0, 1.6, CRIMSON_RAMP[1:], alpha=130)
            elif mk == 10:
                im = soft_paint_ellipse(im, erx, ery+6.2, 1.5, 2.2, TEAR_RAMP, alpha=235)
                im = soft_paint_ellipse(im, elx-0.5, ely+6.0, 1.3, 1.9, TEAR_RAMP, alpha=225)
                im = draw_crescent(im, crx+3, cry+2, 2.7, SILVER_RAMP, alpha=225)
            elif mk == 11:
                im = draw_diamond(im, erx, ery-3.8, 2.2, 2.5, GOLD_RAMP, alpha=205)
                im = draw_diamond(im, erx, ery+4.6, 2.6, 3.0, GOLD_RAMP, alpha=210)
                im = draw_diamond(im, elx, ely+4.2, 2.1, 2.7, GOLD_RAMP, alpha=195)
                im = soft_paint_ellipse(im, mx, my, 4.5, 1.6, GOLD_RAMP[1:], alpha=125)
            im.save(PORT_DIR / f"makeup_{mk}_{g}.png")
    print("Generated 12 makeups x 2 genders.")

# ---------------------------------------------------------------------------
# 4. HATS & CROWNS (12 hats x 2 genders)
# ---------------------------------------------------------------------------
def gen_hats():
    PLUM_RAMP = [(24,14,38), (52,32,78), (88,58,124), (132,96,168), (182,150,210)]
    DARK_FELT = [(14,10,24), (32,24,52), (56,44,84), (88,74,120), (128,114,158)]
    WARM_WOOL = [(44,24,20), (88,50,38), (138,84,60), (186,128,94), (224,178,142)]
    CRIM_RAMP = [(38,10,18), (84,22,36), (136,38,56), (182,68,84), (220,116,128)]
    TEAL_RAMP = [(16,24,42), (34,54,86), (62,92,134), (104,138,178), (160,192,222)]

    for g in ("f", "m"):
        lm = LM[g]
        cx, cy = lm["crown"]; tilt = lm["tilt_deg"]; ex, ey = lm["ear"]
        for hid in [
            "hat_nightcap", "hat_pin", "hat_ribbon", "hat_crescent",
            "hat_tophat", "hat_veil", "hat_hood", "hat_moth_fascinator",
            "hat_clockwork_top", "hat_bram_cap", "hat_pietro_beret", "hat_starlight_crown"
        ]:
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if hid == "hat_starlight_crown":
                im = soft_paint_ellipse(im, cx+1, cy+8, 17, 4.5, [(14,8,24),(26,16,40)], angle_deg=tilt, alpha=110)
                band_pts = [(cx-15, cy+9), (cx-7, cy+6), (cx+3, cy+5), (cx+13, cy+7), (cx+18, cy+11)]
                im = soft_stroke(im, band_pts, 4, GOLD_RAMP, alpha=248, blur_r=0.45)
                for p0, tip, p2 in [
                    ((cx-13, cy+8), (cx-15, cy+1), (cx-10, cy+6)),
                    ((cx-6, cy+6),  (cx-7, cy-3),  (cx-2, cy+5)),
                    ((cx+1, cy+5),  (cx+1, cy-5),  (cx+6, cy+5)),
                    ((cx+8, cy+6),  (cx+10, cy-2), (cx+13, cy+7)),
                    ((cx+14, cy+8), (cx+17, cy+2), (cx+17, cy+10)),
                ]:
                    im = soft_blob(im, [p0, tip, p2], GOLD_RAMP, blur_r=0.4, alpha=248)
                im = soft_paint_ellipse(im, cx+1, cy-4.5, 1.8, 1.8, SILVER_RAMP[2:], alpha=250)
                im = soft_paint_ellipse(im, cx-7, cy-2.2, 1.4, 1.4, SILVER_RAMP[2:], alpha=240)
                im = soft_paint_ellipse(im, cx+10, cy-1.5, 1.4, 1.4, SILVER_RAMP[2:], alpha=240)
                im = soft_paint_ellipse(im, cx+1, cy+5.5, 2.2, 2.2, [(96,128,196),(164,198,242),(234,244,255)], alpha=250)
            elif hid == "hat_crescent":
                im = soft_paint_ellipse(im, cx+1, cy+7, 17, 4.5, [(14,8,24),(26,16,40)], angle_deg=tilt, alpha=110)
                hat_pts = [(cx-14, cy+8), (cx-8, cy-2), (cx+4, cy-6), (cx+18, cy-3), (cx+26, cy+6), (cx+17, cy+4), (cx+13, cy+10)]
                im = soft_blob(im, hat_pts, TEAL_RAMP, blur_r=0.65, alpha=248)
                im = soft_stroke(im, [(cx-14, cy+8), (cx, cy+5), (cx+14, cy+9)], 4, GOLD_RAMP, alpha=240, blur_r=0.5)
                im = draw_crescent(im, cx+25, cy+7, 3.6, GOLD_RAMP, alpha=248)
                im = draw_star(im, cx+2, cy+1, 2.6, GOLD_RAMP, alpha=235)
            elif hid == "hat_tophat":
                im = soft_paint_ellipse(im, cx+1, cy+7, 19, 5, [(12,8,22),(24,16,38)], angle_deg=tilt, alpha=115)
                im = soft_paint_ellipse(im, cx+2, cy+6, 20, 5.2, DARK_FELT, angle_deg=tilt, alpha=248)
                im = soft_blob(im, [(cx-11, cy+6), (cx-13, cy-6), (cx+12, cy-7), (cx+14, cy+5)], DARK_FELT, blur_r=0.6, alpha=248)
                im = soft_stroke(im, [(cx-11, cy+4), (cx+1, cy+2), (cx+13, cy+4)], 3, CRIM_RAMP, alpha=245, blur_r=0.4)
                im = soft_blob(im, [(cx+5, cy+3), (cx+8, cy-3), (cx+12, cy-2), (cx+10, cy+3)], [(164,132,88),(224,196,144),(248,236,198)], blur_r=0.35, alpha=240)
            elif hid == "hat_clockwork_top":
                im = soft_paint_ellipse(im, cx+2, cy+6, 20, 5.2, DARK_FELT, angle_deg=tilt, alpha=248)
                im = soft_blob(im, [(cx-11, cy+6), (cx-13, cy-6), (cx+12, cy-7), (cx+14, cy+5)], [(24,16,18),(54,36,30),(92,62,48),(136,96,70)], blur_r=0.6, alpha=248)
                im = soft_stroke(im, [(cx-11, cy+4), (cx+1, cy+2), (cx+13, cy+4)], 3, GOLD_RAMP, alpha=245, blur_r=0.4)
                im = soft_paint_ellipse(im, cx-3, cy+1, 4.0, 3.6, GOLD_RAMP, alpha=245)
                im = soft_paint_ellipse(im, cx-3, cy+1, 2.2, 2.0, TEAL_RAMP[1:], alpha=235)
                im = soft_paint_ellipse(im, cx+6, cy+1, 4.0, 3.6, GOLD_RAMP, alpha=245)
                im = soft_paint_ellipse(im, cx+6, cy+1, 2.2, 2.0, TEAL_RAMP[1:], alpha=235)
            elif hid == "hat_nightcap":
                cap_pts = [(cx-16, cy+10), (cx-10, cy-1), (cx+6, cy-4), (cx+22, cy+4), (cx+26, cy+16), (cx+16, cy+14), (cx+14, cy+10)]
                im = soft_blob(im, cap_pts, PLUM_RAMP, blur_r=0.8, alpha=248)
                im = soft_stroke(im, [(cx-16, cy+10), (cx-2, cy+6), (cx+14, cy+10)], 5, SILVER_RAMP, alpha=240, blur_r=0.6)
                im = soft_paint_ellipse(im, cx+26, cy+17, 3.8, 3.8, SILVER_RAMP, alpha=248)
            elif hid == "hat_pin":
                im = draw_crescent(im, ex-2, ey-12, 5.2, GOLD_RAMP, alpha=248)
                im = soft_paint_ellipse(im, ex-4, ey-9, 1.8, 1.8, SILVER_RAMP[2:], alpha=245)
            elif hid == "hat_ribbon":
                im = soft_paint_ellipse(im, ex-4, ey-15, 6.5, 4.2, CRIM_RAMP, angle_deg=-25, alpha=245)
                im = soft_paint_ellipse(im, ex+6, ey-13, 6.5, 4.2, CRIM_RAMP, angle_deg=20, alpha=245)
                im = soft_paint_ellipse(im, ex+1, ey-14, 3.0, 3.0, CRIM_RAMP[1:], alpha=250)
                im = soft_stroke(im, [(ex+1, ey-12), (ex+5, ey-2), (ex+3, ey+8)], 3, CRIM_RAMP, alpha=235, blur_r=0.5)
                im = soft_stroke(im, [(ex+2, ey-12), (ex+9, ey-3), (ex+11, ey+6)], 3, CRIM_RAMP, alpha=230, blur_r=0.5)
            elif hid == "hat_veil":
                im = soft_paint_ellipse(im, cx+2, cy+4, 13, 5.5, DARK_FELT, angle_deg=tilt, alpha=245)
                im = soft_paint_ellipse(im, cx+8, cy+4, 3.5, 3.5, CRIM_RAMP, alpha=235)
                im = soft_blob(im, [(cx-15, cy+7), (cx+16, cy+8), (cx+12, cy+26), (cx-18, cy+25)], [(24,18,40),(46,36,72),(78,66,112)], blur_r=1.2, alpha=105)
            elif hid == "hat_hood":
                hood_pts = [(cx-21, cy+24), (cx-18, cy+4), (cx-4, cy-4), (cx+14, cy-2), (cx+24, cy+10), (cx+22, cy+28),
                            (cx+16, cy+26), (cx+14, cy+8), (cx+2, cy+4), (cx-12, cy+9), (cx-15, cy+24)]
                im = soft_blob(im, hood_pts, PLUM_RAMP, blur_r=0.9, alpha=242)
                im = soft_stroke(im, [(cx-15, cy+24), (cx-13, cy+8), (cx+2, cy+3), (cx+15, cy+9), (cx+17, cy+26)], 2, GOLD_RAMP, alpha=215, blur_r=0.45)
            elif hid == "hat_moth_fascinator":
                im = soft_paint_ellipse(im, cx+7, cy+6, 9, 4.5, DARK_FELT, angle_deg=15, alpha=245)
                im = soft_paint_ellipse(im, cx+12, cy+1, 8, 5, PLUM_RAMP[1:], angle_deg=-30, alpha=240)
                im = soft_paint_ellipse(im, cx+2, cy+1, 7, 4.5, PLUM_RAMP[1:], angle_deg=25, alpha=235)
                im = soft_paint_ellipse(im, cx+12, cy+1, 2.5, 2.0, GOLD_RAMP, alpha=235)
                im = soft_paint_ellipse(im, cx+7, cy+4, 2.2, 3.2, GOLD_RAMP, alpha=245)
            elif hid == "hat_bram_cap":
                im = soft_paint_ellipse(im, cx+2, cy+6, 18, 8.5, WARM_WOOL, angle_deg=tilt, alpha=248)
                im = soft_paint_ellipse(im, cx-6, cy+11, 14, 3.8, WARM_WOOL[:3], angle_deg=tilt-4, alpha=245)
                im = soft_paint_ellipse(im, cx+2, cy+2, 2.0, 1.5, GOLD_RAMP, alpha=220)
            elif hid == "hat_pietro_beret":
                im = soft_paint_ellipse(im, cx+4, cy+5, 19, 8.0, CRIM_RAMP, angle_deg=tilt+6, alpha=248)
                im = soft_stroke(im, [(cx-13, cy+10), (cx, cy+7), (cx+16, cy+10)], 3, DARK_FELT, alpha=235, blur_r=0.45)
                im = soft_stroke(im, [(cx+4, cy-2), (cx+6, cy-5)], 2, CRIM_RAMP[:3], alpha=240, blur_r=0.35)
            im.save(PORT_DIR / f"{hid}_{g}.png")
    print("Generated 12 painterly hats x 2 genders.")

# ---------------------------------------------------------------------------
# 5. ACCESSORIES (21 accessories x 2 genders)
# ---------------------------------------------------------------------------
def gen_accessories():
    DUSK_SCARF = [(24,18,44), (52,40,86), (86,70,132), (128,112,176), (176,164,214)]
    TEAR_SCARF = [(22,34,62), (48,74,118), (86,122,172), (136,172,216), (196,220,246)]
    BOA_RAMP   = [(56,22,42), (108,46,78), (158,78,114), (204,126,158), (236,180,202)]
    LACE_RAMP  = [(48,14,24), (96,28,44), (146,48,66), (192,86,102), (228,142,154)]
    CAPE_RAMP  = [(22,14,38), (48,30,78), (82,54,124), (124,90,168), (174,144,210)]
    RUFF_RAMP  = [(68,48,40), (124,94,74), (182,148,118), (226,198,166), (248,232,208)]

    for g in ("f", "m"):
        lm = LM[g]
        seg = SEG[g]
        rcx, rcy = lm["ruff_c"]
        lx, ly = lm["lapel_l"]; rx, ry = lm["lapel_r"]
        cx, cy = lm["chest_c"]; ccx, ccy = lm["collar_c"]
        erx, ery = lm["eye_r"]; mpx, mpy = lm["moth_pin"]
        slx, sly = lm["sh_l"]; srx, sry = lm["sh_r"]

        for aid in [
            "acc_ruff", "acc_scarf", "acc_brooch", "acc_tears", "acc_choker",
            "acc_gloves", "acc_boa", "acc_tear_pendant", "acc_pocket_watch",
            "acc_lace_shawl", "acc_moon_ribbon", "acc_vesper_ribbon",
            "acc_marlowe_wick", "acc_nell_thimble", "acc_sable_tarot",
            "acc_monocle", "acc_lantern_brooch", "acc_capelet",
            "acc_star_pins", "acc_chain", "acc_moth_pin"
        ]:
            im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            if aid == "acc_ruff":
                if g == "m":
                    rarr = np.where(seg["ruff"][..., None], seg["arr"], 0.0)
                    im = Image.fromarray(np.clip(rarr, 0, 255).astype(np.uint8), "RGBA")
                else:
                    # Sculpted gothic pleated cream-and-gold clown ruff wrapping cleanly around female choker/neck!
                    for k in range(13):
                        ang = math.radians(15 + k * 12.5)
                        px = rcx + math.cos(ang) * 23.0
                        py = (rcy + 1) + math.sin(ang) * 11.5
                        im = soft_paint_ellipse(im, px, py, 6.2, 5.2, RUFF_RAMP, angle_deg=math.degrees(ang), alpha=242)
                    # Subtle gold lace edge & shadow under chin
                    im = soft_stroke(im, [(rcx-24, rcy+3), (rcx-8, rcy+13), (rcx+10, rcy+10), (rcx+24, rcy-2)], 2, GOLD_RAMP, alpha=190, blur_r=0.45)
            elif aid == "acc_scarf":
                im = soft_paint_ellipse(im, rcx-2, rcy+3, 28, 12, DUSK_SCARF, angle_deg=lm["ruff_ang"], alpha=248)
                im = soft_stroke(im, [(rcx-22, rcy+7), (rcx-4, rcy+14), (rcx+18, rcy+3)], 6, DUSK_SCARF[1:], alpha=230, blur_r=0.9)
                im = soft_blob(im, [(ccx-2, ccy-2), (ccx+11, ccy-4), (ccx+8, ccy+34), (ccx-6, ccy+32)], DUSK_SCARF, blur_r=0.7, alpha=245)
                im = soft_stroke(im, [(ccx-5, ccy+28), (ccx+7, ccy+30)], 2, GOLD_RAMP, alpha=210, blur_r=0.4)
            elif aid == "acc_tears":
                im = soft_paint_ellipse(im, rcx-2, rcy+3, 28, 12, TEAR_SCARF, angle_deg=lm["ruff_ang"], alpha=248)
                im = soft_blob(im, [(ccx-10, ccy-2), (ccx+2, ccy), (ccx-2, ccy+34), (ccx-14, ccy+32)], TEAR_SCARF, blur_r=0.7, alpha=245)
                for ty in (ccy+6, ccy+15, ccy+24):
                    im = soft_paint_ellipse(im, ccx-6, ty, 1.5, 2.2, SILVER_RAMP[1:], alpha=235)
            elif aid == "acc_boa":
                pts = [(slx-4, sly+10), (rcx-22, rcy+6), (rcx-8, rcy+14), (rcx+12, rcy+8), (rcx+24, rcy-4), (srx-2, sry+12)]
                for i in range(len(pts)-1):
                    x0, y0 = pts[i]; x1, y1 = pts[i+1]
                    for t in np.linspace(0, 1, 5):
                        im = soft_paint_ellipse(im, x0+(x1-x0)*t, y0+(y1-y0)*t, 7.8, 6.5, BOA_RAMP, alpha=220)
            elif aid == "acc_lace_shawl":
                shawl_pts = [(slx-8, sly+22), (slx, sly), (rcx-18, rcy-2), (rcx+22, rcy-8), (srx+8, sry+16),
                             (srx+2, sry+28), (rx+4, ry+12), (ccx, ccy+16), (lx-2, ly+10)]
                im = soft_blob(im, shawl_pts, LACE_RAMP, blur_r=0.9, alpha=235)
                im = soft_stroke(im, [(slx-6, sly+20), (lx, ly+10), (ccx, ccy+16), (rx+4, ry+12), (srx+4, sry+24)], 2, GOLD_RAMP, alpha=205, blur_r=0.5)
            elif aid == "acc_capelet":
                cape_pts = [(slx-8, sly+20), (slx-1, sly-2), (rcx, rcy-4), (srx+2, sry-2), (srx+10, sry+24),
                            (srx+2, sry+32), (rx+6, ry+18), (ccx, ccy+14), (lx-4, ly+14)]
                im = soft_blob(im, cape_pts, CAPE_RAMP, blur_r=0.9, alpha=240)
                im = soft_paint_ellipse(im, ccx, ccy-2, 3.2, 3.2, GOLD_RAMP, alpha=248)
            elif aid == "acc_choker":
                im = soft_stroke(im, [(rcx-12, rcy+1), (ccx, ccy-8), (rcx+14, rcy-6)], 4, [(28,14,34),(58,28,68),(88,48,104)], alpha=242, blur_r=0.5)
                im = soft_paint_ellipse(im, ccx, ccy-4, 3.4, 3.4, GOLD_RAMP, alpha=250)
            elif aid == "acc_moon_ribbon":
                im = soft_paint_ellipse(im, ccx-6, ccy-4, 5.5, 3.2, CAPE_RAMP[1:], angle_deg=18, alpha=242)
                im = soft_paint_ellipse(im, ccx+6, ccy-5, 5.5, 3.2, CAPE_RAMP[1:], angle_deg=-18, alpha=242)
                im = draw_crescent(im, ccx, ccy-2, 3.2, SILVER_RAMP, alpha=248)
            elif aid == "acc_vesper_ribbon":
                im = soft_stroke(im, [(ccx-2, ccy-3), (ccx-8, ccy+20)], 3, DUSK_SCARF[1:], alpha=235, blur_r=0.5)
                im = soft_stroke(im, [(ccx+2, ccy-3), (ccx+6, ccy+22)], 3, DUSK_SCARF[1:], alpha=235, blur_r=0.5)
                im = soft_paint_ellipse(im, ccx-6, ccy-4, 6.0, 3.5, DUSK_SCARF[1:], angle_deg=16, alpha=245)
                im = soft_paint_ellipse(im, ccx+6, ccy-5, 6.0, 3.5, DUSK_SCARF[1:], angle_deg=-16, alpha=245)
                im = soft_paint_ellipse(im, ccx, ccy-4, 2.6, 2.6, SILVER_RAMP, alpha=248)
            elif aid == "acc_brooch":
                im = soft_paint_ellipse(im, rx-1, ry+2, 4.2, 4.2, GOLD_RAMP, alpha=248)
                im = draw_crescent(im, rx-1, ry+2, 2.6, SILVER_RAMP[1:], alpha=248)
            elif aid == "acc_lantern_brooch":
                im = soft_paint_ellipse(im, rx-1, ry+3, 4.2, 5.0, GOLD_RAMP, alpha=248)
                im = soft_paint_ellipse(im, rx-1, ry+3, 2.4, 3.0, [(216,138,54),(248,204,114),(255,244,202)], alpha=248)
            elif aid == "acc_tear_pendant":
                im = soft_stroke(im, [(ccx-10, ccy-8), (ccx, ccy+8), (ccx+12, ccy-10)], 1, SILVER_RAMP, alpha=220, blur_r=0.35)
                im = soft_paint_ellipse(im, ccx, ccy+10, 3.0, 4.2, TEAR_RAMP, alpha=248)
            elif aid == "acc_pocket_watch":
                im = soft_stroke(im, [(cx+12, cy+14), (cx+22, cy+24), (cx+32, cy+16)], 2, GOLD_RAMP, alpha=235, blur_r=0.4)
                im = soft_paint_ellipse(im, cx+22, cy+27, 4.6, 4.6, GOLD_RAMP, alpha=250)
                im = soft_paint_ellipse(im, cx+22, cy+27, 3.0, 3.0, SILVER_RAMP[2:], alpha=240)
            elif aid == "acc_chain":
                im = soft_stroke(im, [(cx+4, cy+10), (cx+16, cy+22), (cx+30, cy+14)], 2, GOLD_RAMP, alpha=240, blur_r=0.4)
                im = soft_stroke(im, [(cx+6, cy+14), (cx+18, cy+28), (cx+32, cy+20)], 1, GOLD_RAMP, alpha=220, blur_r=0.35)
            elif aid == "acc_star_pins":
                im = draw_star(im, lx+2, ly+4, 3.6, GOLD_RAMP, alpha=248)
                im = draw_star(im, rx+2, ry+2, 3.8, GOLD_RAMP, alpha=248)
                im = soft_stroke(im, [(lx+4, ly+5), (ccx, ccy+10), (rx, ry+3)], 1, GOLD_RAMP, alpha=215, blur_r=0.35)
            elif aid == "acc_marlowe_wick":
                im = soft_paint_ellipse(im, rx-1, ry+4, 3.8, 4.8, GOLD_RAMP, alpha=248)
                im = soft_paint_ellipse(im, rx-1, ry+3, 2.0, 2.8, [(224,126,48),(252,196,94),(255,240,188)], alpha=248)
            elif aid == "acc_nell_thimble":
                im = soft_paint_ellipse(im, rx, ry+4, 3.5, 4.2, GOLD_RAMP, alpha=248)
                im = soft_stroke(im, [(rx+1, ry+1), (rx+8, ry-4)], 1, [(172,56,82),(226,112,134)], alpha=230, blur_r=0.35)
            elif aid == "acc_sable_tarot":
                im = soft_stroke(im, [(ccx-10, ccy-8), (ccx, ccy+9), (ccx+12, ccy-10)], 1, GOLD_RAMP, alpha=225, blur_r=0.35)
                im = soft_blob(im, [(ccx-3.5, ccy+6), (ccx+3.5, ccy+6), (ccx+3.5, ccy+16), (ccx-3.5, ccy+16)], [(32,20,62),(66,44,116),(112,84,168)], blur_r=0.35, alpha=248)
                im = draw_crescent(im, ccx, ccy+11, 2.2, GOLD_RAMP, alpha=248)
            elif aid == "acc_gloves":
                im = soft_paint_ellipse(im, lx-4, ly+40, 3.0, 3.0, SILVER_RAMP, alpha=230)
                im = soft_paint_ellipse(im, rx-4, ry+38, 3.0, 3.0, SILVER_RAMP, alpha=230)
            elif aid == "acc_monocle":
                ys, xs = np.mgrid[0:H, 0:W]
                d = np.sqrt((xs - erx)**2 + (ys - ery)**2)
                ring = np.exp(-((d - 5.2) / 0.95)**2)
                lens = np.clip((4.7 - d) / 0.8, 0.0, 1.0)
                arr = np.zeros((H, W, 4), dtype=np.float32)
                refl = np.exp(-((xs - erx + ys - ery + 2.5) / 1.8)**2) * lens
                arr[:,:,0] = 175 + refl * 75; arr[:,:,1] = 205 + refl * 48; arr[:,:,2] = 238 + refl * 17
                arr[:,:,3] = lens * 48 + refl * 85
                for c, val in enumerate([224, 182, 92]):
                    arr[:,:,c] = np.where(ring > 0.15, val, arr[:,:,c])
                arr[:,:,3] = np.maximum(arr[:,:,3], ring * 245)
                im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")
                im = soft_stroke(im, [(erx+5.2, ery+1), (erx+9.5, ery+14), (erx+11, ery+28), (erx+8, ery+38)], 1, GOLD_RAMP, alpha=215, blur_r=0.35)
            elif aid == "acc_moth_pin":
                im = soft_paint_ellipse(im, mpx-4, mpy-1, 4.8, 3.2, CAPE_RAMP[1:], angle_deg=-25, alpha=245)
                im = soft_paint_ellipse(im, mpx+4, mpy+1, 4.8, 3.2, CAPE_RAMP[1:], angle_deg=25, alpha=245)
                im = soft_paint_ellipse(im, mpx-3, mpy+3, 3.2, 2.2, CAPE_RAMP[1:], angle_deg=20, alpha=235)
                im = soft_paint_ellipse(im, mpx+3, mpy+4, 3.2, 2.2, CAPE_RAMP[1:], angle_deg=-20, alpha=235)
                im = soft_paint_ellipse(im, mpx, mpy+1, 1.4, 3.2, GOLD_RAMP, alpha=250)
                im = soft_paint_ellipse(im, mpx-4, mpy-1, 1.3, 1.3, GOLD_RAMP[2:], alpha=245)
                im = soft_paint_ellipse(im, mpx+4, mpy+1, 1.3, 1.3, GOLD_RAMP[2:], alpha=245)
            im.save(PORT_DIR / f"{aid}_{g}.png")
    print("Generated 21 painterly accessories x 2 genders.")

# ---------------------------------------------------------------------------
# 6. STAT-DRIVEN FACIAL EXPRESSIONS (4 demeanors x 2 genders x 3 skin tones)
# ---------------------------------------------------------------------------
def gen_expressions():
    for g in ("f", "m"):
        lm = LM[g]
        blx, bly = lm["brow_l"]; brx, bry = lm["brow_r"]
        elx, ely = lm["eye_l"]; erx, ery = lm["eye_r"]
        clx, cly = lm["cheek_l"]; crx, cry = lm["cheek_r"]
        mx, my = lm["mouth"]
        src_dir = ORIG_F_DIR if g == "f" else ORIG_M_DIR

        for t in (0, 1, 2):
            base = Image.open(src_dir / f"base_{g}_t{t}.png").convert("RGBA")
            barr = np.array(base, dtype=np.float32)

            forehead_col = sample_patch_color(barr, brx, bry - 3, 2)
            skin_ramp = [tuple(max(0,int(c*0.88)) for c in forehead_col), forehead_col, tuple(min(255,int(c*1.06)) for c in forehead_col)]
            mouth_skin = sample_patch_color(barr, mx + 6, my + 1, 2)
            mouth_skin_r = [tuple(max(0,int(c*0.88)) for c in mouth_skin), mouth_skin, tuple(min(255,int(c*1.05)) for c in mouth_skin)]
            brow_dark = sample_patch_color(barr, brx, bry, 1)
            brow_ramp = [tuple(max(0,int(c*0.65)) for c in brow_dark), brow_dark, tuple(min(255,int(c*1.2)) for c in brow_dark)]
            lip_col = sample_patch_color(barr, mx, my, 1)
            lip_ramp = [tuple(max(0,int(c*0.65)) for c in lip_col), lip_col, tuple(min(255,int(c*1.25)) for c in lip_col)]

            for dem in ("wistful", "cozy", "dreamy", "bold"):
                im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
                if dem == "wistful":
                    im = soft_paint_ellipse(im, erx-1, ery+2.8, 2.0, 0.9, TEAR_RAMP[1:], alpha=150, feather=0.4)
                    im = soft_paint_ellipse(im, elx, ely+2.6, 1.5, 0.8, TEAR_RAMP[1:], alpha=135, feather=0.4)
                    im = soft_paint_ellipse(im, erx-1.2, ery-0.5, 0.9, 0.9, [(220,235,255),(255,255,255)], alpha=210)
                elif dem == "cozy":
                    im = soft_paint_ellipse(im, brx, bry, 5.5, 2.2, skin_ramp, alpha=200, feather=0.55)
                    im = soft_paint_ellipse(im, blx, bly, 3.8, 2.0, skin_ramp, alpha=190, feather=0.55)
                    im = soft_stroke(im, [(brx-4.5, bry-0.4), (brx, bry-1.9), (brx+5.0, bry-0.2)], 2, brow_ramp, alpha=220, blur_r=0.45)
                    im = soft_stroke(im, [(blx-3.0, bly-0.2), (blx, bly-1.5), (blx+2.8, bly-0.4)], 2, brow_ramp, alpha=210, blur_r=0.45)
                    im = soft_paint_ellipse(im, erx-1.2, ery-0.8, 1.1, 1.0, [(255,244,216),(255,255,245)], alpha=235)
                    im = soft_paint_ellipse(im, elx-0.6, ely-0.8, 0.9, 0.9, [(255,244,216),(255,255,245)], alpha=225)
                    im = soft_paint_ellipse(im, crx+1, cry+1, 5.8, 3.8, [(216,118,96),(244,166,132)], alpha=100, feather=0.6)
                    im = soft_paint_ellipse(im, clx, cly+1, 4.2, 3.2, [(216,118,96),(244,166,132)], alpha=88, feather=0.6)
                    im = soft_paint_ellipse(im, mx, my+0.4, 5.8, 2.6, mouth_skin_r, alpha=210, feather=0.5)
                    im = soft_stroke(im, [(mx-4.5, my-0.5), (mx, my+1.3), (mx+4.8, my-0.9)], 2, lip_ramp, alpha=230, blur_r=0.4)
                elif dem == "dreamy":
                    im = soft_paint_ellipse(im, brx, bry, 5.5, 2.2, skin_ramp, alpha=195, feather=0.55)
                    im = soft_paint_ellipse(im, blx, bly, 3.8, 2.0, skin_ramp, alpha=185, feather=0.55)
                    im = soft_stroke(im, [(brx-4.5, bry-0.7), (brx+0.5, bry-1.3), (brx+5.0, bry-0.4)], 2, brow_ramp, alpha=210, blur_r=0.45)
                    im = soft_stroke(im, [(blx-2.8, bly-0.4), (blx, bly-1.0), (blx+2.8, bly-0.6)], 2, brow_ramp, alpha=200, blur_r=0.45)
                    im = soft_paint_ellipse(im, erx, ery-1.6, 4.2, 1.5, skin_ramp[:2], alpha=185, feather=0.5)
                    im = soft_paint_ellipse(im, elx, ely-1.5, 3.0, 1.3, skin_ramp[:2], alpha=175, feather=0.5)
                    im = soft_stroke(im, [(erx-4.0, ery-0.5), (erx, ery-1.0), (erx+4.0, ery-0.4)], 1, brow_ramp[:2], alpha=210, blur_r=0.35)
                    im = soft_paint_ellipse(im, erx-0.5, ery+0.3, 1.0, 0.9, [(188,214,255),(242,248,255)], alpha=230)
                    im = soft_paint_ellipse(im, mx, my+0.3, 5.5, 2.4, mouth_skin_r, alpha=195, feather=0.5)
                    im = soft_stroke(im, [(mx-4.0, my+0.1), (mx, my+0.5), (mx+4.5, my-0.5)], 2, lip_ramp, alpha=215, blur_r=0.4)
                elif dem == "bold":
                    im = soft_paint_ellipse(im, brx, bry, 5.8, 2.4, skin_ramp, alpha=205, feather=0.55)
                    im = soft_paint_ellipse(im, blx, bly, 3.8, 2.2, skin_ramp, alpha=195, feather=0.55)
                    im = soft_stroke(im, [(brx-4.8, bry+0.2), (brx+1.0, bry-2.4), (brx+5.4, bry-1.2)], 2, brow_ramp, alpha=230, blur_r=0.4)
                    im = soft_stroke(im, [(blx-2.8, bly-0.5), (blx, bly-1.1), (blx+2.8, bly+0.1)], 2, brow_ramp, alpha=220, blur_r=0.4)
                    im = soft_paint_ellipse(im, erx-1.2, ery-0.9, 1.2, 1.0, [(255,248,220),(255,255,255)], alpha=245)
                    im = soft_paint_ellipse(im, elx-0.6, ely-0.9, 1.0, 0.9, [(255,248,220),(255,255,255)], alpha=235)
                    im = soft_paint_ellipse(im, mx, my+0.4, 5.8, 2.6, mouth_skin_r, alpha=215, feather=0.5)
                    im = soft_stroke(im, [(mx-4.2, my+0.3), (mx+0.5, my+0.7), (mx+5.2, my-1.5)], 2, lip_ramp, alpha=235, blur_r=0.4)
                im.save(PORT_DIR / f"expr_{dem}_{g}_t{t}.png")
    print("Generated 4 stat-driven expressions x 2 genders x 3 tones.")

# ---------------------------------------------------------------------------
# 7. COMPOSITE VERIFICATION GRID
# ---------------------------------------------------------------------------
def build_verify_grid():
    combos = [
        ("Base Star Bodysuit", "wistful", 0, 0, 0,  "",                    "",                 "",            ""),
        ("Wistful + Gala",     "wistful", 0, 0, 0,  "coat_starlight_gala", "acc_ruff",         "",            "hat_starlight_crown"),
        ("Cozy + Bolero",      "cozy",    1, 7, 5,  "coat_bolero",         "acc_scarf",        "",            "hat_pietro_beret"),
        ("Dreamy + Silk",      "dreamy",  5, 4, 2,  "coat_silk",           "acc_moon_ribbon",  "acc_monocle", "hat_crescent"),
        ("Bold + Ringmaster",  "bold",    6, 0, 11, "coat_ringmaster",     "acc_chain",        "",            "hat_clockwork_top"),
        ("Cozy + Capelet",     "cozy",    8, 6, 8,  "coat_capelet",        "acc_lace_shawl",   "acc_moth_pin","hat_ribbon"),
        ("Dreamy + Moth",      "dreamy",  9, 1, 10, "coat_moth",           "acc_sable_tarot",  "",            "hat_moth_fascinator"),
        ("Bold + Harlequin",   "bold",    4, 3, 9,  "coat_harlequin",      "acc_boa",          "",            "hat_tophat"),
    ]
    cols = len(combos)
    scale = 2
    cw, ch = W * scale, H * scale
    pad_x, pad_y, label_h = 10, 10, 26
    gw = cols * cw + (cols + 1) * pad_x
    gh = 2 * (ch + label_h) + 3 * pad_y + 24
    grid = Image.new("RGBA", (gw, gh), (14, 10, 26, 255))
    draw = ImageDraw.Draw(grid)
    draw.text((pad_x, 6), "SAD CLOWN v0.7b GOTH-CIRCUS PORTRAIT GRID — TOP: FEMALE (base_f)  |  BOTTOM: MALE (base_m)", fill=(238, 210, 130, 255))

    for row_i, g in enumerate(("f", "m")):
        for col_i, (lbl, dem, hs, hc, mk, coat, acc_b, acc_h, hat) in enumerate(combos):
            comp = Image.new("RGBA", (W, H), (22, 16, 38, 255))
            layers = [
                f"hair_back_{hs}_{hc}_{g}.png",
                f"base_f_{dem}_t0.png" if g == "f" else "base_m_t0.png",
                "" if g == "f" else f"expr_{dem}_m_t0.png",
                f"{coat}_{g}.png" if coat else "",
                f"{acc_b}_{g}.png" if acc_b else "",
                f"makeup_{mk}_{g}.png",
                f"hair_front_{hs}_{hc}_{g}.png",
                f"{acc_h}_{g}.png" if acc_h else "",
                f"{hat}_{g}.png" if hat else "",
            ]
            for fn in layers:
                if fn and (PORT_DIR / fn).exists():
                    comp.alpha_composite(Image.open(PORT_DIR / fn).convert("RGBA"))
            big = comp.resize((cw, ch), Image.NEAREST)
            x = pad_x + col_i * (cw + pad_x)
            y = 26 + pad_y + row_i * (ch + label_h + pad_y)
            grid.paste(big, (x, y))
            draw.rectangle([x-1, y-1, x+cw, y+ch], outline=(180, 142, 72, 200), width=1)
            draw.text((x + 4, y + ch + 4), f"{g.upper()}: {lbl}", fill=(232, 224, 240, 255))

    out_path = SHOT_DIR / "v07b-verify-grid.png"
    grid.save(out_path)
    print(f"Saved verification grid to {out_path}")

if __name__ == "__main__":
    gen_bases()
    gen_coats()
    gen_hairs()
    gen_makeups()
    gen_hats()
    gen_accessories()
    gen_expressions()
    build_verify_grid()
