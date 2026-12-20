import sys
from pathlib import Path
from collections import deque
import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, "/workspace/projects/sad-clown/styles/locked")
import pipeline_v2 as pv2

RAW = Path("/workspace/projects/sad-clown/game/tools/raw_v2")
ASSETS = Path("/workspace/projects/sad-clown/game/assets")
ENV_DIR = ASSETS / "env"
NPC_DIR = ASSETS / "npc"
PORT_DIR = ASSETS / "portrait"
PREVIEW_DIR = Path("/workspace/projects/sad-clown/game/tools/preview_v2")
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

C = {n: tuple(int(v[i:i+2], 16) for i in (0, 2, 4)) for n, v in pv2.PAL}
ALLOWED_RGB = set(C.values())

def add_sparkles(img: Image.Image, pts):
    W, H = img.size
    def put(xx, yy, cname):
        if 0 <= xx < W and 0 <= yy < H:
            img.putpixel((xx, yy), C[cname] + ((255,) if img.mode == "RGBA" else ()))
    for x, y, kind in pts:
        if kind == "small":
            put(x, y, "twinkle gold")
        elif kind == "cross":
            put(x, y, "pale gold glint")
            for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                put(x+dx, y+dy, "antique gold")

def extend_vertical_to_468(img_216x384: Image.Image, top_pad=34, bot_pad=50) -> Image.Image:
    """Extend a 216x384 quantized RGB image to 216x468 with smooth dithered twilight violet vignette."""
    W, H = img_216x384.size
    assert W == 216 and H == 384, f"Unexpected {W}x{H}"
    out = Image.new("RGBA", (W, H + top_pad + bot_pad), C["void"] + (255,))
    out.paste(img_216x384.convert("RGBA"), (0, top_pad))
    px = out.load()
    src = img_216x384.load()
    void_c = C["void"] + (255,)
    mid_c = C["midnight violet"] + (255,)
    deep_c = C["deep violet"] + (255,)

    # Top extension: fade from top edge row upward into void/midnight violet
    for y in range(top_pad):
        t = y / max(1, top_pad - 1)  # 0 at very top -> 1 near room ceiling
        for x in range(W):
            bayer = ((x & 1) * 2 + (y & 1)) * 0.12 - 0.18
            v = t + bayer
            if v > 0.72:
                px[x, y] = src[x, min(3, (top_pad - 1 - y) // 2)] + (255,)
            elif v > 0.35:
                px[x, y] = mid_c
            else:
                px[x, y] = void_c

    # Bottom extension: fade from bottom edge row downward into dark floor/void
    base_y = top_pad + H
    for i in range(bot_pad):
        y = base_y + i
        t = 1.0 - (i / max(1, bot_pad - 1))  # 1 near room floor -> 0 at very bottom
        for x in range(W):
            bayer = ((x & 1) * 2 + (y & 1)) * 0.12 - 0.18
            v = t + bayer
            if v > 0.70:
                px[x, y] = src[x, H - 1 - min(4, i // 2)] + (255,)
            elif v > 0.35:
                px[x, y] = mid_c
            else:
                px[x, y] = void_c
    return out

def process_bg_9x16(src_path: Path, dst_path: Path, bright=1.02, top_pad=34, bot_pad=50, sparkles=()):
    # Resize to exact 9:16 (216x384) via pipeline_v2
    im = Image.open(src_path).convert("RGB")
    # Crop or resize slightly so aspect is exactly 216:384
    target_ratio = 216 / 384
    cur_ratio = im.width / im.height
    if abs(cur_ratio - target_ratio) > 0.01:
        if cur_ratio > target_ratio:
            nw = round(im.height * target_ratio)
            x0 = (im.width - nw) // 2
            im = im.crop((x0, 0, x0 + nw, im.height))
        else:
            nh = round(im.width / target_ratio)
            y0 = (im.height - nh) // 2
            im = im.crop((0, y0, im.width, y0 + nh))
    tmp = PREVIEW_DIR / f"_tmp_{dst_path.stem}.png"
    im.save(tmp)
    q_img, _, _ = pv2.process(str(tmp), 216, bright=bright)
    if q_img.height != 384:
        q_img = q_img.resize((216, 384), Image.NEAREST)
    full = extend_vertical_to_468(q_img, top_pad=top_pad, bot_pad=bot_pad)
    if sparkles:
        add_sparkles(full, sparkles)
    full.save(dst_path)
    print(f"Saved BG {dst_path.name}: {full.size}")
    return full

def process_midway(src_path: Path, dst_path: Path):
    im = Image.open(src_path).convert("RGB")
    # Target 432x468 (ratio 0.923) from 1:1
    target_ratio = 432 / 468
    nw = round(im.height * target_ratio)
    x0 = (im.width - nw) // 2
    im = im.crop((x0, 0, x0 + nw, im.height))
    tmp = PREVIEW_DIR / "_tmp_midway.png"
    im.save(tmp)
    q_img, _, _ = pv2.process(str(tmp), 432, bright=1.04)
    if q_img.height != 468:
        q_img = q_img.resize((432, 468), Image.NEAREST)
    full = q_img.convert("RGBA")
    add_sparkles(full, [
        (54, 42, "small"), (126, 28, "cross"), (210, 52, "small"),
        (294, 34, "small"), (368, 46, "cross"), (402, 72, "small"),
        (88, 128, "small"), (174, 146, "small"), (260, 138, "small"), (342, 152, "small"),
    ])
    full.save(dst_path)
    print(f"Saved Midway {dst_path.name}: {full.size}")
    return full

def chroma_key_portrait(src_path: Path, dst_path: Path, target_w=120, target_h=140, bright=1.06):
    im = Image.open(src_path).convert("RGB")
    arr = np.asarray(im, dtype=np.float32)
    r, g, b = arr[..., 0], arr[..., 1], arr[..., 2]
    H, W = r.shape

    # High-res green-screen mask: strong green dominance
    is_green = (g > 95) & ((g - np.maximum(r, b)) > 28)

    # Flood-fill from all 4 borders so we never punch holes inside the character
    bg = np.zeros((H, W), dtype=bool)
    q = deque()
    for x in range(W):
        if is_green[0, x]: bg[0, x] = True; q.append((0, x))
        if is_green[H-1, x]: bg[H-1, x] = True; q.append((H-1, x))
    for y in range(H):
        if is_green[y, 0]: bg[y, 0] = True; q.append((y, 0))
        if is_green[y, W-1]: bg[y, W-1] = True; q.append((y, W-1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy-1,cx),(cy+1,cx),(cy,cx-1),(cy,cx+1)):
            if 0 <= ny < H and 0 <= nx < W and not bg[ny, nx] and is_green[ny, nx]:
                bg[ny, nx] = True
                q.append((ny, nx))

    fg = ~bg
    # Dilate bg by 2px at high-res (removes anti-aliased green fringe)
    fg_img = Image.fromarray((fg * 255).astype(np.uint8), "L").filter(ImageFilter.MinFilter(5))
    fg = np.asarray(fg_img) > 127

    # Despill any remaining green spill on foreground pixels (none of our 29 palette colors are green!)
    despilled = arr.copy()
    max_rb = np.maximum(r, b)
    spill = fg & (g > max_rb)
    despilled[..., 1] = np.where(spill, max_rb, g)
    # Fill bg with neutral dark plum so median/box resize never bleeds green into edges!
    for ch, val in enumerate([23, 17, 43]):
        despilled[..., ch] = np.where(fg, despilled[..., ch], val)

    # Crop to foreground bounding box with consistent framing (bottom anchored!)
    ys, xs = np.where(fg)
    y0, y1 = int(ys.min()), int(ys.max())
    x0, x1 = int(xs.min()), int(xs.max())
    # Add small top headroom (~6% of fg height) and keep bottom anchored
    fg_h = y1 - y0 + 1
    fg_w = x1 - x0 + 1
    pad_top = max(0, int(fg_h * 0.06))
    y0c = max(0, y0 - pad_top)
    crop_h = y1 - y0c + 1
    # Target aspect ratio 120/140
    target_ratio = target_w / target_h
    desired_w = int(round(crop_h * target_ratio))
    cx = (x0 + x1) // 2
    x0c = cx - desired_w // 2
    x1c = x0c + desired_w

    # Create padded canvas if x0c < 0 or x1c > W
    canvas_rgb = np.full((crop_h, desired_w, 3), [23, 17, 43], dtype=np.uint8)
    canvas_a = np.zeros((crop_h, desired_w), dtype=np.uint8)
    sx0 = max(0, x0c); sx1 = min(W, x1c)
    dx0 = sx0 - x0c; dx1 = dx0 + (sx1 - sx0)
    canvas_rgb[:, dx0:dx1] = np.clip(despilled[y0c:y1+1, sx0:sx1], 0, 255).astype(np.uint8)
    canvas_a[:, dx0:dx1] = (fg[y0c:y1+1, sx0:sx1] * 255).astype(np.uint8)

    tmp_rgb = PREVIEW_DIR / f"_tmp_{dst_path.stem}.png"
    Image.fromarray(canvas_rgb, "RGB").save(tmp_rgb)

    q_rgb, out_idx, _ = pv2.process(str(tmp_rgb), target_w, bright=bright)
    if q_rgb.size != (target_w, target_h):
        q_rgb = q_rgb.resize((target_w, target_h), Image.NEAREST)
    a_small = Image.fromarray(canvas_a, "L").resize((target_w, target_h), Image.BOX)
    a_bin = a_small.point(lambda p: 255 if p >= 135 else 0)

    rgba_im = q_rgb.convert("RGBA")
    rgba_im.putalpha(a_bin)
    # Zero out transparent pixels
    px = np.asarray(rgba_im).copy()
    px[px[..., 3] == 0] = [0, 0, 0, 0]
    final = Image.fromarray(px, "RGBA")
    final.save(dst_path)
    print(f"Saved Portrait {dst_path.name}: {final.size} (fg bbox in 120x140: x={np.where(px[...,3]>0)[1].min()}..{np.where(px[...,3]>0)[1].max()}, y={np.where(px[...,3]>0)[0].min()}..{np.where(px[...,3]>0)[0].max()})")
    return final

def make_paint_tone_variants(base_path: Path, stem_prefix: str):
    """Create t0 (Lantern warm), t1 (Moon cool), t2 (Velvet lavender) paint tone variants."""
    im = Image.open(base_path).convert("RGBA")
    # t0 is the warm lantern base itself
    im.save(PORT_DIR / f"{stem_prefix}_t0.png")

    # Map cream colors for t1 (cooler moon cream) and t2 (soft lavender-mist paint)
    remap_t1 = {
        C["lantern cream"]: C["moon cream"],
        C["warm cream"]: C["white paint shade"],
        C["warm cream shade"]: C["twilight lavender"],
    }
    remap_t2 = {
        C["lantern cream"]: C["moon mist"],
        C["warm cream"]: C["pale lavender"],
        C["warm cream shade"]: C["dusty mauve"],
    }
    for suffix, mp in [("t1", remap_t1), ("t2", remap_t2)]:
        out = im.copy()
        px = out.load()
        for y in range(out.height):
            for x in range(out.width):
                r, g, b, a = px[x, y]
                if a > 0 and (r, g, b) in mp:
                    nr, ng, nb = mp[(r, g, b)]
                    px[x, y] = (nr, ng, nb, a)
        out.save(PORT_DIR / f"{stem_prefix}_{suffix}.png")

# 1. Process all 4 backgrounds
home_bg = process_bg_9x16(RAW / "home_cart.jpg", ENV_DIR / "cart_bg.png", bright=1.02, top_pad=34, bot_pad=50, sparkles=[
    (70, 86, "small"), (124, 74, "small"), (146, 100, "cross"), (60, 118, "small"),
    (160, 64, "small"), (40, 154, "small"), (176, 162, "small"), (100, 184, "small"),
    (150, 296, "small"), (62, 306, "small"),
])
cart2_bg = process_bg_9x16(RAW / "second_cart.jpg", ENV_DIR / "cart2_bg.png", bright=1.04, top_pad=34, bot_pad=50, sparkles=[
    (66, 90, "small"), (154, 102, "cross"), (116, 148, "small"), (170, 224, "small"), (58, 286, "small"),
])
midway_bg = process_midway(RAW / "midway.jpg", ENV_DIR / "midway_bg.png")
dlg_bg = process_bg_9x16(RAW / "dialogue_bg.jpg", ENV_DIR / "dialogue_bg.png", bright=1.06, top_pad=24, bot_pad=60, sparkles=[
    (150, 64, "small"), (186, 94, "cross"), (170, 134, "small"), (196, 174, "small"), (140, 44, "small"),
])

# 2. Process all 6 portraits
p_m = chroma_key_portrait(RAW / "player_male.jpg", PORT_DIR / "base_m_t0.png", bright=1.06)
p_f = chroma_key_portrait(RAW / "player_female.jpg", PORT_DIR / "base_f_t0.png", bright=1.06)
make_paint_tone_variants(PORT_DIR / "base_m_t0.png", "base_m")
make_paint_tone_variants(PORT_DIR / "base_f_t0.png", "base_f")

p_v = chroma_key_portrait(RAW / "npc_vesper.jpg", NPC_DIR / "vesper_portrait.png", bright=1.06)
p_ma = chroma_key_portrait(RAW / "npc_marlowe.jpg", NPC_DIR / "marlowe_portrait.png", bright=1.06)
p_b = chroma_key_portrait(RAW / "npc_bram.jpg", NPC_DIR / "bram_portrait.png", bright=1.06)
p_n = chroma_key_portrait(RAW / "npc_nell.jpg", NPC_DIR / "nell_portrait.png", bright=1.06)

# 3. Build a 3x2 portrait preview sheet over dialogue_bg (scaled 2x nearest) to visually check edges!
sheet = Image.new("RGBA", (120 * 3, 140 * 2), C["void"] + (255,))
bg_crop = dlg_bg.crop((20, 80, 140, 220))
for idx, im in enumerate([p_m, p_f, p_v, p_ma, p_b, p_n]):
    cx = (idx % 3) * 120
    cy = (idx // 3) * 140
    tile = bg_crop.copy()
    tile.alpha_composite(im)
    sheet.paste(tile, (cx, cy))
sheet.resize((sheet.width * 2, sheet.height * 2), Image.NEAREST).save(PREVIEW_DIR / "portraits_sheet.png")

# Save 2x preview of cart_bg & midway_bg
home_bg.resize((home_bg.width * 2, home_bg.height * 2), Image.NEAREST).save(PREVIEW_DIR / "cart_bg_2x.png")
print("Done quantize_v2_assets.py!")
