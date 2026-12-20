"""High-craft #4+#5 layered portrait & #6 isometric sprite generator.
Strictly uses the locked 29-color v2 palette from palette.py.
"""
import math
from pathlib import Path
from PIL import Image, ImageDraw

from palette import RGB, ALLOWED, rgba
from catalog import (
    ITEMS, HAIR_STYLES, HAIR_COLORS, MAKEUP, TONES, BUILDS, HEIGHTS, RATIOS, TONE_COLORS
)

PW, PH = 120, 140
IW, IH = 32, 48

# Cloth dithering helpers (painterly #4+#5 no-outline fabric texture)
def dither_fill(im: Image.Image, mask_im: Image.Image, c_hi: str, c_mid: str, c_lo: str,
                c_rim: str = None, light_x: float = 0.72, light_y: float = 0.22,
                weave: bool = True):
    """Shade a silhouette mask with directional amber/violet lantern lighting + cloth weave."""
    w, h = im.size
    mpx = mask_im.load()
    px = im.load()
    # Find bounding box of mask
    xs = [x for y in range(h) for x in range(w) if mpx[x, y][3] > 0]
    ys = [y for y in range(h) for x in range(w) if mpx[x, y][3] > 0]
    if not xs:
        return
    x0, x1 = min(xs), max(xs)
    y0, y1 = min(ys), max(ys)
    bw = max(1, x1 - x0)
    bh = max(1, y1 - y0)

    r_hi, r_mid, r_lo = rgba(c_hi), rgba(c_mid), rgba(c_lo)
    r_rim = rgba(c_rim) if c_rim else r_hi

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if mpx[x, y][3] == 0:
                continue
            nx = (x - x0) / bw
            ny = (y - y0) / bh
            # Directional light from upper-right (lantern position)
            dist = math.hypot((nx - light_x) * 1.15, (ny - light_y) * 0.9)
            lit = 1.0 - dist
            # Subtle vertical folds/cylindrical shading
            cyl = 1.0 - abs(nx - 0.52) * 0.55
            val = lit * 0.65 + cyl * 0.35
            # Fabric weave Bayer-like micro-dither
            if weave:
                bayer = ((x & 1) * 2 + (y & 1)) * 0.045 - 0.06
                if (x + y) % 4 == 0:
                    bayer -= 0.03
                val += bayer
            # Check right/top edge for warm lantern rim light
            is_rim = False
            if c_rim and (x + 1 >= w or mpx[x + 1, y][3] == 0 or y - 1 < 0 or mpx[x, y - 1][3] == 0):
                if nx > 0.48 and ny < 0.78:
                    is_rim = True
            if is_rim:
                px[x, y] = r_rim
            elif val > 0.62:
                px[x, y] = r_hi
            elif val > 0.36:
                px[x, y] = r_mid
            else:
                px[x, y] = r_lo


def make_mask(w: int, h: int):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def put(im: Image.Image, x: int, y: int, c: str):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), rgba(c))


def body_metrics(gender: str, build: int, ratio: int):
    # Adult waist-up proportions on 120x140 canvas (head ~24x30, shoulders ~52-74)
    sh = 54 + build * 7 + (5 if gender == "m" else -2) + (ratio - 1) * 4
    hip = 50 + build * 6 + (-3 if gender == "m" else 5) - (ratio - 1) * 4
    waist = max(28, int((sh + hip) * 0.42) - (5 if gender == "f" else 1))
    jaw = 10 if gender == "m" else 8
    neck = 6 + build + (1 if gender == "m" else -1)
    return sh, waist, hip, jaw, neck


def draw_portrait_body(gender: str, build: int, ratio: int, tone: int) -> Image.Image:
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    main, mid, shadow = TONE_COLORS[tone]
    cx = 60
    sh, waist, hip, jaw, neck = body_metrics(gender, build, ratio)

    # 1. Under-shirt / adult torso base (y=68..139) with rounded shoulders
    m, d = make_mask(PW, PH)
    d.polygon([
        (cx - neck - 2, 68),
        (cx - sh // 2 + 4, 74),
        (cx - sh // 2, 84),
        (cx - sh // 2 - 2, 139),
        (cx + sh // 2 + 2, 139),
        (cx + sh // 2, 84),
        (cx + sh // 2 - 4, 74),
        (cx + neck + 2, 68),
    ], fill=(255, 255, 255, 255))
    dither_fill(im, m, "warm_cream", "cream_shade", "warm_shadow", c_rim="lantern")

    # 2. Neck & collarbones (adult proportions, tall graceful neck)
    m, d = make_mask(PW, PH)
    d.polygon([
        (cx - neck, 52),
        (cx + neck, 52),
        (cx + neck + 4, 74),
        (cx, 78),
        (cx - neck - 4, 74),
    ], fill=(255, 255, 255, 255))
    dither_fill(im, m, mid, shadow, "warm_shadow", light_x=0.75, light_y=0.3, weave=False)
    # Chin cast shadow on neck
    draw = ImageDraw.Draw(im)
    draw.ellipse((cx - neck, 55, cx + neck, 63), fill=rgba("warm_shadow"))

    # 3. Ears
    for side in (-1, 1):
        ex = cx + side * 14
        draw.ellipse((ex - 2, 36, ex + 2, 45), fill=rgba(mid if side > 0 else shadow))
        put(im, ex, 40, "warm_shadow")

    # 4. Sculpted adult head (oval cranium + jawline)
    m, d = make_mask(PW, PH)
    d.ellipse((cx - 14, 18, cx + 14, 48), fill=(255, 255, 255, 255))
    d.polygon([
        (cx - 13, 36),
        (cx + 13, 36),
        (cx + jaw, 50),
        (cx + 3, 56),
        (cx - 3, 56),
        (cx - jaw, 50),
    ], fill=(255, 255, 255, 255))
    dither_fill(im, m, main, mid, shadow, c_rim="glint" if tone == 0 else main,
                light_x=0.68, light_y=0.28, weave=True)

    # 5. Subtle adult facial features (melancholic, gentle, expressive — like 02-dialogue-menu-v2)
    # Brow ridge shadow
    for sx in (-1, 1):
        bx = cx + sx * 6
        # Soft sad/angled eyebrows
        if sx == -1:
            draw.line((bx - 4, 34, bx + 2, 32), fill=rgba("warm_shadow"))
        else:
            draw.line((bx - 2, 32, bx + 4, 34), fill=rgba("warm_shadow"))
        # Eye sockets (subtle violet-warm shadow)
        draw.rectangle((bx - 3, 36, bx + 2, 39), fill=rgba("plum_shadow"))
        # Eye whites & iris
        draw.rectangle((bx - 2, 37, bx + 1, 38), fill=rgba("moon"))
        put(im, bx, 37, "void")
        put(im, bx, 38, "midnight")
        # Tiny lantern glint in eye
        put(im, bx + 1, 37, "glint")
        # Lower eyelid
        draw.line((bx - 2, 40, bx + 1, 40), fill=rgba(shadow))

    # Nose bridge & tip
    draw.line((cx - 1, 36, cx - 1, 43), fill=rgba(shadow))
    put(im, cx, 43, mid)
    put(im, cx - 1, 44, "warm_shadow")
    put(im, cx + 1, 44, "warm_shadow")

    # Gentle melancholic mouth
    draw.line((cx - 4, 49, cx + 4, 49), fill=rgba("burgundy"))
    put(im, cx - 5, 50, "warm_shadow")
    put(im, cx + 5, 50, "warm_shadow")
    draw.line((cx - 2, 50, cx + 2, 50), fill=rgba("crimson" if gender == "f" else "cream_shade"))
    # Cheekbone & chin highlight
    put(im, cx + 6, 43, main)
    put(im, cx, 53, main)

    return im


def draw_portrait_hair(style: int, color: str):
    """Returns (back_img, front_img) so hair naturally frames face and drapes behind shoulders."""
    back = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    front = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    cx = 60

    # Pick highlight & shadow ramps in the locked palette
    ramps = {
        "midnight": ("night", "midnight", "void"),
        "bruised": ("plum", "bruised", "deep"),
        "burgundy": ("crimson", "burgundy", "burgundy_shadow"),
        "gold": ("twinkle", "gold", "brass"),
        "mist": ("mist", "pale", "twilight"),
        "rust": ("burnt", "rust", "burgundy"),
    }
    hi, mid, lo = ramps.get(color, ("plum", "deep", "midnight"))

    mb, db = make_mask(PW, PH)
    mf, df = make_mask(PW, PH)

    # Crown base on front
    df.ellipse((cx - 16, 14, cx + 16, 34), fill=(255, 255, 255, 255))

    if style == 0:  # Side part (classic adult clown sweeps, like 02-dialogue-menu-v2)
        db.ellipse((cx - 19, 20, cx + 19, 54), fill=(255, 255, 255, 255))
        df.polygon([(cx - 16, 22), (cx - 10, 15), (cx + 15, 18), (cx + 17, 36), (cx + 12, 34), (cx + 8, 25), (cx - 8, 24), (cx - 14, 34)], fill=(255, 255, 255, 255))
    elif style == 1:  # Long waves
        db.polygon([(cx - 22, 24), (cx + 22, 24), (cx + 26, 98), (cx + 16, 108), (cx - 16, 108), (cx - 26, 98)], fill=(255, 255, 255, 255))
        df.polygon([(cx - 17, 22), (cx - 11, 22), (cx - 14, 72), (cx - 22, 68)], fill=(255, 255, 255, 255))
        df.polygon([(cx + 11, 22), (cx + 17, 22), (cx + 22, 68), (cx + 14, 72)], fill=(255, 255, 255, 255))
        df.ellipse((cx - 15, 14, cx + 15, 28), fill=(255, 255, 255, 255))
    elif style == 2:  # Low bun
        db.ellipse((cx - 18, 22, cx + 18, 52), fill=(255, 255, 255, 255))
        db.ellipse((cx - 12, 46, cx + 12, 66), fill=(255, 255, 255, 255))
        df.polygon([(cx - 16, 24), (cx, 15), (cx + 16, 24), (cx + 14, 34), (cx + 6, 24), (cx - 6, 24), (cx - 14, 34)], fill=(255, 255, 255, 255))
    elif style == 3:  # Cropped
        db.ellipse((cx - 16, 17, cx + 16, 42), fill=(255, 255, 255, 255))
        df.polygon([(cx - 15, 25), (cx - 12, 16), (cx + 12, 16), (cx + 15, 25), (cx + 10, 23), (cx - 10, 23)], fill=(255, 255, 255, 255))
    elif style == 4:  # Jaw bob
        db.polygon([(cx - 20, 22), (cx + 20, 22), (cx + 22, 60), (cx + 14, 62), (cx - 14, 62), (cx - 22, 60)], fill=(255, 255, 255, 255))
        df.polygon([(cx - 17, 22), (cx - 11, 24), (cx - 13, 56), (cx - 20, 54)], fill=(255, 255, 255, 255))
        df.polygon([(cx + 11, 24), (cx + 17, 22), (cx + 20, 54), (cx + 13, 56)], fill=(255, 255, 255, 255))
        df.rectangle((cx - 14, 17, cx + 14, 26), fill=(255, 255, 255, 255))
    elif style == 5:  # Curtain hair
        db.polygon([(cx - 20, 24), (cx + 20, 24), (cx + 23, 82), (cx - 23, 82)], fill=(255, 255, 255, 255))
        df.polygon([(cx - 16, 18), (cx - 2, 16), (cx - 8, 36), (cx - 16, 48)], fill=(255, 255, 255, 255))
        df.polygon([(cx + 2, 16), (cx + 16, 18), (cx + 16, 48), (cx + 8, 36)], fill=(255, 255, 255, 255))
    elif style == 6:  # Swept up
        db.ellipse((cx - 17, 10, cx + 17, 46), fill=(255, 255, 255, 255))
        df.ellipse((cx - 14, 9, cx + 14, 26), fill=(255, 255, 255, 255))
    else:  # Low twists
        db.ellipse((cx - 18, 22, cx + 18, 50), fill=(255, 255, 255, 255))
        for sx in (-1, 1):
            db.polygon([(cx + sx * 12, 42), (cx + sx * 21, 42), (cx + sx * 22, 92), (cx + sx * 13, 92)], fill=(255, 255, 255, 255))
        df.polygon([(cx - 16, 20), (cx, 15), (cx + 16, 20), (cx + 14, 30), (cx, 24), (cx - 14, 30)], fill=(255, 255, 255, 255))

    # Erase face oval from front hair so bangs sit over forehead, never over eyes
    df.ellipse((cx - 12, 26, cx + 12, 54), fill=(0, 0, 0, 0))

    dither_fill(back, mb, mid, lo, "void", light_x=0.72, light_y=0.25, weave=True)
    dither_fill(front, mf, hi, mid, lo, c_rim="amber" if color in ("rust", "gold", "burgundy") else hi,
                light_x=0.72, light_y=0.22, weave=True)
    return back, front


def draw_portrait_makeup(kind: int) -> Image.Image:
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 60
    # Classic soft red nose on most clown makeups
    if kind in (0, 1, 2, 5, 6, 7):
        d.ellipse((cx - 2, 41, cx + 2, 45), fill=rgba("nose"))
        put(im, cx + 1, 42, "amber")
    if kind == 0:  # Single tear (like 02-dialogue-menu-v2)
        d.polygon([(cx + 6, 40), (cx + 8, 44), (cx + 6, 47), (cx + 4, 44)], fill=rgba("tear"))
        put(im, cx + 6, 43, "mist")
    elif kind == 1:  # Twin tears
        for sx in (-1, 1):
            tx = cx + sx * 6
            d.polygon([(tx, 40), (tx + 2, 44), (tx, 46), (tx - 2, 44)], fill=rgba("tear"))
            put(im, tx, 43, "mist")
    elif kind == 2:  # Star & moon cheeks
        # Tiny gold star on left cheek
        d.line((cx - 9, 43, cx - 5, 43), fill=rgba("twinkle"))
        d.line((cx - 7, 41, cx - 7, 45), fill=rgba("twinkle"))
        put(im, cx - 7, 43, "glint")
        # Tiny crescent on right cheek
        d.arc((cx + 5, 41, cx + 10, 46), 40, 310, fill=rgba("gold"))
    elif kind == 3:  # Goth eyes
        for sx in (-1, 1):
            ex = cx + sx * 6
            d.polygon([(ex, 33), (ex + 3, 36), (ex, 43), (ex - 3, 36)], fill=rgba("midnight"))
            put(im, ex, 37, "moon")
            put(im, ex + 1, 37, "glint")
        d.line((cx - 4, 49, cx + 4, 49), fill=rgba("burgundy_shadow"))
    elif kind == 4:  # Subtle line
        for sx in (-1, 1):
            ex = cx + sx * 6
            d.line((ex, 34, ex, 43), fill=rgba("deep"))
            put(im, ex, 37, "moon")
            put(im, ex, 38, "void")
    elif kind == 5:  # Dramatic lips
        d.polygon([(cx - 6, 49), (cx - 2, 47), (cx, 48), (cx + 2, 47), (cx + 6, 49), (cx + 3, 52), (cx - 3, 52)], fill=rgba("crimson"))
        put(im, cx + 1, 49, "amber")
    elif kind == 6:  # Crescent tear
        d.arc((cx - 10, 40, cx - 5, 45), 50, 310, fill=rgba("twinkle"))
        d.line((cx + 7, 40, cx + 7, 45), fill=rgba("tear"))
        put(im, cx + 7, 44, "mist")
    elif kind == 7:  # Diamond eyes + gold tear
        for sx in (-1, 1):
            ex = cx + sx * 6
            d.polygon([(ex, 34), (ex + 3, 38), (ex, 42), (ex - 3, 38)], fill=rgba("deep"))
            put(im, ex, 38, "glint")
        d.line((cx + 8, 41, cx + 8, 46), fill=rgba("gold"))
        put(im, cx + 8, 46, "glint")
    return im


def draw_portrait_coat(item: dict, gender: str, build: int, ratio: int) -> Image.Image:
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    cx = 60
    sh, waist, hip, _j, neck = body_metrics(gender, build, ratio)
    main, shadow, trim, hi = item["colors"]
    shape = item["shape"]

    m, d = make_mask(PW, PH)
    if shape == "bolero":
        d.polygon([
            (cx - neck - 4, 68), (cx - sh // 2, 74), (cx - sh // 2 - 4, 106),
            (cx - 8, 102), (cx - 6, 72),
            (cx + 6, 72), (cx + 8, 102),
            (cx + sh // 2 + 4, 106), (cx + sh // 2, 74), (cx + neck + 4, 68)
        ], fill=(255, 255, 255, 255))
    elif shape == "cape":
        d.polygon([
            (cx - neck - 4, 68), (cx + neck + 4, 68),
            (cx + sh // 2 + 8, 86), (cx + sh // 2 + 10, 134),
            (cx - sh // 2 - 10, 134), (cx - sh // 2 - 8, 86)
        ], fill=(255, 255, 255, 255))
    elif shape == "vest":
        d.polygon([
            (cx - neck - 4, 70), (cx - sh // 2 + 6, 76), (cx - waist // 2 - 2, 128),
            (cx + waist // 2 + 2, 128), (cx + sh // 2 - 6, 76), (cx + neck + 4, 70)
        ], fill=(255, 255, 255, 255))
    elif shape == "wrap":
        d.polygon([
            (cx - neck - 4, 70), (cx - sh // 2 - 2, 78), (cx - hip // 2 - 4, 139),
            (cx + hip // 2 + 4, 139), (cx + sh // 2 + 2, 78), (cx + neck + 4, 70)
        ], fill=(255, 255, 255, 255))
    else:  # duster / jacket
        d.polygon([
            (cx - neck - 5, 68), (cx - sh // 2 - 2, 76), (cx - sh // 2 - 6, 139),
            (cx + sh // 2 + 6, 139), (cx + sh // 2 + 2, 76), (cx + neck + 5, 68)
        ], fill=(255, 255, 255, 255))

    dither_fill(im, m, hi if shape == "wrap" else main, main, shadow, c_rim=trim, weave=True)

    # Lapels, buttons, patches, and fabric seams (makes it look handcrafted!)
    dr = ImageDraw.Draw(im)
    if shape in ("duster", "jacket", "vest"):
        # Center placket
        dr.rectangle((cx - 4, 76, cx + 4, 139), fill=rgba(shadow))
        # Lapels
        dr.polygon([(cx - neck - 3, 70), (cx - 4, 96), (cx - 12, 86)], fill=rgba(trim))
        dr.polygon([(cx + neck + 3, 70), (cx + 4, 96), (cx + 12, 86)], fill=rgba(trim))
        # Buttons
        for i in range(4):
            by = 86 + i * 12
            dr.ellipse((cx - 2, by - 1, cx + 1, by + 2), fill=rgba(trim))
            put(im, cx, by, "glint")
    if shape == "cape":
        # Clasp & trim border
        dr.ellipse((cx - 3, 72, cx + 3, 78), fill=rgba(trim))
        put(im, cx, 74, "glint")
        dr.line((cx - sh // 2 - 8, 132, cx + sh // 2 + 8, 132), fill=rgba(trim))
    if "patch" in item["id"] or "harlequin" in item["id"]:
        # Stitched patchwork squares (like 02-dialogue-menu-v2)
        dr.rectangle((cx + sh // 2 - 14, 96, cx + sh // 2 - 3, 110), fill=rgba("crimson"))
        for sy in range(97, 110, 3):
            put(im, cx + sh // 2 - 15, sy, trim)
            put(im, cx + sh // 2 - 2, sy, trim)
        dr.rectangle((cx - sh // 2 + 4, 112, cx - sh // 2 + 14, 124), fill=rgba("plum"))
        for sy in range(113, 124, 3):
            put(im, cx - sh // 2 + 3, sy, trim)
    if "harlequin" in item["id"]:
        for row in range(3):
            dy = 90 + row * 14
            dr.polygon([(cx - 16, dy), (cx - 11, dy + 6), (cx - 16, dy + 12), (cx - 21, dy + 6)], fill=rgba("crimson"))
            dr.polygon([(cx + 16, dy), (cx + 21, dy + 6), (cx + 16, dy + 12), (cx + 11, dy + 6)], fill=rgba("crimson"))
    return im


def draw_portrait_bottom(item: dict, gender: str, build: int, ratio: int) -> Image.Image:
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    cx = 60
    sh, waist, hip, _j, _n = body_metrics(gender, build, ratio)
    main, shadow, trim, hi = item["colors"]
    shape = item["shape"]
    m, d = make_mask(PW, PH)
    if shape == "dress":
        d.polygon([(cx - sh // 2 + 2, 76), (cx + sh // 2 - 2, 76), (cx + hip // 2 + 10, 139), (cx - hip // 2 - 10, 139)], fill=(255, 255, 255, 255))
        dither_fill(im, m, main, shadow, "void", c_rim=trim, weave=True)
        # Starry dress twinkles
        for sx, sy in ((cx - 16, 100), (cx + 14, 112), (cx - 6, 124), (cx + 20, 130), (cx - 22, 132)):
            put(im, sx, sy, hi)
            put(im, sx + 1, sy, trim)
    elif shape == "sash":
        d.rectangle((cx - waist // 2 - 4, 116, cx + waist // 2 + 4, 126), fill=(255, 255, 255, 255))
        dither_fill(im, m, hi, main, shadow, weave=True)
    else:
        d.polygon([(cx - waist // 2 - 4, 120), (cx + waist // 2 + 4, 120), (cx + hip // 2 + 6, 139), (cx - hip // 2 - 6, 139)], fill=(255, 255, 255, 255))
        dither_fill(im, m, main, shadow, "midnight", c_rim=trim, weave=True)
        if shape == "trousers":
            dr = ImageDraw.Draw(im)
            dr.line((cx - 8, 122, cx - 8, 139), fill=rgba(trim))
            dr.line((cx + 8, 122, cx + 8, 139), fill=rgba(trim))
    return im


def draw_portrait_acc(item: dict) -> Image.Image:
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    if item is None:
        return im
    cx = 60
    main, shadow, trim, hi = item["colors"]
    shape = item["shape"]
    dr = ImageDraw.Draw(im)

    if shape == "ruff":
        # Lush pleated Victorian clown ruff (inspired directly by 02-dialogue-menu-v2!)
        m, d = make_mask(PW, PH)
        d.ellipse((cx - 26, 58, cx + 26, 82), fill=(255, 255, 255, 255))
        dither_fill(im, m, main, shadow, trim, c_rim="glint", weave=True)
        # Pleat ridges radiating outward
        for ang in range(0, 360, 24):
            rad = math.radians(ang)
            x1 = int(cx + math.cos(rad) * 10)
            y1 = int(68 + math.sin(rad) * 5)
            x2 = int(cx + math.cos(rad) * 25)
            y2 = int(70 + math.sin(rad) * 11)
            dr.line((x1, y1, x2, y2), fill=rgba("warm_shadow"))
            dr.line((x1 + 1, y1, x2 + 1, y2), fill=rgba(hi))
        # Neck inner shadow
        dr.ellipse((cx - 9, 58, cx + 9, 66), fill=rgba("warm_shadow"))
    elif shape == "scarf":
        m, d = make_mask(PW, PH)
        d.polygon([(cx - 20, 62), (cx + 20, 62), (cx + 16, 78), (cx - 18, 78)], fill=(255, 255, 255, 255))
        d.polygon([(cx + 4, 72), (cx + 16, 72), (cx + 18, 118), (cx + 6, 116)], fill=(255, 255, 255, 255))
        dither_fill(im, m, hi, main, shadow, c_rim=trim, weave=True)
        for yy in range(82, 114, 7):
            dr.line((cx + 7, yy, cx + 16, yy), fill=rgba(trim))
    elif shape == "brooch":
        dr.ellipse((cx - 5, 72, cx + 5, 82), fill=rgba(main))
        dr.ellipse((cx - 3, 74, cx + 3, 80), fill=rgba("midnight"))
        dr.arc((cx - 4, 73, cx + 4, 81), 40, 300, fill=rgba(hi))
        put(im, cx - 2, 75, "glint")
    elif shape == "choker":
        dr.rectangle((cx - 11, 61, cx + 11, 66), fill=rgba(main))
        dr.ellipse((cx - 3, 63, cx + 3, 69), fill=rgba(trim))
        put(im, cx, 65, "glint")
    elif shape == "gloves":
        # Decorative moon-button cuffs visible on lower sleeves
        for sx in (-1, 1):
            gx = cx + sx * 24
            dr.rectangle((gx - 5, 126, gx + 5, 138), fill=rgba(main))
            put(im, gx, 130, trim)
            put(im, gx, 134, trim)
    elif shape == "boa":
        m, d = make_mask(PW, PH)
        for x in range(cx - 28, cx + 29, 6):
            d.ellipse((x - 6, 62 + (x % 3), x + 6, 78 + (x % 3)), fill=(255, 255, 255, 255))
        dither_fill(im, m, hi, main, shadow, c_rim="glint", weave=True)
    return im


def draw_portrait_hat(item: dict) -> Image.Image:
    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    if item is None:
        return im
    cx = 60
    main, shadow, trim, hi = item["colors"]
    shape = item["shape"]
    m, d = make_mask(PW, PH)
    dr = ImageDraw.Draw(im)

    if shape == "crescent":
        # Iconic Crescent Clown Hat: twin plush violet-moon horns + glowing brass crescent emblem
        d.polygon([(cx - 17, 24), (cx - 12, 3), (cx - 2, 20)], fill=(255, 255, 255, 255))
        d.polygon([(cx + 17, 24), (cx + 12, 3), (cx + 2, 20)], fill=(255, 255, 255, 255))
        d.ellipse((cx - 18, 16, cx + 18, 28), fill=(255, 255, 255, 255))
        dither_fill(im, m, main, shadow, "plum", c_rim="glint", weave=True)
        # Brass crescent emblem front & center
        dr.ellipse((cx - 6, 13, cx + 6, 25), fill=rgba("twinkle"))
        dr.ellipse((cx - 3, 13, cx + 7, 23), fill=rgba("midnight"))
        put(im, cx - 12, 5, "glint")
        put(im, cx + 12, 5, "glint")
    elif shape == "nightcap":
        d.polygon([(cx - 17, 24), (cx + 16, 24), (cx + 10, 10), (cx - 10, 5), (cx - 24, 14)], fill=(255, 255, 255, 255))
        dither_fill(im, m, hi, main, shadow, c_rim="glint", weave=True)
        dr.ellipse((cx - 26, 12, cx - 20, 18), fill=rgba(trim))
    elif shape == "pin":
        dr.ellipse((cx - 16, 20, cx - 8, 28), fill=rgba(main))
        dr.ellipse((cx - 14, 21, cx - 8, 27), fill=rgba("midnight"))
        put(im, cx - 15, 22, "glint")
    elif shape == "ribbon":
        d.polygon([(cx - 12, 16), (cx + 12, 16), (cx + 18, 32), (cx + 10, 34), (cx, 22), (cx - 10, 34), (cx - 18, 32)], fill=(255, 255, 255, 255))
        dither_fill(im, m, hi, main, shadow, weave=True)
    elif shape == "tophat":
        d.rectangle((cx - 12, 3, cx + 12, 22), fill=(255, 255, 255, 255))
        d.ellipse((cx - 20, 18, cx + 20, 26), fill=(255, 255, 255, 255))
        dither_fill(im, m, "night", main, "void", c_rim=trim, weave=True)
        dr.rectangle((cx - 12, 16, cx + 12, 19), fill=rgba(trim))
        # Tiny tucked ticket stub
        dr.rectangle((cx + 5, 11, cx + 9, 17), fill=rgba("lantern"))
    elif shape == "veil":
        d.ellipse((cx - 15, 14, cx + 15, 24), fill=(255, 255, 255, 255))
        dither_fill(im, m, "plum", main, "void", weave=True)
        # Sheer lace veil dither over upper face
        for y in range(24, 42, 2):
            for x in range(cx - 15 + (y % 2), cx + 16, 2):
                put(im, x, y, "midnight")
    elif shape == "hood":
        d.polygon([(cx - 20, 44), (cx - 18, 14), (cx, 6), (cx + 18, 14), (cx + 20, 44),
                   (cx + 13, 38), (cx + 11, 18), (cx, 13), (cx - 11, 18), (cx - 13, 38)], fill=(255, 255, 255, 255))
        dither_fill(im, m, hi, main, shadow, c_rim="glint", weave=True)
    return im


# --- Isometric sprites (32x48, tall adult clown proportions, #6 style) ---

def draw_iso_character(look: dict, equipped: dict, direction: str, frame: int) -> Image.Image:
    im = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = 16
    g = look.get("gender", "female")
    build = int(look.get("build", 1))
    height = int(look.get("height", 1))
    tone = int(look.get("tone", 0))
    hair_style = int(look.get("hair", 0))
    hair_col_idx = int(look.get("hair_color", 0))
    makeup = int(look.get("makeup", 0))

    main_t, mid_t, sh_t = TONE_COLORS[tone]
    hair_col = HAIR_COLORS[hair_col_idx][1]

    # Adult tall silhouette: total height 36..42px, head 7x7px (~1:6 ratio)
    head_y = {0: 10, 1: 7, 2: 4}[height]
    torso_y = head_y + 8
    hip_y = torso_y + 13
    foot_y = 45

    sh_w = 5 + build + (1 if g == "male" else 0)
    step = 2 if frame == 1 else (-2 if frame == 2 else 0)

    # Soft ground shadow
    d.ellipse((cx - 7, foot_y - 2, cx + 7, foot_y + 2), fill=rgba("void"))

    # Legs / bottoms
    bot = next((i for i in ITEMS if i["id"] == equipped.get("bottom")), ITEMS[9])
    b_main, b_sh, b_trim, _ = bot["colors"]
    if bot["shape"] in ("dress", "skirt"):
        d.polygon([(cx - sh_w + 1, hip_y - 2), (cx + sh_w - 1, hip_y - 2),
                   (cx + sh_w + 2, foot_y - 4), (cx - sh_w - 2, foot_y - 4)], fill=rgba(b_main))
        d.line((cx - sh_w, foot_y - 5, cx + sh_w, foot_y - 5), fill=rgba(b_trim))
    else:
        d.rectangle((cx - 4, hip_y, cx - 1, foot_y - 2 + (step // 2)), fill=rgba(b_main))
        d.rectangle((cx + 1, hip_y, cx + 4, foot_y - 2 - (step // 2)), fill=rgba(b_sh))

    # Clown shoes (grounded, adult)
    d.rectangle((cx - 5, foot_y - 3 + (step // 2), cx - 1, foot_y), fill=rgba("burgundy_shadow"))
    d.rectangle((cx + 1, foot_y - 3 - (step // 2), cx + 5, foot_y), fill=rgba("warm_shadow"))
    put(im, cx - 4, foot_y - 2 + (step // 2), "gold")
    put(im, cx + 4, foot_y - 2 - (step // 2), "gold")

    # Coat / torso
    coat = next((i for i in ITEMS if i["id"] == equipped.get("coat")), ITEMS[0])
    c_main, c_sh, c_trim, _ = coat["colors"]
    d.polygon([
        (cx - sh_w, torso_y + 1), (cx + sh_w, torso_y + 1),
        (cx + sh_w + 1, hip_y + 4), (cx - sh_w - 1, hip_y + 4)
    ], fill=rgba(c_main))
    # Left shadow, right warm highlight
    d.rectangle((cx - sh_w, torso_y + 2, cx - sh_w + 2, hip_y + 3), fill=rgba(c_sh))
    d.line((cx + sh_w, torso_y + 2, cx + sh_w, hip_y + 3), fill=rgba(c_trim))
    if direction != "n":
        put(im, cx, torso_y + 4, c_trim)
        put(im, cx, torso_y + 8, c_trim)

    # Accessory (ruff/scarf)
    acc = next((i for i in ITEMS if i["id"] == equipped.get("accessory")), None)
    if acc:
        d.ellipse((cx - 5, torso_y - 1, cx + 5, torso_y + 3), fill=rgba(acc["colors"][0]))
        put(im, cx + 2, torso_y, acc["colors"][3])

    # Head
    hx = cx + (1 if direction == "e" else 0)
    d.ellipse((hx - 4, head_y, hx + 4, head_y + 7), fill=rgba(main_t))
    d.rectangle((hx - 4, head_y + 1, hx - 2, head_y + 6), fill=rgba(mid_t))
    if direction == "s":
        put(im, hx - 2, head_y + 3, "void")
        put(im, hx + 2, head_y + 3, "void")
        if makeup in (0, 1, 2, 5, 6, 7):
            put(im, hx, head_y + 4, "nose")
        if makeup in (0, 1, 6):
            put(im, hx + 2, head_y + 5, "tear")
    elif direction == "e":
        put(im, hx + 2, head_y + 3, "void")
        if makeup in (0, 1, 2, 5, 6, 7):
            put(im, hx + 4, head_y + 4, "nose")

    # Hair
    d.ellipse((hx - 5, head_y - 1, hx + 5, head_y + 3), fill=rgba(hair_col))
    if direction == "n" or hair_style in (1, 4, 5, 7):
        d.rectangle((hx - 5, head_y + 1, hx - 3, head_y + 9), fill=rgba(hair_col))
        d.rectangle((hx + 3, head_y + 1, hx + 5, head_y + 9), fill=rgba(hair_col))
    if direction == "n":
        d.rectangle((hx - 4, head_y + 1, hx + 4, head_y + 7), fill=rgba(hair_col))

    # Hat
    hat = next((i for i in ITEMS if i["id"] == equipped.get("hat")), None)
    if hat:
        hm, hs, ht, hh = hat["colors"]
        if hat["shape"] == "crescent":
            d.polygon([(hx - 5, head_y), (hx - 3, head_y - 5), (hx - 1, head_y)], fill=rgba(hm))
            d.polygon([(hx + 5, head_y), (hx + 3, head_y - 5), (hx + 1, head_y)], fill=rgba(hm))
            put(im, hx, head_y - 1, "twinkle")
        elif hat["shape"] == "tophat":
            d.rectangle((hx - 3, head_y - 5, hx + 3, head_y), fill=rgba(hm))
            d.line((hx - 5, head_y, hx + 5, head_y), fill=rgba(ht))
        else:
            d.ellipse((hx - 5, head_y - 3, hx + 5, head_y + 1), fill=rgba(hm))
            put(im, hx + 1, head_y - 2, hh)

    return im


def composite_portrait(look: dict, equipped: dict) -> Image.Image:
    g = "f" if look["gender"] == "female" else "m"
    b, r, t = int(look["build"]), int(look["ratio"]), int(look["tone"])
    hc = HAIR_COLORS[int(look["hair_color"])][1]
    hb, hf = draw_portrait_hair(int(look["hair"]), hc)

    im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    im.alpha_composite(hb)
    im.alpha_composite(draw_portrait_body(g, b, r, t))
    if equipped.get("bottom"):
        bot = next(i for i in ITEMS if i["id"] == equipped["bottom"])
        im.alpha_composite(draw_portrait_bottom(bot, g, b, r))
    if equipped.get("coat"):
        coat = next(i for i in ITEMS if i["id"] == equipped["coat"])
        im.alpha_composite(draw_portrait_coat(coat, g, b, r))
    if equipped.get("accessory"):
        acc = next(i for i in ITEMS if i["id"] == equipped["accessory"])
        im.alpha_composite(draw_portrait_acc(acc))
    im.alpha_composite(draw_portrait_makeup(int(look["makeup"])))
    im.alpha_composite(hf)
    if equipped.get("hat"):
        hat = next(i for i in ITEMS if i["id"] == equipped["hat"])
        im.alpha_composite(draw_portrait_hat(hat))
    return im


NPCS = [
    dict(
        id="marlowe", name="Marlowe", role="Lantern Keeper",
        blurb="Tall adult keeper with lantern soot on his cuffs and a low, dry laugh.",
        look=dict(gender="male", build=2, height=2, ratio=2, tone=1, hair=0, hair_color=0, makeup=3),
        equipped=dict(coat="coat_ringmaster", bottom="bot_stripes", hat="hat_tophat", accessory="acc_scarf"),
    ),
    dict(
        id="vesper", name="Vesper", role="Ticket Cutter",
        blurb="Silver-streaked adult pierrot who still punches tickets for empty trains.",
        look=dict(gender="female", build=1, height=1, ratio=1, tone=0, hair=4, hair_color=4, makeup=0),
        equipped=dict(coat="coat_opera", bottom="bot_rust_skirt", hat="hat_ribbon", accessory="acc_ruff"),
    ),
    dict(
        id="bram", name="Bram", role="Quiet Mender",
        blurb="Broad-shouldered retired strongman who fixes busted circus crates.",
        look=dict(gender="male", build=2, height=2, ratio=2, tone=1, hair=3, hair_color=5, makeup=4),
        equipped=dict(coat="coat_waistcoat", bottom="bot_stripes", hat="", accessory="acc_gloves"),
    ),
    dict(
        id="nell", name="Nell", role="Circus Tailor",
        blurb="Sharp-eyed midway tailor who stitches moonlight velvet and gold buttons.",
        look=dict(gender="female", build=1, height=1, ratio=0, tone=2, hair=2, hair_color=2, makeup=5),
        equipped=dict(coat="coat_silk", bottom="bot_starry", hat="hat_pin", accessory="acc_choker"),
    ),
]


def draw_item_icon(item: dict) -> Image.Image:
    im = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    main, shadow, trim, hi = item["colors"]
    slot = item["slot"]
    if slot == "coat":
        d.polygon([(4, 2), (12, 2), (14, 14), (2, 14)], fill=rgba(main))
        d.rectangle((7, 3, 8, 14), fill=rgba(shadow))
        put(im, 7, 5, trim); put(im, 7, 8, trim); put(im, 7, 11, trim)
    elif slot == "bottom":
        if item["shape"] in ("dress", "skirt"):
            d.polygon([(5, 3), (11, 3), (14, 14), (2, 14)], fill=rgba(main))
            d.line((3, 13, 13, 13), fill=rgba(trim))
        else:
            d.rectangle((4, 3, 7, 14), fill=rgba(main))
            d.rectangle((9, 3, 12, 14), fill=rgba(shadow))
            d.line((4, 3, 12, 3), fill=rgba(trim))
    elif slot == "hat":
        if item["shape"] == "crescent":
            d.polygon([(2, 12), (5, 2), (8, 10)], fill=rgba(main))
            d.polygon([(14, 12), (11, 2), (8, 10)], fill=rgba(main))
            d.ellipse((6, 7, 10, 11), fill=rgba("twinkle"))
            d.ellipse((7, 7, 10, 10), fill=rgba("midnight"))
        else:
            d.ellipse((2, 9, 14, 13), fill=rgba(shadow))
            d.rectangle((4, 4, 12, 10), fill=rgba(main))
            d.line((4, 9, 12, 9), fill=rgba(trim))
    else:
        d.ellipse((3, 4, 13, 12), fill=rgba(main))
        d.ellipse((6, 6, 10, 10), fill=rgba(trim))
        put(im, 5, 5, hi)
    return im


def generate_all(assets: Path):
    pdir = assets / "portrait"
    idir = assets / "iso"
    ndir = assets / "npc"
    icondir = assets / "ui" / "icons"
    for d in (pdir, idir, ndir, icondir):
        d.mkdir(parents=True, exist_ok=True)

    # 1. Portrait layers (compact, fast, complete!)
    for g in ("f", "m"):
        for b in range(3):
            for r in range(3):
                for t in range(3):
                    draw_portrait_body(g, b, r, t).save(pdir / f"body_{g}_b{b}_r{r}_t{t}.png")
    for s in range(len(HAIR_STYLES)):
        for ci, (_, cname) in enumerate(HAIR_COLORS):
            hb, hf = draw_portrait_hair(s, cname)
            hb.save(pdir / f"hair_back_{s}_{ci}.png")
            hf.save(pdir / f"hair_front_{s}_{ci}.png")
    for mk in range(len(MAKEUP)):
        draw_portrait_makeup(mk).save(pdir / f"makeup_{mk}.png")

    for item in ITEMS:
        iid = item["id"]
        slot = item["slot"]
        draw_item_icon(item).save(icondir / f"{iid}.png")
        if slot == "coat":
            for g in ("f", "m"):
                for b in range(3):
                    draw_portrait_coat(item, g, b, 1).save(pdir / f"{iid}_{g}_b{b}.png")
        elif slot == "bottom":
            for g in ("f", "m"):
                for b in range(3):
                    draw_portrait_bottom(item, g, b, 1).save(pdir / f"{iid}_{g}_b{b}.png")
        elif slot == "hat":
            draw_portrait_hat(item).save(pdir / f"{iid}.png")
        elif slot == "accessory":
            draw_portrait_acc(item).save(pdir / f"{iid}.png")

    # 2. Bake NPCs (portraits + iso)
    for spec in NPCS:
        composite_portrait(spec["look"], spec["equipped"]).save(ndir / f"{spec['id']}_portrait.png")
        for d_name in ("s", "e", "n"):
            draw_iso_character(spec["look"], spec["equipped"], d_name, 0).save(ndir / f"{spec['id']}_{d_name}.png")

    # 3. Bake modular player iso layers (body by g/b/h/t + clothes by item id) for crisp runtime layering
    # Actually even cleaner: bake body+hair+clothes iso layers separately OR keep base presets:
    # Let's bake modular iso layers so every customization & outfit change reflects immediately in world!
    for g in ("f", "m"):
        for b in range(3):
            for h in range(3):
                for t in range(3):
                    for d_name in ("s", "e", "n"):
                        for fr in (0, 1, 2):
                            # Base body + neutral trousers/shirt, then overlay coat/hat/hair in Godot!
                            # Even better: draw pure body+legs+head layer so coat/hat/hair overlay cleanly
                            im = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
                            dr = ImageDraw.Draw(im)
                            cx = 16
                            main_t, mid_t, _ = TONE_COLORS[t]
                            head_y = {0: 10, 1: 7, 2: 4}[h]
                            torso_y = head_y + 8
                            hip_y = torso_y + 13
                            foot_y = 45
                            sh_w = 5 + b + (1 if g == "m" else 0)
                            step = 2 if fr == 1 else (-2 if fr == 2 else 0)
                            dr.ellipse((cx - 7, foot_y - 2, cx + 7, foot_y + 2), fill=rgba("void"))
                            dr.rectangle((cx - 4, hip_y, cx - 1, foot_y - 2 + (step // 2)), fill=rgba("deep"))
                            dr.rectangle((cx + 1, hip_y, cx + 4, foot_y - 2 - (step // 2)), fill=rgba("midnight"))
                            dr.rectangle((cx - 5, foot_y - 3 + (step // 2), cx - 1, foot_y), fill=rgba("burgundy_shadow"))
                            dr.rectangle((cx + 1, foot_y - 3 - (step // 2), cx + 5, foot_y), fill=rgba("warm_shadow"))
                            dr.rectangle((cx - sh_w, torso_y + 1, cx + sh_w, hip_y + 2), fill=rgba("warm_cream"))
                            hx = cx + (1 if d_name == "e" else 0)
                            dr.ellipse((hx - 4, head_y, hx + 4, head_y + 7), fill=rgba(main_t))
                            dr.rectangle((hx - 4, head_y + 1, hx - 2, head_y + 6), fill=rgba(mid_t))
                            if d_name == "s":
                                put(im, hx - 2, head_y + 3, "void"); put(im, hx + 2, head_y + 3, "void")
                                put(im, hx, head_y + 4, "nose")
                            elif d_name == "e":
                                put(im, hx + 2, head_y + 3, "void"); put(im, hx + 4, head_y + 4, "nose")
                            im.save(idir / f"body_{g}_b{b}_h{h}_t{t}_{d_name}_{fr}.png")

    # Coat + bottom iso overlays (at medium height; Godot offsets Y by height delta)
    for item in ITEMS:
        iid = item["id"]
        slot = item["slot"]
        main, shadow, trim, hi = item["colors"]
        for d_name in ("s", "e", "n"):
            im = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
            dr = ImageDraw.Draw(im)
            cx = 16
            hx = cx + (1 if d_name == "e" else 0)
            if slot == "coat":
                dr.polygon([(cx - 6, 16), (cx + 6, 16), (cx + 7, 32), (cx - 7, 32)], fill=rgba(main))
                dr.rectangle((cx - 6, 17, cx - 4, 31), fill=rgba(shadow))
                dr.line((cx + 6, 17, cx + 6, 31), fill=rgba(trim))
                if d_name != "n":
                    put(im, cx, 19, trim); put(im, cx, 23, trim)
                im.save(idir / f"{iid}_{d_name}.png")
            elif slot == "bottom":
                if item["shape"] in ("dress", "skirt"):
                    dr.polygon([(cx - 5, 27), (cx + 5, 27), (cx + 7, 41), (cx - 7, 41)], fill=rgba(main))
                    dr.line((cx - 6, 40, cx + 6, 40), fill=rgba(trim))
                else:
                    dr.rectangle((cx - 4, 28, cx - 1, 41), fill=rgba(main))
                    dr.rectangle((cx + 1, 28, cx + 4, 41), fill=rgba(shadow))
                im.save(idir / f"{iid}_{d_name}.png")
            elif slot == "hat":
                if item["shape"] == "crescent":
                    dr.polygon([(hx - 5, 8), (hx - 3, 2), (hx - 1, 8)], fill=rgba(main))
                    dr.polygon([(hx + 5, 8), (hx + 3, 2), (hx + 1, 8)], fill=rgba(main))
                    put(im, hx, 6, "twinkle")
                elif item["shape"] == "tophat":
                    dr.rectangle((hx - 3, 2, hx + 3, 8), fill=rgba(main))
                    dr.line((hx - 5, 8, hx + 5, 8), fill=rgba(trim))
                else:
                    dr.ellipse((hx - 5, 5, hx + 5, 9), fill=rgba(main))
                    put(im, hx + 1, 6, hi)
                im.save(idir / f"{iid}_{d_name}.png")
            elif slot == "accessory":
                dr.ellipse((cx - 5, 14, cx + 5, 18), fill=rgba(main))
                put(im, cx + 2, 15, hi)
                im.save(idir / f"{iid}_{d_name}.png")

    # Hair iso overlays (6 colors x 2 lengths: short/long)
    for ci, (_, cname) in enumerate(HAIR_COLORS):
        for long_flag in (0, 1):
            for d_name in ("s", "e", "n"):
                im = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
                dr = ImageDraw.Draw(im)
                hx = 16 + (1 if d_name == "e" else 0)
                dr.ellipse((hx - 5, 6, hx + 5, 10), fill=rgba(cname))
                if long_flag or d_name == "n":
                    dr.rectangle((hx - 5, 8, hx - 3, 17 if long_flag else 13), fill=rgba(cname))
                    dr.rectangle((hx + 3, 8, hx + 5, 17 if long_flag else 13), fill=rgba(cname))
                if d_name == "n":
                    dr.rectangle((hx - 4, 8, hx + 4, 15), fill=rgba(cname))
                im.save(idir / f"hair_{ci}_{long_flag}_{d_name}.png")

    # Save a preview sheet for visual inspection
    row = Image.new("RGBA", (PW * 4, PH + 60), rgba("midnight"))
    for idx, spec in enumerate(NPCS):
        p = composite_portrait(spec["look"], spec["equipped"])
        row.alpha_composite(p, (idx * PW, 0))
        iso = draw_iso_character(spec["look"], spec["equipped"], "s", 0)
        row.alpha_composite(iso, (idx * PW + 44, PH + 6))
    big = row.resize((row.width * 2, row.height * 2), Image.NEAREST)
    big.save("/tmp/sad_chars_v2.png")
    print("Generated all character portraits, iso sprites, NPCs, and icons!")

if __name__ == "__main__":
    generate_all(Path("/workspace/projects/sad-clown/game/assets"))
