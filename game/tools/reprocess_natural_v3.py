import colorsys
import sys
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance

sys.path.insert(0, "/workspace/projects/sad-clown/game/tools")
sys.path.insert(0, "/workspace/projects/sad-clown/styles/locked")
import pipeline_v2 as pv2
from catalog import ITEMS

RAW_DIR = Path("/workspace/projects/sad-clown/game/tools/raw_v2")
ASSETS = Path("/workspace/projects/sad-clown/game/assets")
ENV_DIR = ASSETS / "env"
PORT_DIR = ASSETS / "portrait"
ISO_DIR = ASSETS / "iso"
NPC_DIR = ASSETS / "npc"
PREVIEW_DIR = Path("/workspace/projects/sad-clown/game/tools/preview_v2")
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

RGB = {n: tuple(int(v[i:i+2], 16) for i in (0, 2, 4)) for n, v in pv2.PAL}
def rgba(name, a=255):
    return RGB[name] + (a,)

# Larger native isometric walking sprite canvas (~30% bigger than 48x72!)
SW, SH = 68, 104
FOOT_Y = 98
CHAR_H = 88

# Portrait canvas
PW, PH = 120, 140

# Target HSV hue/sat/val multipliers for live coat recoloring on the Natural pixel base
# (hue in 0..1, sat_target, val_scale)
COAT_HSV = {
    "crimson":  (0.975, 0.72, 1.15),  # rich velvet opera crimson
    "burgundy": (0.945, 0.62, 0.96),  # deep burgundy wine
    "amber":    (0.065, 0.70, 1.15),  # warm rust / autumn amber
    "gold":     (0.115, 0.68, 1.28),  # antique brass / ringmaster gold
    "violet":   (0.755, 0.56, 1.08),  # twilight violet
    "cream":    (0.105, 0.24, 1.75),  # vintage pierrot moon cream
}


def quantize_natural_rgb(im: Image.Image, n_colors: int = 64) -> Image.Image:
    """Crisp no-dither adaptive pixel quantization preserving rich natural colors."""
    rgb = im.convert("RGB")
    rgb = ImageEnhance.Color(rgb).enhance(1.06)
    rgb = ImageEnhance.Contrast(rgb).enhance(1.05)
    q = rgb.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE)
    return q.convert("RGB")


def quantize_natural_rgba(im: Image.Image, n_colors: int = 48) -> Image.Image:
    """Crisp no-dither adaptive pixel quantization for transparent sprites/portraits."""
    arr = np.array(im.convert("RGBA"))
    alpha = arr[:, :, 3]
    opaque = alpha >= 140
    if not np.any(opaque):
        return Image.new("RGBA", im.size, (0, 0, 0, 0))

    # Fill transparent pixels with median opaque color before MEDIANCUT so palette isn't wasted on black
    rgb_arr = arr[:, :, :3].copy()
    med = np.median(rgb_arr[opaque], axis=0).astype(np.uint8)
    rgb_arr[~opaque] = med
    rgb_im = Image.fromarray(rgb_arr, "RGB")
    rgb_im = ImageEnhance.Color(rgb_im).enhance(1.06)
    rgb_im = ImageEnhance.Contrast(rgb_im).enhance(1.04)
    q = rgb_im.quantize(colors=n_colors, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE).convert("RGB")

    out = np.zeros((arr.shape[0], arr.shape[1], 4), dtype=np.uint8)
    out[:, :, :3] = np.array(q)
    out[:, :, 3] = np.where(opaque, 255, 0)
    return Image.fromarray(out, "RGBA")


def add_sparkles(img: Image.Image, pts) -> Image.Image:
    im = img.convert("RGB").copy()
    px = im.load()
    w, h = im.size
    glint = (248, 233, 184)
    twinkle = (235, 203, 122)
    for x, y, big in pts:
        if 1 <= x < w - 1 and 1 <= y < h - 1:
            px[x, y] = glint
            if big:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    px[x + dx, y + dy] = twinkle
    return im


def extend_vertical_to_468(img_216x384: Image.Image, top_pad: int = 40, bot_pad: int = 44) -> Image.Image:
    """Extend 216x384 room cleanly to 216x468 with smooth dark vignette."""
    src = np.array(img_216x384.convert("RGB"), dtype=np.float32)
    out = np.zeros((468, 216, 3), dtype=np.float32)
    out[top_pad:top_pad + 384] = src
    bg_dark = np.array([14.0, 11.0, 22.0], dtype=np.float32)
    top_row = src[0]
    bot_row = src[-1]
    for i in range(top_pad):
        t = (top_pad - i) / float(top_pad)
        out[i] = top_row * (1.0 - t * 0.85) + bg_dark * (t * 0.85)
    for i in range(bot_pad):
        t = (i + 1) / float(bot_pad)
        out[top_pad + 384 + i] = bot_row * (1.0 - t * 0.85) + bg_dark * (t * 0.85)
    return quantize_natural_rgb(Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGB"), n_colors=72)


def process_backgrounds():
    # Home Train Cart
    hc = Image.open(RAW_DIR / "home_cart.jpg").convert("RGB").resize((216, 384), Image.Resampling.LANCZOS)
    hc_ext = extend_vertical_to_468(hc, 40, 44)
    hc_ext = add_sparkles(hc_ext, [(38, 128, True), (168, 116, True), (94, 88, False), (146, 174, False), (74, 304, False), (124, 326, True)])
    hc_ext.save(ENV_DIR / "cart_bg.png")

    # Second Cart
    sc = Image.open(RAW_DIR / "second_cart.jpg").convert("RGB").resize((216, 384), Image.Resampling.LANCZOS)
    sc_ext = extend_vertical_to_468(sc, 40, 44)
    sc_ext = add_sparkles(sc_ext, [(42, 124, True), (174, 118, True), (108, 92, False), (142, 224, False), (84, 316, True)])
    sc_ext.save(ENV_DIR / "second_cart_bg.png")

    # Dialogue / Creator / Shop Backdrop
    db = Image.open(RAW_DIR / "dialogue_bg.jpg").convert("RGB").resize((216, 384), Image.Resampling.LANCZOS)
    db_ext = extend_vertical_to_468(db, 40, 44)
    db_ext = add_sparkles(db_ext, [(26, 74, True), (188, 66, True), (54, 146, False), (168, 134, False), (112, 52, True)])
    db_ext.save(ENV_DIR / "dialogue_bg.png")

    # Lantern Midway (432x468)
    mw = Image.open(RAW_DIR / "midway.jpg").convert("RGB").resize((432, 468), Image.Resampling.LANCZOS)
    mw_q = quantize_natural_rgb(mw, n_colors=72)
    mw_q = add_sparkles(mw_q, [(72, 44, True), (156, 62, False), (288, 48, True), (368, 72, False), (196, 126, True), (324, 142, False)])
    mw_q.save(ENV_DIR / "midway_bg.png")
    print("Processed 4 Natural pixel-art backgrounds.")


def chroma_key_and_crop(src_path: Path, flip_x: bool = False, erode_px: int = 2) -> Image.Image:
    im = Image.open(src_path).convert("RGBA")
    if flip_x:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    arr = np.array(im, dtype=np.int16)
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    is_green = (g > 110) & (g - np.maximum(r, b) > 38)
    bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_green[0, x]: bg[0, x] = True; q.append((0, x))
        if is_green[h - 1, x]: bg[h - 1, x] = True; q.append((h - 1, x))
    for y in range(h):
        if is_green[y, 0] and not bg[y, 0]: bg[y, 0] = True; q.append((y, 0))
        if is_green[y, w - 1] and not bg[y, w - 1]: bg[y, w - 1] = True; q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy-1, cx), (cy+1, cx), (cy, cx-1), (cy, cx+1)):
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and is_green[ny, nx]:
                bg[ny, nx] = True
                q.append((ny, nx))

    interior_green = (g > 135) & (g - np.maximum(r, b) > 55)
    bg = bg | interior_green

    for _ in range(erode_px):
        bg_pad = np.pad(bg, 1, mode="constant", constant_values=True)
        bg = bg | bg_pad[:-2, 1:-1] | bg_pad[2:, 1:-1] | bg_pad[1:-1, :-2] | bg_pad[1:-1, 2:]

    out = arr.copy()
    fg = ~bg
    excess_g = np.maximum(0, out[:, :, 1] - np.maximum(out[:, :, 0], out[:, :, 2]))
    spill = fg & (excess_g > 6)
    out[:, :, 1] = np.where(spill, np.maximum(out[:, :, 0], out[:, :, 2]), out[:, :, 1])
    out[:, :, 3] = np.where(bg, 0, 255)

    res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    bbox = res.getbbox()
    if bbox:
        res = res.crop(bbox)
    return res


def recolor_dark_coat_hsv(im: Image.Image, ramp_name: str, y0: int, y1: int, overlay_only: bool = False) -> Image.Image:
    """Recolor dark coat fabric pixels in y0..y1 using smooth luminance-preserving HSV shift."""
    th, ts, tv = COAT_HSV[ramp_name]
    src = np.array(im.convert("RGBA"))
    out = np.zeros_like(src) if overlay_only else src.copy()
    h, w, _ = src.shape

    for y in range(max(0, y0), min(h, y1)):
        for x in range(w):
            r, g, b, a = src[y, x]
            if a < 180:
                continue
            rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
            hv, sv, vv = colorsys.rgb_to_hsv(rf, gf, bf)
            # Identify coat fabric: dark-to-mid plum/violet/burgundy/charcoal (exclude bright cream ruff/shirt & skin!)
            is_cream_or_skin = (vv > 0.56 and sv < 0.45 and 0.04 <= hv <= 0.16)
            is_brass_button  = (vv > 0.48 and sv > 0.40 and 0.07 <= hv <= 0.15)
            is_coat_fabric = (not is_cream_or_skin) and (not is_brass_button) and (vv < 0.54) and (vv > 0.05)
            if is_coat_fabric:
                # Preserve fold depth via vv while shifting hue & saturation cleanly
                new_v = min(0.92, max(0.06, vv * tv))
                new_s = min(0.85, ts * (0.65 + 0.55 * min(1.0, vv * 2.2)))
                nr, ng, nb = colorsys.hsv_to_rgb(th, new_s, new_v)
                out[y, x] = (int(nr * 255), int(ng * 255), int(nb * 255), 255)
    return Image.fromarray(out, "RGBA")


def pick_coat_ramp(item) -> str:
    iid = item["id"]
    if "opera" in iid or "crimson" in iid or "velvet" in iid: return "crimson"
    if "ringmaster" in iid or "gilt" in iid or "brass" in iid or "gold" in iid: return "gold"
    if "amber" in iid or "rust" in iid or "autumn" in iid or "lantern" in iid: return "amber"
    if "moon" in iid or "cream" in iid or "pierrot" in iid or "lace" in iid: return "cream"
    if "violet" in iid or "star" in iid or "twilight" in iid or "duster" in iid: return "violet"
    if "patch" in iid: return ""
    return "burgundy"


def process_portraits():
    def place_portrait(cropped: Image.Image) -> Image.Image:
        cw, ch = cropped.size
        scale = min((PW - 4) / float(cw), (PH - 4) / float(ch))
        nw, nh = max(1, int(round(cw * scale))), max(1, int(round(ch * scale)))
        resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
        q = quantize_natural_rgba(resized, n_colors=64)
        canvas = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        canvas.paste(q, ((PW - nw) // 2, PH - nh), q)
        return canvas

    # Player Female & Male portraits + t0/t1/t2 paint tone variants + coat overlays
    for g, fname in (("f", "player_female.jpg"), ("m", "player_male.jpg")):
        cropped = chroma_key_and_crop(RAW_DIR / fname, erode_px=2)
        base = place_portrait(cropped)
        base.save(PORT_DIR / f"base_{g}_t0.png")

        # t1 (cooler moon-white paint) and t2 (warmer rose-cream paint)
        arr = np.array(base, dtype=np.float32)
        for ti, tint in ((1, (0.94, 0.96, 1.06)), (2, (1.06, 0.97, 0.93))):
            t_arr = arr.copy()
            # Apply gently to light skin/paint pixels in upper head region (y < 76)
            head = t_arr[:76]
            lum = (head[:, :, 0] + head[:, :, 1] + head[:, :, 2]) / 3.0
            mask = (head[:, :, 3] > 180) & (lum > 110)
            for c in range(3):
                head[:, :, c] = np.where(mask, np.clip(head[:, :, c] * tint[c], 0, 255), head[:, :, c])
            t_arr[:76] = head
            Image.fromarray(t_arr.astype(np.uint8), "RGBA").save(PORT_DIR / f"base_{g}_t{ti}.png")

        # Regenerate illustrated coat overlays for Natural base
        for item in ITEMS:
            if item["slot"] != "coat":
                continue
            ramp = pick_coat_ramp(item)
            if ramp == "":
                # Patchwork base: transparent overlay so base illustrated coat shows through
                Image.new("RGBA", (PW, PH), (0, 0, 0, 0)).save(PORT_DIR / f"{item['id']}_{g}.png")
            else:
                ov = recolor_dark_coat_hsv(base, ramp, y0=74, y1=PH, overlay_only=True)
                ov.save(PORT_DIR / f"{item['id']}_{g}.png")

    # 4 NPC portraits
    for npc_id in ("vesper", "marlowe", "bram", "nell"):
        cropped = chroma_key_and_crop(RAW_DIR / f"npc_{npc_id}.jpg", erode_px=2)
        p = place_portrait(cropped)
        p.save(PORT_DIR / f"npc_{npc_id}.png")
    print("Processed 6 Natural pixel-art portraits + paint variants + coat overlays.")


def place_iso_on_canvas(cropped: Image.Image, target_h: int = CHAR_H, foot_y: int = FOOT_Y) -> Image.Image:
    cw, ch = cropped.size
    scale = target_h / float(ch)
    nw = max(1, min(SW - 2, int(round(cw * scale))))
    nh = max(1, int(round(ch * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    q = quantize_natural_rgba(resized, n_colors=48)
    canvas = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    canvas.paste(q, ((SW - nw) // 2, foot_y - nh), q)
    return canvas


def add_floor_shadow(sprite: Image.Image) -> Image.Image:
    out = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    d.ellipse([15, FOOT_Y - 4, SW - 16, FOOT_Y + 4], fill=(12, 8, 22, 92))
    d.ellipse([21, FOOT_Y - 3, SW - 22, FOOT_Y + 3], fill=(12, 8, 22, 150))
    out.alpha_composite(sprite)
    return out


def make_walk_frames(base_no_shadow: Image.Image, direction: str):
    arr = np.array(base_no_shadow)
    cx = SW // 2
    leg_y = FOOT_Y - 22

    def shift_region(src, y0, y1, x0, x1, dx, dy):
        dst = np.zeros_like(src)
        for y in range(y0, y1):
            ny = y + dy
            if 0 <= ny < SH:
                for x in range(x0, x1):
                    nx = x + dx
                    if 0 <= nx < SW and src[y, x, 3] > 0:
                        dst[ny, nx] = src[y, x]
        return dst

    if direction == "e":
        f1 = np.zeros_like(arr)
        f1[1:SH, :] = arr[0:SH-1, :]
        f0 = arr.copy()
        f0[leg_y:SH, :] = 0
        for leg in (shift_region(arr, leg_y, SH, 0, cx, +3, 0), shift_region(arr, leg_y, SH, cx, SW, -3, 0)):
            m = leg[:, :, 3] > 0
            f0[m] = leg[m]
        f2 = np.zeros_like(arr)
        f2[1:leg_y, :] = arr[0:leg_y-1, :]
        for leg in (shift_region(arr, leg_y, SH, cx, SW, -5, 0), shift_region(arr, leg_y, SH, 0, cx, +5, -1)):
            m = leg[:, :, 3] > 0
            f2[m] = leg[m]
        return [add_floor_shadow(Image.fromarray(f, "RGBA")) for f in (f0, f1, f2)]
    else:
        f0 = arr.copy()
        f1 = np.zeros_like(arr)
        f1[1:leg_y, :] = arr[0:leg_y-1, :]
        for leg in (shift_region(arr, leg_y, SH, cx, SW, 0, +1), shift_region(arr, leg_y, SH, 0, cx, 0, -2)):
            m = leg[:, :, 3] > 0
            f1[m] = leg[m]
        f2 = np.zeros_like(arr)
        f2[1:leg_y, :] = arr[0:leg_y-1, :]
        for leg in (shift_region(arr, leg_y, SH, 0, cx, 0, +1), shift_region(arr, leg_y, SH, cx, SW, 0, -2)):
            m = leg[:, :, 3] > 0
            f2[m] = leg[m]
        return [add_floor_shadow(Image.fromarray(f, "RGBA")) for f in (f0, f1, f2)]


def gen_larger_iso_hats():
    """Generate crisp 68x104 shaded pixel hat overlays aligned cleanly to head top (y=6..18)."""
    hat_items = [it for it in ITEMS if it["slot"] == "hat"]
    cx = SW // 2
    for item in hat_items:
        iid = item["id"]
        for d_name in ("s", "e", "n"):
            im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
            dr = ImageDraw.Draw(im)
            if "crescent" in iid or "jester" in iid or "cone" in iid or "clown" in iid:
                pts = [(cx - 10, 15), (cx - 5, 5), (cx + 2, 1), (cx + 10, 4), (cx + 13, 8), (cx + 7, 8), (cx + 3, 15)]
                dr.polygon(pts, fill=rgba("night violet"), outline=rgba("void"))
                dr.line([(cx - 5, 6), (cx + 2, 3), (cx + 9, 5)], fill=rgba("twilight lavender"))
                dr.rectangle([cx - 10, 14, cx + 7, 17], fill=rgba("deep burgundy"), outline=rgba("void"))
                dr.rectangle([cx - 9, 14, cx + 6, 15], fill=rgba("antique gold"))
                dr.rectangle([cx + 11, 7, cx + 14, 10], fill=rgba("antique gold"), outline=rgba("void"))
                dr.point((cx + 12, 7), fill=rgba("pale gold glint"))
            elif "top" in iid or "ringmaster" in iid or "stovepipe" in iid:
                dr.rectangle([cx - 12, 14, cx + 12, 17], fill=rgba("deep violet"), outline=rgba("void"))
                dr.rectangle([cx - 8, 2, cx + 8, 14], fill=rgba("midnight violet"), outline=rgba("void"))
                dr.rectangle([cx - 7, 3, cx + 3, 13], fill=rgba("night violet"))
                dr.rectangle([cx - 7, 11, cx + 7, 14], fill=rgba("crimson"))
                dr.rectangle([cx - 3, 11, cx + 3, 14], fill=rgba("antique gold"))
            elif "bowler" in iid or "derby" in iid:
                dr.ellipse([cx - 12, 12, cx + 12, 17], fill=rgba("deep violet"), outline=rgba("void"))
                dr.pieslice([cx - 9, 4, cx + 9, 17], 180, 360, fill=rgba("night violet"), outline=rgba("void"))
                dr.rectangle([cx - 8, 12, cx + 8, 14], fill=rgba("antique gold"))
            elif "beret" in iid or "velvet" in iid:
                dr.ellipse([cx - 12, 5, cx + 12, 16], fill=rgba("deep burgundy"), outline=rgba("void"))
                dr.ellipse([cx - 9, 6, cx + 8, 13], fill=rgba("crimson"))
                dr.rectangle([cx - 1, 3, cx + 2, 6], fill=rgba("antique gold"))
            else:
                dr.ellipse([cx - 11, 7, cx + 11, 16], fill=rgba("deep burgundy"), outline=rgba("void"))
                dr.rectangle([cx - 8, 12, cx + 8, 15], fill=rgba("antique gold"))
                dr.point((cx, 8), fill=rgba("twinkle gold"))
            im.save(ISO_DIR / f"v2_{iid}_{d_name}.png")
    print(f"Generated {len(hat_items) * 3} aligned 68x104 isometric hat overlays.")


def process_iso_sprites():
    for g, name in (("f", "female"), ("m", "male")):
        for d_name in ("s", "e", "n"):
            cropped = chroma_key_and_crop(RAW_DIR / f"iso_{name}_{d_name}.jpg", flip_x=(d_name == "e"), erode_px=2)
            base_no_shadow = place_iso_on_canvas(cropped, target_h=CHAR_H, foot_y=FOOT_Y)
            frames = make_walk_frames(base_no_shadow, d_name)
            for fi, fr in enumerate(frames):
                fr.save(ISO_DIR / f"v2_player_{g}_{d_name}_{fi}.png")
            for ramp_name in COAT_HSV.keys():
                for fi, fr in enumerate(frames):
                    rc = recolor_dark_coat_hsv(fr, ramp_name, y0=32, y1=74, overlay_only=False)
                    rc.save(ISO_DIR / f"v2_player_{g}_{ramp_name}_{d_name}_{fi}.png")

    for npc_id, h_px in (("vesper", 86), ("marlowe", 90), ("bram", 91), ("nell", 87)):
        cropped = chroma_key_and_crop(RAW_DIR / f"iso_{npc_id}.jpg", flip_x=False, erode_px=2)
        base_no_shadow = place_iso_on_canvas(cropped, target_h=h_px, foot_y=FOOT_Y)
        add_floor_shadow(base_no_shadow).save(NPC_DIR / f"{npc_id}_s.png")

    gen_larger_iso_hats()
    print("Processed all larger 68x104 Natural isometric sprites + live coat recolors!")


if __name__ == "__main__":
    process_backgrounds()
    process_portraits()
    process_iso_sprites()
