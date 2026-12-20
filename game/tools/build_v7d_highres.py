#!/usr/bin/env python3
"""
Sad Clown v0.7d — High-Resolution (480x640) Unified 3/4 Character View Builder
- Clean chroma-key + despill of all 5 unified high-res builds (zero green halo)
- High-res bust/cleavage overlays (Subtle, Natural, Full, Dramatic)
- High-res expression patches (wistful, cozy, dreamy, bold)
- High-res hair-strand recoloring across all 8 colors
- High-res velvet circus coat extracted from v7d_coat_velvet.jpg (12 colorways + dyeable base)
- High-res antique-gold ruby Starlight Crown extracted from v7d_hat_crown.jpg
"""
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

SRC = Path("/workspace/projects/sad-clown/source_sheets")
OUT = Path("/workspace/projects/sad-clown/game/assets/portrait_hr")
OUT.mkdir(parents=True, exist_ok=True)
SHOT = Path("/workspace/projects/sad-clown/screenshots")
SHOT.mkdir(parents=True, exist_ok=True)

W, H = 480, 640

def chroma_key_despill(im):
    """Remove #00FF00 green screen cleanly with soft anti-aliased edges and 100% green despill."""
    im = im.convert("RGBA").resize((W, H), Image.Resampling.LANCZOS)
    arr = np.array(im, dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    max_rb = np.maximum(r, b)
    g_ex = g - max_rb

    # Flood-fill exterior pure/strong green so interior pixels are protected
    strong_g = (g_ex > 22.0) & (g > 85.0)
    vis = np.zeros((H, W), dtype=bool)
    q = deque()
    for x in range(W):
        if strong_g[0, x]: vis[0, x] = True; q.append((0, x))
        if strong_g[H-1, x]: vis[H-1, x] = True; q.append((H-1, x))
    for y in range(H):
        if strong_g[y, 0]: vis[y, 0] = True; q.append((y, 0))
        if strong_g[y, W-1]: vis[y, W-1] = True; q.append((y, W-1))
    while q:
        y, x = q.popleft()
        for dy, dx in ((-1,0),(1,0),(0,-1),(0,1)):
            ny, nx = y+dy, x+dx
            if 0 <= ny < H and 0 <= nx < W and not vis[ny, nx] and strong_g[ny, nx]:
                vis[ny, nx] = True
                q.append((ny, nx))

    # Also catch any enclosed bright green gaps between hair/arm/body
    enclosed_g = (g_ex > 55.0) & (g > 130.0) & (max_rb < 110.0)
    bg = vis | enclosed_g

    # Soft edge alpha around bg boundary
    bg_img = Image.fromarray((bg.astype(np.uint8) * 255), "L")
    bg_blur = np.array(bg_img.filter(ImageFilter.GaussianBlur(0.8)), dtype=np.float32) / 255.0
    alpha = np.where(bg, 0.0, np.clip(1.0 - np.maximum(0.0, (g_ex - 10.0) / 38.0) * (bg_blur > 0.05), 0.0, 1.0))

    # 100% despill: clamp G <= max(R, B) on all edge/spill pixels (character has zero neon green!)
    spill = g > max_rb
    arr[..., 1] = np.where(spill, max_rb * 0.96 + g * 0.04, g)
    # Darken slightly on semi-transparent fringe pixels so no pale green rim remains
    fringe = (alpha > 0.01) & (alpha < 0.85) & (g_ex > 8.0)
    for c in range(3):
        arr[..., c] = np.where(fringe, arr[..., c] * 0.82, arr[..., c])
    arr[..., 3] = alpha * 255.0
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")

def find_face_center(im):
    """Find the exact black clown nose center inside the white face paint for sub-pixel alignment."""
    arr = np.array(im, dtype=np.float32)
    a = arr[..., 3] > 128
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    luma = (r + g + b) / 3.0
    chroma = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
    wf = a & (luma > 135) & (chroma < 32)
    wf[:55, :] = False; wf[245:, :] = False
    ys, xs = np.where(wf)
    if len(xs) == 0:
        return (210.0, 145.0)
    cx, cy = float(np.median(xs)), float(np.median(ys))
    # Refine to black clown nose center near (cx-8..cx+12, cy-12..cy+18)
    y0, y1 = max(0, int(cy - 12)), min(H, int(cy + 20))
    x0, x1 = max(0, int(cx - 16)), min(W, int(cx + 16))
    nb = luma[y0:y1, x0:x1] < 38.0
    nys, nxs = np.where(nb)
    if len(nxs) >= 12:
        return (x0 + float(np.median(nxs)), y0 + float(np.median(nys)))
    return (cx, cy)

def shift_image(im, dx, dy):
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.alpha_composite(im, (int(round(dx)), int(round(dy))))
    return canvas

def build_all():
    print("[1/5] Chroma-keying & despilling 5 unified high-res Female builds (480x640)...")
    build_files = [
        "v7d_b0_petite.jpg",
        "v7d_b1_hourglass.jpg",
        "v7d_b2_curvy.jpg",
        "v7d_b3_voluptuous.jpg",
        "v7d_b4_fullfigured.jpg",
    ]
    builds = []
    face_pts = []
    for i, fn in enumerate(build_files):
        im = chroma_key_despill(Image.open(SRC / fn))
        fc = find_face_center(im)
        builds.append(im)
        face_pts.append(fc)
        im.save(OUT / f"hr_f_b{i}.png")
        print(f"  b{i} ({fn}): face_center=({fc[0]:.1f}, {fc[1]:.1f})")

    # Reference face center from b3 (voluptuous)
    ref_fc = face_pts[3]

    # 2. High-res Bust/Cleavage variants (Subtle & Dramatic)
    print("[2/5] Processing high-res Bust/Cleavage presets (Subtle & Dramatic)...")
    bust_subtle = chroma_key_despill(Image.open(SRC / "v7d_bust_subtle.jpg"))
    bust_dram = chroma_key_despill(Image.open(SRC / "v7d_bust_dramatic.jpg"))
    bust_subtle.save(OUT / "hr_f_bust_subtle.png")
    bust_dram.save(OUT / "hr_f_bust_dramatic.png")

    # Also build feathered chest-cleavage overlay patches aligned to each build so BUST works across ALL 5 builds!
    sub_fc = find_face_center(bust_subtle)
    dram_fc = find_face_center(bust_dram)
    ys, xs = np.mgrid[0:H, 0:W]

    def make_chest_patch(src_im, src_fc, dst_im, dst_fc, is_subtle=False):
        dx = dst_fc[0] - src_fc[0]
        dy = dst_fc[1] - src_fc[1]
        al = shift_image(src_im, dx, dy)
        sa = np.array(al, dtype=np.float32)
        da = np.array(dst_im, dtype=np.float32)
        # Feathered chest/neckline ellipse centered below neck
        cx = dst_fc[0] + 6.0
        cy = dst_fc[1] + (108.0 if is_subtle else 112.0)
        rx = 88.0 if is_subtle else 86.0
        ry = 86.0 if is_subtle else 78.0
        d = np.sqrt(((xs - cx) / rx) ** 2 + ((ys - cy) / ry) ** 2)
        m = np.clip((1.02 - d) / 0.28, 0.0, 1.0)
        # Keep strictly below chin/choker (y > dst_fc[1] + 38)
        m *= np.clip((ys - (dst_fc[1] + 34.0)) / 14.0, 0.0, 1.0)
        # Only paint where destination body is opaque (or allow slight fuller bust expansion on dramatic)
        if is_subtle:
            m *= (da[..., 3] > 180).astype(np.float32)
        else:
            m *= ((da[..., 3] > 100) & (sa[..., 3] > 180)).astype(np.float32)
        out = np.zeros_like(sa)
        out[..., :3] = sa[..., :3]
        out[..., 3] = sa[..., 3] * m
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")

    for i in range(5):
        make_chest_patch(bust_subtle, sub_fc, builds[i], face_pts[i], is_subtle=True).save(OUT / f"hr_bust_subtle_b{i}.png")
        make_chest_patch(bust_dram, dram_fc, builds[i], face_pts[i], is_subtle=False).save(OUT / f"hr_bust_dramatic_b{i}.png")

    # 3. High-res Expression patches (cozy, bold, dreamy) aligned per build
    print("[3/5] Extracting high-res expression patches (cozy, bold, dreamy)...")
    expr_cozy = chroma_key_despill(Image.open(SRC / "v7d_expr_cozy.jpg"))
    expr_bold = chroma_key_despill(Image.open(SRC / "v7d_expr_bold.jpg"))
    cozy_fc = find_face_center(expr_cozy)
    bold_fc = find_face_center(expr_bold)

    def best_shift(src_im, dst_im):
        """Find exact (dx, dy) maximizing overlap of the white clown face + dark nose in y=[80..230]."""
        sa = np.array(src_im, dtype=np.float32)[80:230, 130:290, :3].mean(axis=2)
        da = np.array(dst_im, dtype=np.float32)[80:230, 130:290, :3].mean(axis=2)
        # White clown face binary template
        st = (sa > 135).astype(np.float32)
        dt = (da > 135).astype(np.float32)
        best_s, best_d = -1e9, (0, 0)
        for dy in range(-32, 33, 2):
            for dx in range(-20, 21, 2):
                y0s, y1s = max(0, -dy), min(150, 150 - dy)
                x0s, x1s = max(0, -dx), min(160, 160 - dx)
                y0d, y1d = max(0, dy), min(150, 150 + dy)
                x0d, x1d = max(0, dx), min(160, 160 + dx)
                # Combine face silhouette overlap + negative L1 difference on face pixels
                ov = float((st[y0s:y1s, x0s:x1s] * dt[y0d:y1d, x0d:x1d]).sum())
                if ov > best_s:
                    best_s = ov; best_d = (dx, dy)
        # Fine 1px refinement around best_d using dark features (eyes+nose)
        bdx, bdy = best_d
        best_err = 1e18
        for dy in range(bdy - 3, bdy + 4):
            for dx in range(bdx - 3, bdx + 4):
                y0s, y1s = max(0, -dy), min(150, 150 - dy)
                x0s, x1s = max(0, -dx), min(160, 160 - dx)
                y0d, y1d = max(0, dy), min(150, 150 + dy)
                x0d, x1d = max(0, dx), min(160, 160 + dx)
                mask = (st[y0s:y1s, x0s:x1s] > 0.5) | (dt[y0d:y1d, x0d:x1d] > 0.5)
                if mask.sum() < 100: continue
                err = float(np.abs(sa[y0s:y1s, x0s:x1s][mask] - da[y0d:y1d, x0d:x1d][mask]).mean())
                if err < best_err:
                    best_err = err; best_d = (dx, dy)
        return best_d

    def make_expr_patch(src_im, dst_im, dst_fc):
        dx, dy = best_shift(src_im, dst_im)
        al = shift_image(src_im, dx, dy)
        sa = np.array(al, dtype=np.float32)
        # Feathered inner face ellipse centered on white face (zero seam, exact alignment!)
        d = np.sqrt(((xs - dst_fc[0]) / 36.0) ** 2 + ((ys - dst_fc[1]) / 38.0) ** 2)
        m = np.clip((1.0 - d) / 0.35, 0.0, 1.0)
        out = np.zeros_like(sa)
        out[..., :3] = sa[..., :3]
        out[..., 3] = sa[..., 3] * m
        return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")

    for i in range(5):
        pc = make_expr_patch(expr_cozy, builds[i], face_pts[i])
        pb = make_expr_patch(expr_bold, builds[i], face_pts[i])
        pc.save(OUT / f"hr_expr_cozy_b{i}.png")
        pb.save(OUT / f"hr_expr_bold_b{i}.png")
        # Dreamy = soft 65% cozy smile
        pa = np.array(pc, dtype=np.float32)
        pa[..., 3] *= 0.65
        Image.fromarray(pa.astype(np.uint8), "RGBA").save(OUT / f"hr_expr_dreamy_b{i}.png")

    # 4. High-res Hair Color Strand Recoloring (colors 1..7) per build
    print("[4/5] Building high-res hair-strand recolors (7 colors x 5 builds)...")
    HAIR_TINTS = {
        1: (108, 72, 162),   # Bruise violet
        2: (148, 42, 78),    # Burgundy
        3: (218, 174, 88),   # Antique gold/blonde
        4: (196, 204, 228),  # Mist silver
        5: (184, 78, 42),    # Rust auburn
        6: (212, 108, 152),  # Velvet rose
        7: (216, 114, 58),   # Copper
    }
    for i in range(5):
        arr = np.array(builds[i], dtype=np.float32)
        a = arr[..., 3] > 140
        r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
        luma = (r + g + b) / 3.0
        chroma = np.maximum(np.maximum(r, g), b) - np.minimum(np.minimum(r, g), b)
        fcx, fcy = face_pts[i]
        # Hair region: dark low-chroma strands ABOVE shoulders (y < fcy + 75) OR ponytail behind right side (x > fcx + 42, y < fcy + 215)
        # Strictly exclude inner face oval (eyes/nose/lips) and choker!
        in_face = (((xs - fcx) / 44.0) ** 2 + ((ys - (fcy + 2.0)) / 48.0) ** 2) < 1.0
        in_choker = (ys > fcy + 44) & (ys < fcy + 78) & (np.abs(xs - (fcx + 12)) < 45)
        in_bodysuit = (ys > fcy + 75) & (xs < fcx + 75)
        is_dark_hair = a & (luma < 86.0) & (chroma < 38.0) & ~in_face & ~in_choker & ~in_bodysuit
        # Keep within head/ponytail envelope
        in_hair_zone = (ys < fcy + 72) | ((xs > fcx + 45) & (ys < fcy + 225))
        hmask = is_dark_hair & in_hair_zone
        # Soft feather mask slightly
        hm_img = Image.fromarray((hmask.astype(np.uint8) * 255), "L").filter(ImageFilter.GaussianBlur(0.8))
        hm = np.array(hm_img, dtype=np.float32) / 255.0
        # Strand luminance [0..1]
        slum = np.clip((luma - 8.0) / 68.0, 0.08, 1.0)
        for ci, (tr, tg, tb) in HAIR_TINTS.items():
            out = np.zeros((H, W, 4), dtype=np.float32)
            # Lift dark strands cleanly into rich target hair color preserving strand highlights
            lift = 0.30 + 0.85 * slum
            out[..., 0] = np.clip(tr * lift, 0, 255)
            out[..., 1] = np.clip(tg * lift, 0, 255)
            out[..., 2] = np.clip(tb * lift, 0, 255)
            out[..., 3] = hm * 228.0
            Image.fromarray(out.astype(np.uint8), "RGBA").save(OUT / f"hr_hair_b{i}_hc{ci}.png")

    # 5. Extract High-Res Velvet Coat (12 colorways) & Antique-Gold Ruby Starlight Crown!
    print("[5/5] Extracting high-res Velvet Coat (12 colorways) & Starlight Crown...")
    coat_im = chroma_key_despill(Image.open(SRC / "v7d_coat_velvet.jpg"))
    crown_im = chroma_key_despill(Image.open(SRC / "v7d_hat_crown.jpg"))
    coat_fc = find_face_center(coat_im)
    crown_fc = find_face_center(crown_im)

    # Align coat & crown to b3 reference face center
    coat_al = shift_image(coat_im, ref_fc[0] - coat_fc[0], ref_fc[1] - coat_fc[1])
    crown_al = shift_image(crown_im, ref_fc[0] - crown_fc[0], ref_fc[1] - crown_fc[1])

    # Extract crown: pixels above forehead/eyebrows (y < ref_fc[1] - 28) that differ significantly from b3!
    b3_arr = np.array(builds[3], dtype=np.float32)
    cr_arr = np.array(crown_al, dtype=np.float32)
    diff_cr = np.abs(cr_arr[..., :3] - b3_arr[..., :3]).mean(axis=2)
    # Crown is gold/ruby perched above bangs: y < ref_fc[1] - 22, x near head [fcx-95..fcx+95]
    r_cr, g_cr, b_cr = cr_arr[..., 0], cr_arr[..., 1], cr_arr[..., 2]
    is_gold_ruby = ((r_cr > b_cr + 20) & (r_cr > 70)) | (diff_cr > 26.0)
    crown_mask = (cr_arr[..., 3] > 120) & (ys < ref_fc[1] - 26) & (np.abs(xs - ref_fc[0]) < 95) & is_gold_ruby
    cm_blur = np.array(Image.fromarray((crown_mask.astype(np.uint8) * 255), "L").filter(ImageFilter.GaussianBlur(0.6)), dtype=np.float32) / 255.0
    crown_out = cr_arr.copy()
    crown_out[..., 3] = cr_arr[..., 3] * cm_blur
    crown_clean = Image.fromarray(np.clip(crown_out, 0, 255).astype(np.uint8), "RGBA")
    crown_clean.save(OUT / "hr_hat_starlight_crown.png")

    # Extract velvet coat: pixels below choker (y > ref_fc[1] + 35) where coat_al has burgundy velvet, gold trim, or exterior coat silhouette!
    co_arr = np.array(coat_al, dtype=np.float32)
    diff_co = np.abs(co_arr[..., :3] - b3_arr[..., :3]).mean(axis=2)
    r_co, g_co, b_co = co_arr[..., 0], co_arr[..., 1], co_arr[..., 2]
    # Coat is burgundy velvet (R > G + 14 and R > B + 8), OR gilded embroidery/buttons (R > 120, G > 85, B < 90), OR exterior silhouette beyond b3!
    luma_co = (r_co + g_co + b_co) / 3.0
    is_velvet = (r_co > g_co + 8) & (r_co > b_co + 5) & (r_co < 165)
    is_dark_velvet = (luma_co < 68) & (r_co >= g_co + 3) & (diff_co > 18)
    is_gold_trim = (r_co > 112) & (g_co > 80) & (r_co > b_co + 30) & (diff_co > 15)
    is_ext = (co_arr[..., 3] > 120) & (b3_arr[..., 3] < 90)
    # Exclude central open bodysuit & inner cleavage/thighs
    in_center_open = (ys > ref_fc[1] + 45) & (np.abs(xs - (ref_fc[0] + 18)) < 85) & (r_co > 105) & (g_co > 72) & (b_co > 52) & (diff_co < 28)
    coat_mask = (co_arr[..., 3] > 120) & (ys > ref_fc[1] + 32) & (is_velvet | is_dark_velvet | is_gold_trim | is_ext) & ~in_center_open
    # Cleanly close tiny holes in coat mask
    cm_img = Image.fromarray((coat_mask.astype(np.uint8) * 255), "L").filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
    cm = np.array(cm_img, dtype=np.float32) / 255.0
    coat_base = co_arr.copy()
    coat_base[..., 3] = co_arr[..., 3] * cm

    # Recolor velvet fabric (preserving antique gold trim/buttons!) for all 12 catalog coats
    COAT_TINTS = {
        "coat_opera":          (1.00, 1.00, 1.00),  # Native lush burgundy velvet
        "coat_patchwork":      (0.95, 0.72, 0.85),  # Warm dusty plum-burgundy
        "coat_waistcoat":      (0.68, 0.56, 1.25),  # Deep plum velvet
        "coat_capelet":        (1.08, 0.82, 0.92),  # Rich crimson-burgundy
        "coat_ringmaster":     (1.25, 0.78, 0.58),  # Warm crimson-rust
        "coat_silk":           (1.28, 0.95, 0.58),  # Amber-rust silk
        "coat_bolero":         (0.88, 0.68, 1.15),  # Mauve-plum
        "coat_tailcoat":       (0.45, 0.48, 0.88),  # Midnight navy-black
        "coat_harlequin":      (0.88, 0.55, 1.18),  # Royal plum-crimson
        "coat_pierrot":        (1.35, 1.38, 1.48),  # Moonlit silver-cream
        "coat_moth":           (0.58, 0.54, 1.05),  # Dusk indigo-plum
        "coat_starlight_gala": (0.42, 0.48, 1.15),  # Starlight midnight indigo
    }
    # Gold trim pixels stay bright antique gold
    gold_px = (coat_base[..., 0] > 125) & (coat_base[..., 1] > 92) & (coat_base[..., 0] > coat_base[..., 2] + 35)
    for cid, (mr, mg, mb) in COAT_TINTS.items():
        c_out = coat_base.copy()
        vel = ~gold_px
        # Convert burgundy base to grayscale luminance first for clean tinting on non-native coats
        if cid != "coat_opera":
            lum = (0.35 * c_out[..., 0] + 0.45 * c_out[..., 1] + 0.20 * c_out[..., 2]) * 1.45
            c_out[..., 0] = np.where(vel, np.clip(lum * mr, 0, 255), c_out[..., 0])
            c_out[..., 1] = np.where(vel, np.clip(lum * mg, 0, 255), c_out[..., 1])
            c_out[..., 2] = np.where(vel, np.clip(lum * mb, 0, 255), c_out[..., 2])
        Image.fromarray(np.clip(c_out, 0, 255).astype(np.uint8), "RGBA").save(OUT / f"hr_{cid}.png")

    # Save a quick preview strip of b0, b2, b3, b3+coat+crown, b4+silver hair on train cart bg!
    print("Rendering v07d-preview-strip.png...")
    bg_raw = Image.open("/workspace/projects/sad-clown/game/assets/env/dialogue_bg.png").convert("RGBA").resize((W, H), Image.Resampling.NEAREST)
    panels = []
    # Panel 1: Petite
    p1 = bg_raw.copy(); p1.alpha_composite(builds[0]); panels.append(("Petite", p1))
    # Panel 2: Hourglass
    p2 = bg_raw.copy(); p2.alpha_composite(builds[1]); panels.append(("Hourglass", p2))
    # Panel 3: Curvy + Dramatic Bust + Cozy Smile
    p3 = bg_raw.copy(); p3.alpha_composite(builds[2])
    p3.alpha_composite(Image.open(OUT / "hr_bust_dramatic_b2.png"))
    p3.alpha_composite(Image.open(OUT / "hr_expr_cozy_b2.png"))
    panels.append(("Curvy+Dram+Cozy", p3))
    # Panel 4: Voluptuous + Velvet Coat + Starlight Crown + Bold Smirk
    p4 = bg_raw.copy(); p4.alpha_composite(builds[3])
    p4.alpha_composite(Image.open(OUT / "hr_expr_bold_b3.png"))
    p4.alpha_composite(Image.open(OUT / "hr_coat_opera.png"))
    p4.alpha_composite(crown_clean)
    panels.append(("Volupt+Coat+Crown", p4))
    # Panel 5: Full-Figured + Mist Silver Hair
    p5 = bg_raw.copy(); p5.alpha_composite(builds[4])
    p5.alpha_composite(Image.open(OUT / "hr_hair_b4_hc4.png"))
    panels.append(("Full-Fig+Silver", p5))

    pw, ph = 240, 320
    strip = Image.new("RGBA", (pw * 5, ph + 22), (14, 10, 24, 255))
    dr = ImageDraw.Draw(strip)
    for idx, (lbl, pim) in enumerate(panels):
        strip.alpha_composite(pim.resize((pw, ph), Image.Resampling.LANCZOS), (idx * pw, 0))
        dr.text((idx * pw + 8, ph + 4), lbl, fill=(240, 226, 194, 255))
    strip.save(SHOT / "v07d-preview-strip.png")
    print("ALL v0.7d HIGH-RES ASSETS BUILT SUCCESSFULLY!")

if __name__ == "__main__":
    build_all()
