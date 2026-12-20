import sys
from collections import deque
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/workspace/projects/sad-clown/game/tools")
sys.path.insert(0, "/workspace/projects/sad-clown/styles/locked")
import pipeline_v2 as pv2
from catalog import ITEMS

RAW_DIR = Path("/workspace/projects/sad-clown/game/tools/raw_v2")
ASSETS = Path("/workspace/projects/sad-clown/game/assets")
ISO_DIR = ASSETS / "iso"
NPC_DIR = ASSETS / "npc"
PREVIEW_DIR = Path("/workspace/projects/sad-clown/game/tools/preview_v2")
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

PAL_NAMES = [n for n, _ in pv2.PAL]
PAL_RGB = np.array([[int(v[i:i+2], 16) for i in (0, 2, 4)] for _, v in pv2.PAL], dtype=np.float32)
RGB = {n: tuple(int(v[i:i+2], 16) for i in (0, 2, 4)) for n, v in pv2.PAL}

def rgba(name, a=255):
    return RGB[name] + (a,)

# Target canvas for all isometric walking sprites: 48x72 (feet anchored at y=67, head top ~y=6)
SW, SH = 54, 84
FOOT_Y = 79
CHAR_H = 70  # rich adult presence matching 01-iso-cart-v2.png inside 216x468 room!

COAT_RAMPS = {
    "burgundy": ("burgundy shadow", "deep burgundy", "crimson", "rust", "amber glow"),
    "amber":    ("burgundy shadow", "warm shadow", "rust", "burnt orange", "amber glow"),
    "violet":   ("void", "deep violet", "night violet", "bruised purple", "pale lavender"),
    "gold":     ("warm shadow", "brass", "antique gold", "twinkle gold", "pale gold glint"),
    "crimson":  ("burgundy shadow", "deep burgundy", "crimson", "burnt orange", "amber glow"),
    "cream":    ("warm shadow", "warm cream shade", "warm cream", "lantern cream", "moon cream"),
}

BASE_COAT_DARK = {RGB["midnight violet"], RGB["deep violet"], RGB["plum shadow"], RGB["burgundy shadow"]}
BASE_COAT_MID  = {RGB["night violet"], RGB["bruised purple"], RGB["deep burgundy"]}
BASE_COAT_HI   = {RGB["dusty plum"], RGB["dusty mauve"], RGB["crimson"], RGB["rust"]}

def chroma_key_and_crop(src_path: Path, flip_x: bool = False) -> Image.Image:
    """Clean border flood-fill chroma key + alpha erosion + green despill, returns tight RGBA."""
    im = Image.open(src_path).convert("RGBA")
    if flip_x:
        im = im.transpose(Image.FLIP_LEFT_RIGHT)
    arr = np.array(im, dtype=np.int16)
    h, w, _ = arr.shape
    r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

    # Green screen mask: strong green dominance
    is_green = (g > 110) & (g - np.maximum(r, b) > 38)

    # Border flood-fill so we only remove background connected to edges
    bg = np.zeros((h, w), dtype=bool)
    q = deque()
    for x in range(w):
        if is_green[0, x]:
            bg[0, x] = True; q.append((0, x))
        if is_green[h - 1, x]:
            bg[h - 1, x] = True; q.append((h - 1, x))
    for y in range(h):
        if is_green[y, 0] and not bg[y, 0]:
            bg[y, 0] = True; q.append((y, 0))
        if is_green[y, w - 1] and not bg[y, w - 1]:
            bg[y, w - 1] = True; q.append((y, w - 1))

    while q:
        cy, cx = q.popleft()
        for ny, nx in ((cy-1, cx), (cy+1, cx), (cy, cx-1), (cy, cx+1)):
            if 0 <= ny < h and 0 <= nx < w and not bg[ny, nx] and is_green[ny, nx]:
                bg[ny, nx] = True
                q.append((ny, nx))

    # Also remove any tiny interior green pockets (like between legs / coat hem)
    interior_green = (g > 135) & (g - np.maximum(r, b) > 55)
    bg = bg | interior_green

    # Dilate background mask by 2px at full res to kill green fringe
    for _ in range(2):
        bg_pad = np.pad(bg, 1, mode="constant", constant_values=True)
        bg = (
            bg
            | bg_pad[:-2, 1:-1]
            | bg_pad[2:, 1:-1]
            | bg_pad[1:-1, :-2]
            | bg_pad[1:-1, 2:]
        )

    out = arr.copy()
    # Green despill on remaining edge pixels
    fg = ~bg
    excess_g = np.maximum(0, out[:, :, 1] - np.maximum(out[:, :, 0], out[:, :, 2]))
    spill_mask = fg & (excess_g > 6)
    out[:, :, 1] = np.where(spill_mask, np.maximum(out[:, :, 0], out[:, :, 2]), out[:, :, 1])
    out[:, :, 3] = np.where(bg, 0, 255)

    res = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")
    bbox = res.getbbox()
    if bbox:
        res = res.crop(bbox)
    return res


def quantize_sprite_rgba(im: Image.Image) -> Image.Image:
    """Quantize opaque pixels strictly to the locked 29-color v2 palette (no dithering noise on tiny sprites)."""
    arr = np.array(im, dtype=np.float32)
    h, w, _ = arr.shape
    alpha = arr[:, :, 3]
    rgb = arr[:, :, :3].reshape(-1, 3)

    # Weighted perceptual RGB distance (slightly emphasizing luminance & warm amber/crimson fidelity)
    diff = rgb[:, None, :] - PAL_RGB[None, :, :]
    weights = np.array([2.0, 3.0, 1.5], dtype=np.float32)
    dist = np.sum((diff * diff) * weights[None, None, :], axis=2)
    idx = np.argmin(dist, axis=1)
    q_rgb = PAL_RGB[idx].reshape(h, w, 3).astype(np.uint8)

    out = np.zeros((h, w, 4), dtype=np.uint8)
    out[:, :, :3] = q_rgb
    out[:, :, 3] = np.where(alpha >= 140, 255, 0)
    return Image.fromarray(out, "RGBA")


def place_on_canvas(cropped: Image.Image, target_h: int = CHAR_H, foot_y: int = FOOT_Y) -> Image.Image:
    """Resize cropped RGBA character proportionally to target_h, quantize to 29 colors, and center on SWxSH."""
    cw, ch = cropped.size
    scale = target_h / float(ch)
    nw = max(1, min(SW - 2, int(round(cw * scale))))
    nh = max(1, int(round(ch * scale)))

    # LANCZOS downsample for rich anti-aliased detail before crisp palette quantization
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    q = quantize_sprite_rgba(resized)

    canvas = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    ox = (SW - nw) // 2
    oy = foot_y - nh
    canvas.paste(q, (ox, oy), q)
    return canvas


def add_floor_shadow(sprite: Image.Image) -> Image.Image:
    """Add soft dark violet elliptical floor shadow underneath the boots."""
    out = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
    d = ImageDraw.Draw(out)
    # Soft outer shadow + darker inner contact shadow right at FOOT_Y
    d.ellipse([11, FOOT_Y - 3, SW - 12, FOOT_Y + 3], fill=rgba("void", 90))
    d.ellipse([15, FOOT_Y - 2, SW - 16, FOOT_Y + 2], fill=rgba("void", 145))
    out.alpha_composite(sprite)
    return out


def make_walk_frames(base_no_shadow: Image.Image, direction: str) -> list[Image.Image]:
    """
    Create smooth 3-frame walk cycle (0=idle, 1=left stride, 2=right stride)
    from the illustrated sprite without losing any pixel-art richness!
    """
    arr = np.array(base_no_shadow)
    cx = SW // 2
    leg_y = FOOT_Y - 16  # knee-to-boot region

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
        # Our generated side-profile sprite is already mid-stride!
        # Frame 1: forward stride (bob down 1px on torso, slight lean forward)
        f1 = np.zeros_like(arr)
        f1[1:SH, :] = arr[0:SH-1, :]  # subtle 1px walk step bob
        # Frame 0 (idle): bring trailing/leading boots slightly closer together + upright
        f0 = arr.copy()
        f0[leg_y:SH, :] = 0
        left_leg = shift_region(arr, leg_y, SH, 0, cx, +2, 0)
        right_leg = shift_region(arr, leg_y, SH, cx, SW, -2, 0)
        # Composite legs cleanly
        for leg in (left_leg, right_leg):
            m = leg[:, :, 3] > 0
            f0[m] = leg[m]
        # Frame 2 (opposite stride): swap stride emphasis + 1px bob
        f2 = np.zeros_like(arr)
        f2[0:leg_y, :] = arr[0:leg_y, :]
        # Shift torso 1px down for stride bounce
        f2[1:leg_y, :] = arr[0:leg_y-1, :]
        f2[0, :] = 0
        left_leg2 = shift_region(arr, leg_y, SH, 0, cx, +4, -1)
        right_leg2 = shift_region(arr, leg_y, SH, cx, SW, -4, 0)
        for leg in (right_leg2, left_leg2):
            m = leg[:, :, 3] > 0
            f2[m] = leg[m]
        return [
            add_floor_shadow(Image.fromarray(f0, "RGBA")),
            add_floor_shadow(Image.fromarray(f1, "RGBA")),
            add_floor_shadow(Image.fromarray(f2, "RGBA")),
        ]
    else:
        # Front (s) and Back (n): crisp standing frame 0, alternating boot lift + 1px torso bob for 1 & 2
        f0 = arr.copy()

        f1 = np.zeros_like(arr)
        f1[1:leg_y, :] = arr[0:leg_y-1, :]  # 1px bob
        l1 = shift_region(arr, leg_y, SH, 0, cx, 0, -2)   # left foot steps up
        r1 = shift_region(arr, leg_y, SH, cx, SW, 0, +1)  # right foot planted
        for leg in (r1, l1):
            m = leg[:, :, 3] > 0
            f1[m] = leg[m]

        f2 = np.zeros_like(arr)
        f2[1:leg_y, :] = arr[0:leg_y-1, :]  # 1px bob
        l2 = shift_region(arr, leg_y, SH, 0, cx, 0, +1)   # left foot planted
        r2 = shift_region(arr, leg_y, SH, cx, SW, 0, -2)  # right foot steps up
        for leg in (l2, r2):
            m = leg[:, :, 3] > 0
            f2[m] = leg[m]

        return [
            add_floor_shadow(Image.fromarray(f0, "RGBA")),
            add_floor_shadow(Image.fromarray(f1, "RGBA")),
            add_floor_shadow(Image.fromarray(f2, "RGBA")),
        ]


def recolor_coat(sprite: Image.Image, ramp_name: str) -> Image.Image:
    """Recolor the coat torso region (y=23..51) preserving 4-tier fold depth while keeping head, ruff, hands, and boots intact."""
    c0, c1, c2, c3, c4 = [RGB[n] for n in COAT_RAMPS[ramp_name]]
    deep_shadow = {RGB["midnight violet"], RGB["burgundy shadow"]}
    mid_shadow  = {RGB["deep violet"], RGB["plum shadow"]}
    out = sprite.copy()
    px = out.load()
    for y in range(27, 60):
        for x in range(SW):
            r, g, b, a = px[x, y]
            if a < 255:
                continue
            col = (r, g, b)
            if col in deep_shadow:
                px[x, y] = c0 + (255,)
            elif col in mid_shadow:
                px[x, y] = c1 + (255,)
            elif col in BASE_COAT_MID:
                px[x, y] = c2 + (255,)
            elif col in BASE_COAT_HI:
                px[x, y] = c3 + (255,)
    return out


def gen_v2_iso_hats():
    """Generate crisp 48x72 shaded pixel hat overlays aligned cleanly to head top (y=5..14)."""
    hat_items = [it for it in ITEMS if it["slot"] == "hat"]
    for item in hat_items:
        iid = item["id"]
        for d_name in ("s", "e", "n"):
            im = Image.new("RGBA", (SW, SH), (0, 0, 0, 0))
            dr = ImageDraw.Draw(im)
            cx = SW // 2
            if "crescent" in iid or "jester" in iid or "cone" in iid or "clown" in iid:
                # Curved violet crescent clown hat with dangling gold bell
                pts = [(cx - 7, 11), (cx - 4, 4), (cx + 1, 1), (cx + 7, 3), (cx + 9, 6), (cx + 5, 6), (cx + 2, 11)]
                dr.polygon(pts, fill=rgba("night violet"), outline=rgba("void"))
                dr.line([(cx - 4, 5), (cx + 1, 2), (cx + 6, 4)], fill=rgba("twilight lavender"))
                dr.rectangle([cx - 7, 10, cx + 5, 12], fill=rgba("deep burgundy"), outline=rgba("void"))
                dr.rectangle([cx - 6, 10, cx + 4, 10], fill=rgba("antique gold"))
                # Gold bell at tip
                dr.rectangle([cx + 8, 5, cx + 10, 7], fill=rgba("antique gold"), outline=rgba("void"))
                dr.point((cx + 9, 5), fill=rgba("pale gold glint"))
            elif "top" in iid or "ringmaster" in iid or "stovepipe" in iid:
                # Tall vintage velvet top hat with crimson/gold band
                dr.rectangle([cx - 9, 10, cx + 9, 12], fill=rgba("deep violet"), outline=rgba("void"))
                dr.rectangle([cx - 6, 2, cx + 6, 10], fill=rgba("midnight violet"), outline=rgba("void"))
                dr.rectangle([cx - 5, 3, cx + 2, 9], fill=rgba("night violet"))
                dr.rectangle([cx - 5, 8, cx + 5, 10], fill=rgba("crimson"))
                dr.rectangle([cx - 2, 8, cx + 2, 10], fill=rgba("antique gold"))
                dr.point((cx, 8), fill=rgba("pale gold glint"))
            elif "bowler" in iid or "derby" in iid:
                dr.ellipse([cx - 9, 9, cx + 9, 13], fill=rgba("deep violet"), outline=rgba("void"))
                dr.pieslice([cx - 7, 3, cx + 7, 13], 180, 360, fill=rgba("night violet"), outline=rgba("void"))
                dr.rectangle([cx - 6, 9, cx + 6, 10], fill=rgba("antique gold"))
            elif "beret" in iid or "velvet" in iid:
                dr.ellipse([cx - 9, 4, cx + 9, 12], fill=rgba("deep burgundy"), outline=rgba("void"))
                dr.ellipse([cx - 7, 5, cx + 6, 10], fill=rgba("crimson"))
                dr.rectangle([cx - 1, 3, cx + 1, 5], fill=rgba("antique gold"))
            else:
                # Stylish miniature burgundy & gold circus cap / ribbon fascinator
                dr.ellipse([cx - 8, 5, cx + 8, 12], fill=rgba("deep burgundy"), outline=rgba("void"))
                dr.rectangle([cx - 6, 9, cx + 6, 11], fill=rgba("antique gold"))
                dr.point((cx, 6), fill=rgba("twinkle gold"))
            im.save(ISO_DIR / f"v2_{iid}_{d_name}.png")
    print(f"Generated {len(hat_items) * 3} aligned 48x72 isometric hat overlays.")


def main():
    preview_tiles = []

    # 1. Player Female & Male (s, e, n) x 3 frames + live coat recolors
    for g, name in (("f", "female"), ("m", "male")):
        for d_name in ("s", "e", "n"):
            src = RAW_DIR / f"iso_{name}_{d_name}.jpg"
            # Flip east sprites horizontally so 'e' faces RIGHT (our generated e sprites faced left)
            cropped = chroma_key_and_crop(src, flip_x=(d_name == "e"))
            base_no_shadow = place_on_canvas(cropped, target_h=CHAR_H, foot_y=FOOT_Y)
            frames = make_walk_frames(base_no_shadow, d_name)

            for fi, fr in enumerate(frames):
                fr.save(ISO_DIR / f"v2_player_{g}_{d_name}_{fi}.png")
                if fi == 0:
                    preview_tiles.append((f"{g}_{d_name}_base", fr))

            # Generate live coat recolor variants
            for ramp_name in COAT_RAMPS.keys():
                for fi, fr in enumerate(frames):
                    rc = recolor_coat(fr, ramp_name)
                    rc.save(ISO_DIR / f"v2_player_{g}_{ramp_name}_{d_name}_{fi}.png")
                    if g == "f" and d_name == "s" and fi == 0 and ramp_name == "crimson":
                        preview_tiles.append(("f_s_crimson", rc))

    print("Generated all illustrated 48x72 player walking sprites + live coat variants!")

    # 2. 4 Adult NPCs (vesper, marlowe, bram, nell)
    for npc_id, h_px in (("vesper", 68), ("marlowe", 71), ("bram", 72), ("nell", 69)):
        src = RAW_DIR / f"iso_{npc_id}.jpg"
        cropped = chroma_key_and_crop(src, flip_x=False)
        base_no_shadow = place_on_canvas(cropped, target_h=h_px, foot_y=FOOT_Y)
        final_npc = add_floor_shadow(base_no_shadow)
        final_npc.save(NPC_DIR / f"{npc_id}_s.png")
        preview_tiles.append((npc_id, final_npc))

    print("Generated all 4 illustrated 48x72 NPC sprites!")

    # 3. Aligned 48x72 hat overlays
    gen_v2_iso_hats()

    # 4. Save 4x zoomed contact sheet for visual inspection
    scale = 4
    cols = 6
    rows = (len(preview_tiles) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * SW * scale, rows * SH * scale), rgba("midnight violet"))
    for idx, (label, tile) in enumerate(preview_tiles):
        r, c = divmod(idx, cols)
        up = tile.resize((SW * scale, SH * scale), Image.Resampling.NEAREST)
        sheet.alpha_composite(up, (c * SW * scale, r * SH * scale))
    sheet.save(PREVIEW_DIR / "iso_sprites_contact_sheet.png")
    print(f"Saved preview contact sheet ({len(preview_tiles)} sprites).")

if __name__ == "__main__":
    main()
