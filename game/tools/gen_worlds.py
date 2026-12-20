"""Generate isometric environments, decor overlays, props, UI icons, apple-touch-icon,
and export data/catalog.json + data/encounters.json.
Strictly uses the locked 29-color v2 palette from palette.py.
"""
import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

from palette import RGB, HEX, rgba
from catalog import (
    ITEMS, DECOR, HAIR_STYLES, HAIR_COLORS, MAKEUP, TONES, BUILDS, HEIGHTS, RATIOS
)
from gen_characters import NPCS

W, H = 216, 384


def put(im: Image.Image, x: int, y: int, c: str):
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), rgba(c))


def draw_starfield(im: Image.Image, x0: int, y0: int, x1: int, y1: int, seed: int = 7):
    rng = random.Random(seed)
    for _ in range(32):
        sx = rng.randint(x0, x1)
        sy = rng.randint(y0, y1)
        c = rng.choice(["pale", "mist", "twinkle", "glint", "gold"])
        put(im, sx, sy, c)


def draw_crescent(im: Image.Image, cx: int, cy: int, r: int, col: str = "twinkle", bg: str = "midnight"):
    d = ImageDraw.Draw(im)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=rgba(col))
    d.ellipse((cx - r + int(r * 0.55), cy - r - int(r * 0.15),
               cx + r + int(r * 0.55), cy + r - int(r * 0.15)), fill=rgba(bg))


def draw_iso_floor(im: Image.Image, cx: int, cy: int, rx: int, ry: int,
                   c_base: str = "deep", c_plank: str = "night", c_seam: str = "void",
                   c_warm: str = "warm_shadow", dusty: bool = False):
    """Draw an isometric diamond floor with wooden planks and subtle dithering."""
    d = ImageDraw.Draw(im)
    pts = [(cx, cy - ry), (cx + rx, cy), (cx, cy + ry), (cx - rx, cy)]
    d.polygon(pts, fill=rgba(c_base))

    # Fill wooden floorboards aligned along the SE-NW isometric axis
    px = im.load()
    for y in range(max(0, cy - ry), min(im.height, cy + ry + 1)):
        for x in range(max(0, cx - rx), min(im.width, cx + rx + 1)):
            # Inside diamond test
            dx = abs(x - cx) / max(1, rx)
            dy = abs(y - cy) / max(1, ry)
            if dx + dy > 1.0:
                continue
            # Isometric plank coordinate
            u = (x - cx) + (y - cy) * 2
            v = (x - cx) - (y - cy) * 2
            plank_idx = u // 14
            if u % 14 == 0:
                px[x, y] = rgba(c_seam)
            elif (v + plank_idx * 37) % 44 == 0:
                px[x, y] = rgba(c_seam)
            else:
                # Warm lantern spill near center-top
                dist_l = math.hypot((x - cx) * 0.8, (y - (cy - 18)) * 1.1)
                if dist_l < 44 and not dusty and ((x + y) % 3 != 0):
                    px[x, y] = rgba(c_warm if dist_l < 26 else c_plank)
                elif dusty and ((x * 7 + y * 13) % 19 == 0):
                    px[x, y] = rgba("plum")
                elif (plank_idx % 2 == 0) and ((x + y) % 4 == 0):
                    px[x, y] = rgba(c_plank)
                else:
                    px[x, y] = rgba(c_base)

    # Isometric rim highlight
    d.line([pts[0], pts[1], pts[2], pts[3], pts[0]], fill=rgba("void"), width=1)


def gen_home_cart(env_dir: Path):
    """Home Train Cart (216x384) modeled directly on 01-iso-cart-v2.png."""
    im = Image.new("RGBA", (W, H), rgba("void"))
    d = ImageDraw.Draw(im)

    # Curved wooden train-car roof rafters (top arch)
    d.pieslice((-20, 8, W + 20, 130), 180, 360, fill=rgba("midnight"), outline=rgba("warm_shadow"))
    for rx in range(28, W - 20, 26):
        d.line((rx, 24, rx, 78), fill=rgba("warm_shadow"))
        d.line((rx + 1, 24, rx + 1, 78), fill=rgba("deep"))
    # Brass arch rail
    d.arc((-10, 18, W + 10, 118), 185, 355, fill=rgba("brass"))

    # Left isometric wall (x: 12..108, y: 78..186 -> slopes down-left)
    left_wall = [(12, 114), (108, 66), (108, 174), (12, 222)]
    d.polygon(left_wall, fill=rgba("midnight"))
    # Right isometric wall (x: 108..204, y: 66..222)
    right_wall = [(108, 66), (204, 114), (204, 222), (108, 174)]
    d.polygon(right_wall, fill=rgba("deep"))
    # Wall paneling vertical planks
    for x in range(20, 106, 12):
        y_top = int(114 - (x - 12) * 0.5)
        y_bot = y_top + 108
        d.line((x, y_top, x, y_bot), fill=rgba("void"))
    for x in range(116, 200, 12):
        y_top = int(66 + (x - 108) * 0.5)
        y_bot = y_top + 108
        d.line((x, y_top, x, y_bot), fill=rgba("midnight"))

    # Painted crescent mural on right wall (iconic from 01-iso-cart-v2!)
    draw_crescent(im, 148, 128, 13, col="amber", bg="deep")
    for sx, sy in ((134, 116), (160, 118), (156, 142), (138, 140)):
        put(im, sx, sy, "twinkle")

    # Night window on left wall
    win = [(28, 122), (82, 95), (82, 155), (28, 182)]
    d.polygon(win, fill=rgba("void"), outline=rgba("brass"))
    draw_starfield(im, 34, 112, 76, 158, seed=11)
    draw_crescent(im, 50, 132, 7, col="twinkle", bg="void")
    # Window muntins
    d.line((55, 109, 55, 168), fill=rgba("warm_shadow"))
    d.line((28, 152, 82, 125), fill=rgba("warm_shadow"))

    # Vanity mirror on far-left wall (interactive -> Character Creator / Look)
    d.polygon([(14, 158), (24, 153), (24, 189), (14, 194)], fill=rgba("brass"))
    d.polygon([(16, 160), (22, 157), (22, 186), (16, 189)], fill=rgba("pale"))
    put(im, 19, 168, "glint")

    # Isometric wooden floor (center at 108, 224; rx=98, ry=52)
    draw_iso_floor(im, 108, 224, 98, 52, c_base="deep", c_plank="night", c_seam="void", c_warm="warm_shadow")

    # Built-in wooden benches along back-left and back-right walls
    # Left bench
    d.polygon([(16, 208), (94, 169), (106, 175), (28, 214)], fill=rgba("bruised"), outline=rgba("void"))
    d.polygon([(16, 208), (28, 214), (28, 226), (16, 220)], fill=rgba("midnight"))
    d.polygon([(28, 214), (106, 175), (106, 187), (28, 226)], fill=rgba("plum_shadow"))
    # Right bench (shorter to leave room for right-corner blocked door!)
    d.polygon([(112, 175), (156, 197), (144, 203), (100, 181)], fill=rgba("bruised"), outline=rgba("void"))
    d.polygon([(100, 181), (144, 203), (144, 215), (100, 193)], fill=rgba("plum_shadow"))

    # Foreground left side-table + mug & stacked books (cozy train car detail)
    d.polygon([(16, 246), (44, 232), (60, 240), (32, 254)], fill=rgba("warm_shadow"), outline=rgba("void"))
    d.polygon([(16, 246), (32, 254), (32, 276), (16, 268)], fill=rgba("midnight"))
    d.polygon([(32, 254), (60, 240), (60, 262), (32, 276)], fill=rgba("plum_shadow"))
    # Mug
    d.rectangle((38, 236, 44, 242), fill=rgba("burgundy"))
    put(im, 42, 237, "amber")

    # Foreground right steamer trunk (wardrobe chest!)
    d.polygon([(148, 264), (178, 249), (198, 259), (168, 274)], fill=rgba("plum_shadow"), outline=rgba("void"))
    d.polygon([(148, 264), (168, 274), (168, 294), (148, 284)], fill=rgba("midnight"), outline=rgba("void"))
    d.polygon([(168, 274), (198, 259), (198, 279), (168, 294)], fill=rgba("deep"), outline=rgba("void"))
    # Brass trunk corners & moon cloth
    d.line((163, 257, 183, 267), fill=rgba("gold"))
    put(im, 158, 276, "twinkle")

    # Empty wall shelf bracket on right wall
    d.polygon([(166, 146), (192, 159), (192, 163), (166, 150)], fill=rgba("warm_shadow"), outline=rgba("void"))

    im.save(env_dir / "cart_bg.png")

    # --- Hanging Lantern sprites (on / off / warm radial glow) ---
    for state in ("on", "off"):
        l = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
        ld = ImageDraw.Draw(l)
        ld.line((16, 0, 16, 14), fill=rgba("brass"))
        ld.polygon([(10, 18), (16, 12), (22, 18)], fill=rgba("warm_shadow"), outline=rgba("brass"))
        ld.rectangle((10, 18, 22, 34), fill=rgba("amber" if state == "on" else "deep"), outline=rgba("brass"))
        if state == "on":
            ld.rectangle((13, 20, 19, 32), fill=rgba("lantern"))
            ld.rectangle((15, 22, 17, 29), fill=rgba("glint"))
        ld.polygon([(10, 34), (22, 34), (16, 40)], fill=rgba("warm_shadow"), outline=rgba("brass"))
        l.save(env_dir / f"lantern_{state}.png")

    # Warm amber lantern glow overlay (soft dithered palette-safe halo, 120x120)
    glow = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    gpx = glow.load()
    for y in range(120):
        for x in range(120):
            dist = math.hypot(x - 60, y - 60)
            if dist < 22:
                gpx[x, y] = (233, 162, 90, 95)
            elif dist < 40 and ((x + y) % 2 == 0):
                gpx[x, y] = (201, 110, 58, 60)
            elif dist < 56 and ((x + y) % 3 == 0):
                gpx[x, y] = (201, 110, 58, 32)
    glow.save(env_dir / "lantern_glow.png")

    # --- Blocked / Open Right-Corner Door (overlay at 156, 164; 48x72) ---
    for state in ("blocked", "open"):
        door = Image.new("RGBA", (48, 72), (0, 0, 0, 0))
        dd = ImageDraw.Draw(door)
        # Isometric doorframe on right wall
        frame = [(6, 6), (38, 22), (38, 66), (6, 50)]
        dd.polygon(frame, fill=rgba("void" if state == "open" else "midnight"), outline=rgba("brass"))
        if state == "open":
            # Moonlight spilling from untouched second cart!
            dd.polygon([(10, 12), (34, 24), (34, 62), (10, 50)], fill=rgba("deep"))
            dd.polygon([(18, 20), (32, 27), (32, 58), (18, 51)], fill=rgba("twilight"))
            put(door, 24, 38, "glint")
            put(door, 28, 32, "twinkle")
        else:
            # Wooden planks & busted crates blocking the door
            dd.line((8, 22, 36, 36), fill=rgba("warm_shadow"), width=4)
            dd.line((8, 42, 36, 26), fill=rgba("cream_shade"), width=4)
            dd.rectangle((10, 44, 24, 58), fill=rgba("burgundy_shadow"), outline=rgba("warm_shadow"))
            dd.rectangle((22, 48, 36, 64), fill=rgba("warm_shadow"), outline=rgba("brass"))
            put(door, 14, 25, "gold")
            put(door, 30, 33, "gold")
        door.save(env_dir / f"door_{state}.png")

    # --- Decor overlays (full 216x384 transparent overlays for dead-simple pixel-exact layering) ---
    # 1. Curtains
    for cid in ("bare", "velvet", "stars"):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        od.line((22, 118, 88, 85), fill=rgba("brass"), width=2)
        if cid == "velvet":
            od.polygon([(22, 120), (36, 113), (34, 186), (20, 193)], fill=rgba("crimson"), outline=rgba("burgundy_shadow"))
            od.polygon([(74, 94), (88, 87), (86, 160), (72, 167)], fill=rgba("crimson"), outline=rgba("burgundy_shadow"))
            od.line((26, 122, 24, 188), fill=rgba("rust"))
            od.line((78, 96, 76, 162), fill=rgba("rust"))
            od.line((22, 164, 34, 158), fill=rgba("gold"))
            od.line((74, 138, 86, 132), fill=rgba("gold"))
        elif cid == "stars":
            od.polygon([(22, 120), (36, 113), (34, 186), (20, 193)], fill=rgba("plum"), outline=rgba("deep"))
            od.polygon([(74, 94), (88, 87), (86, 160), (72, 167)], fill=rgba("plum"), outline=rgba("deep"))
            for sx, sy in ((28, 134), (30, 152), (26, 172), (80, 108), (78, 128), (82, 146)):
                put(ov, sx, sy, "twinkle")
                put(ov, sx + 1, sy, "glint")
        ov.save(env_dir / f"decor_curtains_{cid}.png")

    # 2. Rug
    for rid in ("bare", "crescent", "runner"):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        if rid == "crescent":
            rug = [(108, 194), (156, 218), (108, 244), (60, 218)]
            od.polygon(rug, fill=rgba("burgundy"), outline=rgba("gold"))
            inner = [(108, 200), (146, 218), (108, 238), (70, 218)]
            od.polygon(inner, fill=rgba("plum_shadow"), outline=rgba("crimson"))
            draw_crescent(ov, 108, 218, 9, col="lantern", bg="plum_shadow")
            for sx, sy in ((92, 216), (124, 218), (108, 206), (108, 231)):
                put(ov, sx, sy, "twinkle")
        elif rid == "runner":
            rug = [(108, 198), (158, 223), (140, 232), (90, 207)]
            od.polygon(rug, fill=rgba("rust"), outline=rgba("amber"))
            od.line((98, 207, 148, 230), fill=rgba("twinkle"))
        ov.save(env_dir / f"decor_rug_{rid}.png")

    # 3. Cushions
    for qid in ("plain", "moons", "stars"):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        positions = [(32, 192, "burgundy"), (62, 177, "plum"), (116, 177, "burgundy"), (136, 187, "plum")]
        for cx, cy, col in positions:
            c_use = "bruised" if qid == "plain" else col
            od.polygon([(cx, cy - 8), (cx + 12, cy - 2), (cx + 8, cy + 8), (cx - 4, cy + 2)], fill=rgba(c_use), outline=rgba("void"))
            if qid == "moons":
                put(ov, cx + 4, cy - 1, "lantern"); put(ov, cx + 3, cy, "lantern"); put(ov, cx + 4, cy + 1, "lantern")
            elif qid == "stars":
                put(ov, cx + 4, cy, "twinkle"); put(ov, cx + 2, cy - 2, "glint"); put(ov, cx + 6, cy + 2, "gold")
        ov.save(env_dir / f"decor_cushions_{qid}.png")

    # 4. Shelf
    for sid in ("empty", "curios", "bottles"):
        ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        od = ImageDraw.Draw(ov)
        if sid == "bottles":
            od.rectangle((170, 140, 174, 149), fill=rgba("amber"))
            put(ov, 172, 142, "glint")
            od.rectangle((178, 144, 182, 153), fill=rgba("tear"))
            od.rectangle((185, 148, 189, 156), fill=rgba("crimson"))
        elif sid == "curios":
            # Tiny brass moon globe & glass bell jar
            od.ellipse((170, 140, 178, 148), fill=rgba("gold"), outline=rgba("brass"))
            put(ov, 173, 142, "glint")
            od.rectangle((181, 144, 189, 154), fill=rgba("pale"), outline=rgba("twilight"))
            put(ov, 185, 148, "twinkle")
        ov.save(env_dir / f"decor_shelf_{sid}.png")


def gen_second_cart(env_dir: Path):
    """Abandoned, untouched second train cart (216x384)."""
    im = Image.new("RGBA", (W, H), rgba("void"))
    d = ImageDraw.Draw(im)

    # Arched dusty rafters
    d.pieslice((-20, 8, W + 20, 130), 180, 360, fill=rgba("void"), outline=rgba("plum_shadow"))
    # Cobwebs in corners
    for k in range(5):
        d.line((18, 86 + k * 6, 48 - k * 4, 70 + k * 2), fill=rgba("twilight"))
        d.line((198, 86 + k * 6, 168 + k * 4, 70 + k * 2), fill=rgba("twilight"))

    # Walls
    d.polygon([(12, 114), (108, 66), (108, 174), (12, 222)], fill=rgba("void"))
    d.polygon([(108, 66), (204, 114), (204, 222), (108, 174)], fill=rgba("midnight"))

    # High cracked skylight letting cool moonlight in
    d.polygon([(126, 90), (168, 111), (168, 131), (126, 110)], fill=rgba("twilight"), outline=rgba("plum"))
    draw_crescent(im, 148, 110, 6, col="moon", bg="twilight")

    # Dusty floorboards
    draw_iso_floor(im, 108, 224, 98, 52, c_base="midnight", c_plank="deep", c_seam="void", dusty=True)

    # Diagonal moonlight beam on floor (dithered pale lavender)
    px = im.load()
    for y in range(180, 250):
        for x in range(84, 154):
            if (x + y) % 3 == 0 and abs((x - 118) - (y - 215) * 0.4) < 18:
                if px[x, y] != rgba("void"):
                    px[x, y] = rgba("plum")

    # Return doorway on left-back wall
    d.polygon([(20, 148), (48, 134), (48, 184), (20, 198)], fill=rgba("warm_shadow"), outline=rgba("brass"))
    d.polygon([(24, 152), (44, 142), (44, 180), (24, 190)], fill=rgba("amber"))
    put(im, 34, 166, "glint")

    # Velvet pedestal trunk in center-right (holds Crescent Clown Hat!)
    d.polygon([(114, 196), (144, 181), (164, 191), (134, 206)], fill=rgba("burgundy"), outline=rgba("gold"))
    d.polygon([(114, 196), (134, 206), (134, 222), (114, 212)], fill=rgba("burgundy_shadow"), outline=rgba("void"))
    d.polygon([(134, 206), (164, 191), (164, 207), (134, 222)], fill=rgba("plum_shadow"), outline=rgba("void"))

    # Old dusty crates on back-left
    d.polygon([(66, 178), (90, 166), (104, 173), (80, 185)], fill=rgba("warm_shadow"), outline=rgba("void"))
    d.polygon([(66, 178), (80, 185), (80, 200), (66, 193)], fill=rgba("midnight"), outline=rgba("void"))
    d.polygon([(80, 185), (104, 173), (104, 188), (80, 200)], fill=rgba("deep"), outline=rgba("void"))

    im.save(env_dir / "cart2_bg.png")

    # Interactive pickup props for Second Cart
    # 1. Crescent Clown Hat on pedestal
    hat = Image.new("RGBA", (28, 28), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hat)
    hd.polygon([(4, 22), (9, 4), (14, 18)], fill=rgba("moon"), outline=rgba("plum"))
    hd.polygon([(24, 22), (19, 4), (14, 18)], fill=rgba("moon"), outline=rgba("plum"))
    hd.ellipse((9, 13, 19, 23), fill=rgba("twinkle"))
    hd.ellipse((12, 13, 20, 21), fill=rgba("midnight"))
    put(hat, 9, 5, "glint"); put(hat, 19, 5, "glint")
    hat.save(env_dir / "prop_crescent_hat.png")

    # 2. Curio fabric scrap (unlocks Gold-star curtains + Rust runner)
    scrap = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    sd = ImageDraw.Draw(scrap)
    sd.polygon([(4, 14), (14, 6), (20, 12), (10, 20)], fill=rgba("rust"), outline=rgba("gold"))
    put(scrap, 12, 12, "twinkle"); put(scrap, 14, 10, "glint")
    scrap.save(env_dir / "prop_curio_scrap.png")

    # 3. Curio glass jar (unlocks Star cushions + Curio shelf)
    jar = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    jd = ImageDraw.Draw(jar)
    jd.rectangle((7, 6, 17, 20), fill=rgba("pale"), outline=rgba("twilight"))
    jd.rectangle((9, 4, 15, 6), fill=rgba("brass"))
    put(jar, 12, 12, "twinkle"); put(jar, 11, 14, "glint")
    jar.save(env_dir / "prop_curio_glass.png")


def gen_midway(env_dir: Path):
    """Lantern Midway (432x384, 2 screens wide, camera-following twilight circus zone)."""
    MW = 432
    im = Image.new("RGBA", (MW, H), rgba("void"))
    d = ImageDraw.Draw(im)

    # Twilight circus sky gradient (dithered bands)
    for y in range(0, 160):
        col = "void" if y < 55 else ("midnight" if y < 105 else "deep")
        d.line((0, y, MW, y), fill=rgba(col))
    draw_starfield(im, 8, 8, MW - 8, 120, seed=42)
    draw_crescent(im, 330, 56, 16, col="twinkle", bg="midnight")

    # Distant circus tent silhouettes in burgundy & plum
    tents = [(70, 148, 56), (205, 142, 70), (350, 146, 62)]
    for tx, ty, tw in tents:
        d.polygon([(tx - tw, ty), (tx, ty - 56), (tx + tw, ty)], fill=rgba("burgundy_shadow"), outline=rgba("void"))
        # Tent stripes
        for s in range(-3, 4, 2):
            x1 = tx + int(s * tw / 4)
            x2 = tx + int((s + 1) * tw / 4)
            d.polygon([(tx, ty - 56), (x1, ty), (x2, ty)], fill=rgba("burgundy" if s != 0 else "crimson"))
        # Pennant flag
        d.line((tx, ty - 56, tx, ty - 68), fill=rgba("brass"))
        d.polygon([(tx, ty - 68), (tx + 10, ty - 64), (tx, ty - 60)], fill=rgba("gold"))

    # Walkable cobblestone midway promenade (y=152..330)
    d.rectangle((0, 148, MW, 340), fill=rgba("midnight"))
    d.rectangle((0, 160, MW, 316), fill=rgba("deep"))
    px = im.load()
    rng = random.Random(99)
    for y in range(162, 314, 10):
        off = (y // 10) % 2 * 10
        for x in range(-10 + off, MW, 20):
            c = rng.choice(["night", "deep", "plum_shadow"])
            d.polygon([(x + 10, y), (x + 19, y + 4), (x + 10, y + 9), (x + 1, y + 4)], fill=rgba(c), outline=rgba("midnight"))

    # Ticket Booth (left-center, x=48..112)
    d.rectangle((50, 118, 108, 178), fill=rgba("plum_shadow"), outline=rgba("void"))
    d.polygon([(44, 118), (79, 98), (114, 118)], fill=rgba("crimson"), outline=rgba("gold"))
    d.rectangle((62, 132, 96, 158), fill=rgba("void"), outline=rgba("brass"))
    d.rectangle((64, 134, 94, 156), fill=rgba("warm_shadow"))
    # Warm glow inside ticket window
    d.ellipse((72, 138, 86, 152), fill=rgba("amber"))
    d.ellipse((76, 142, 82, 148), fill=rgba("glint"))

    # Nell's Tailor Boutique Stall (right-center, x=264..348)
    d.rectangle((268, 122, 346, 180), fill=rgba("burgundy_shadow"), outline=rgba("void"))
    # Striped awning
    for i in range(6):
        ax = 264 + i * 14
        d.rectangle((ax, 112, ax + 13, 128), fill=rgba("crimson" if i % 2 == 0 else "plum"))
    d.line((264, 128, 348, 128), fill=rgba("gold"))
    # Warm dress display inside stall
    d.rectangle((280, 134, 334, 166), fill=rgba("warm_shadow"), outline=rgba("brass"))
    d.polygon([(296, 140), (304, 140), (308, 162), (292, 162)], fill=rgba("amber"))
    d.polygon([(316, 142), (324, 142), (327, 162), (313, 162)], fill=rgba("pale"))

    # String lanterns draped across the midway!
    posts = [24, 148, 250, 368, 418]
    for p in posts:
        d.rectangle((p - 2, 108, p + 2, 178), fill=rgba("warm_shadow"), outline=rgba("void"))
    for i in range(len(posts) - 1):
        x1, x2 = posts[i], posts[i + 1]
        for t in range(0, 21):
            frac = t / 20.0
            lx = int(x1 + (x2 - x1) * frac)
            sag = int(math.sin(frac * math.pi) * 18)
            ly = 112 + sag
            put(im, lx, ly, "brass")
            if t in (5, 10, 15):
                # Glowing amber string lantern
                d.ellipse((lx - 4, ly + 1, lx + 4, ly + 9), fill=rgba("burnt"))
                d.ellipse((lx - 2, ly + 3, lx + 2, ly + 7), fill=rgba("amber"))
                put(im, lx, ly + 4, "glint")

    # Foreground crates/barrels on far right (near where Rusty Crowbar lies)
    d.rectangle((376, 198, 404, 224), fill=rgba("warm_shadow"), outline=rgba("void"))
    d.line((376, 206, 404, 206), fill=rgba("brass"))
    d.line((376, 216, 404, 216), fill=rgba("brass"))

    # Bottom decorative velvet border
    d.rectangle((0, 336, MW, H), fill=rgba("void"))
    im.save(env_dir / "midway_bg.png")

    # Interactive pickups for Midway
    # 1. Rusty Crowbar
    cb = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
    cd = ImageDraw.Draw(cb)
    cd.line((4, 19, 17, 6), fill=rgba("rust"), width=3)
    cd.line((17, 6, 21, 9), fill=rgba("burnt"), width=2)
    cd.line((3, 19, 7, 21), fill=rgba("amber"), width=2)
    put(cb, 16, 6, "glint")
    cb.save(env_dir / "prop_crowbar.png")

    # 2. Moon Token pickup
    tk = Image.new("RGBA", (18, 18), (0, 0, 0, 0))
    td = ImageDraw.Draw(tk)
    td.ellipse((3, 3, 15, 15), fill=rgba("gold"), outline=rgba("brass"))
    td.ellipse((5, 5, 13, 13), fill=rgba("twinkle"))
    td.ellipse((8, 5, 14, 11), fill=rgba("gold"))
    put(tk, 6, 6, "glint")
    tk.save(env_dir / "prop_token.png")


def gen_ui_and_icons(assets: Path, web_export: Path):
    ui = assets / "ui"
    ui.mkdir(parents=True, exist_ok=True)

    # Moon token 12x12 icon
    tk = Image.new("RGBA", (12, 12), (0, 0, 0, 0))
    td = ImageDraw.Draw(tk)
    td.ellipse((1, 1, 10, 10), fill=rgba("gold"), outline=rgba("brass"))
    td.ellipse((3, 3, 8, 8), fill=rgba("twinkle"))
    td.ellipse((5, 3, 9, 7), fill=rgba("gold"))
    put(tk, 4, 4, "glint")
    tk.save(ui / "icon_token.png")

    # Apple touch icon (180x180 crisp pixel art moon & lantern)
    small = Image.new("RGBA", (30, 30), rgba("midnight"))
    sd = ImageDraw.Draw(small)
    sd.rectangle((1, 1, 28, 28), outline=rgba("gold"))
    sd.rectangle((3, 3, 26, 26), fill=rgba("deep"))
    draw_crescent(small, 15, 14, 8, col="twinkle", bg="deep")
    for sx, sy in ((7, 7), (22, 8), (8, 22), (21, 21)):
        put(small, sx, sy, "glint")
    web_export.mkdir(parents=True, exist_ok=True)
    small.resize((180, 180), Image.NEAREST).save(web_export / "apple-touch-icon.png")
    small.resize((64, 64), Image.NEAREST).save(assets / "ui" / "app_icon.png")


def export_json_data(data_dir: Path):
    data_dir.mkdir(parents=True, exist_ok=True)
    catalog_data = {
        "palette": HEX,
        "items": ITEMS,
        "decor": DECOR,
        "hair_styles": HAIR_STYLES,
        "hair_colors": [{"name": n, "color": c} for n, c in HAIR_COLORS],
        "makeups": MAKEUP,
        "tones": TONES,
        "builds": BUILDS,
        "heights": HEIGHTS,
        "ratios": RATIOS,
        "npcs": [{k: n[k] for k in ("id", "name", "role", "blurb")} for n in NPCS],
    }
    (data_dir / "catalog.json").write_text(json.dumps(catalog_data, indent=2), encoding="utf-8")

    # Modular encounter data (strictly adult NPCs, SFW in v0.1, requires_adult_content flag for future expansion)
    encounters = [
        {
            "id": "marlowe_lantern",
            "npc_id": "marlowe",
            "speaker": "MARLOWE",
            "zone": "midway",
            "requires_adult_content": False,
            "greeting": "The lantern oil runs thin tonight. You look like you wandered off the midnight rail.",
            "outfit_reactions": [
                {"item": "hat_crescent", "line": "Wait—that Crescent Hat! You broke into the sealed sleeper car? Bold move."},
                {"item": "coat_opera", "line": "Velvet Opera Coat on the damp cobbles? You dress like the curtain never fell."},
                {"item": "coat_ringmaster", "line": "A Ringmaster Jacket... haven't seen brass braid like that in ten seasons."},
            ],
            "choices": [
                {
                    "id": "charm",
                    "label": "Talk warmly about the lanterns",
                    "stat_check": {"stat": "cozy", "min": 2},
                    "success_text": "Marlowe smiles into his collar and drops a handful of Moon Tokens into your palm.",
                    "fail_text": "Marlowe grunts politely and hands you a couple tokens for keeping him company.",
                    "success_reward": {"tokens": 6, "stat_bonus": {"cozy": 1}},
                    "fail_reward": {"tokens": 3},
                },
                {
                    "id": "tussle",
                    "label": "Challenge him to a lantern-hook test",
                    "stat_check": {"stat": "bold", "min": 2},
                    "success_text": "You yank the brass hook right off the iron ring! Marlowe laughs and pays out the wager.",
                    "fail_text": "He steadies the pole effortlessly, chuckling. Still tosses you a consolation token.",
                    "success_reward": {"tokens": 7, "stat_bonus": {"bold": 1}},
                    "fail_reward": {"tokens": 2},
                },
                {
                    "id": "slip",
                    "label": "Slip away into the violet mist",
                    "stat_check": {"stat": "moon", "min": 1},
                    "success_text": "You melt past the tent ropes before he can finish his sentence, pocketing a stray token.",
                    "fail_text": "You step quietly back toward the midway lanterns.",
                    "success_reward": {"tokens": 2},
                    "fail_reward": {"tokens": 1},
                },
            ],
        },
        {
            "id": "vesper_tickets",
            "npc_id": "vesper",
            "speaker": "VESPER",
            "zone": "midway",
            "requires_adult_content": False,
            "greeting": "The moon is late again tonight. Still no passengers—just sad clowns trading stories.",
            "outfit_reactions": [
                {"item": "hat_crescent", "line": "That crescent crown glows in the fog... you belong to the late show now."},
                {"item": "bot_starry", "line": "Oh, Nell's Starry Night Dress! It catches every lantern spark."},
                {"item": "acc_ruff", "line": "A proper pleated ruff. Thank heavens someone remembers circus manners."},
            ],
            "choices": [
                {
                    "id": "charm",
                    "label": "Share a quiet sorrow under the moon",
                    "stat_check": {"stat": "tears", "min": 2},
                    "success_text": "Vesper punches a star-shaped hole in a gilt ticket and presses Moon Tokens into your hand.",
                    "fail_text": "Vesper listens with a gentle nod and shares a few tokens from her apron.",
                    "success_reward": {"tokens": 6, "stat_bonus": {"tears": 1}},
                    "fail_reward": {"tokens": 3},
                },
                {
                    "id": "tussle",
                    "label": "Trade sharp banter over the booth",
                    "stat_check": {"stat": "moon", "min": 2},
                    "success_text": "Your moonlit wit wins her over completely. She slides extra tokens across the sill.",
                    "fail_text": "She raises one silver eyebrow and snaps her ticket punch, leaving two tokens behind.",
                    "success_reward": {"tokens": 7, "stat_bonus": {"moon": 1}},
                    "fail_reward": {"tokens": 2},
                },
                {
                    "id": "slip",
                    "label": "Tip your head and drift on",
                    "stat_check": {"stat": "cozy", "min": 1},
                    "success_text": "You leave her to her quiet booth, spotting a gleaming Moon Token by the curb.",
                    "fail_text": "You wave softly and step back onto the cobbles.",
                    "success_reward": {"tokens": 2},
                    "fail_reward": {"tokens": 1},
                },
            ],
        },
        {
            "id": "bram_crates",
            "npc_id": "bram",
            "speaker": "BRAM",
            "zone": "midway",
            "requires_adult_content": False,
            "greeting": "Mind the nails. Somebody jammed the old sleeper car door shut years ago.",
            "outfit_reactions": [
                {"item": "hat_crescent", "line": "Ha! You got that stuck door open after all. That hat suits you."},
                {"item": "coat_patchwork", "line": "Good honest patchwork. Built to survive a drafty train cart."},
            ],
            "choices": [
                {
                    "id": "charm",
                    "label": "Help him stack the lantern crates",
                    "stat_check": {"stat": "cozy", "min": 1},
                    "success_text": "Bram nods in approval and pays you cleanly in Moon Tokens. 'Check near my crates if you need a crowbar.'",
                    "fail_text": "You steady a crate for him and earn a few tokens.",
                    "success_reward": {"tokens": 5, "stat_bonus": {"cozy": 1}},
                    "fail_reward": {"tokens": 3},
                },
                {
                    "id": "tussle",
                    "label": "Arm-wrestle on an overturned barrel",
                    "stat_check": {"stat": "bold", "min": 3},
                    "success_text": "Bram's eyes widen as you hold your own! He grins and pays out a hefty pouch of tokens.",
                    "fail_text": "The retired strongman still has iron wrists, though he respects your nerve with a few tokens.",
                    "success_reward": {"tokens": 8, "stat_bonus": {"bold": 1}},
                    "fail_reward": {"tokens": 3},
                },
                {
                    "id": "slip",
                    "label": "Thank him and head back to the lights",
                    "stat_check": {"stat": "moon", "min": 1},
                    "success_text": "You pocket a loose token from the plank seams and stroll on.",
                    "fail_text": "You nod to Bram and head back down the midway.",
                    "success_reward": {"tokens": 2},
                    "fail_reward": {"tokens": 1},
                },
            ],
        },
        {
            "id": "nell_tailor",
            "npc_id": "nell",
            "speaker": "NELL",
            "zone": "midway",
            "requires_adult_content": False,
            "greeting": "Hold still, darling—let me see that hemline. My boutique has fresh velvet and gold thread tonight.",
            "outfit_reactions": [
                {"item": "bot_starry", "line": "Oh, you wore my Starry Night Dress! Look how the twilight loves it."},
                {"item": "hat_crescent", "line": "An antique Crescent Clown Hat! Pair that with a silk wrap and you'll stop traffic."},
            ],
            "choices": [
                {
                    "id": "open_shop",
                    "label": "Browse Nell's Clothing Boutique",
                    "action": "open_shop",
                    "success_text": "Nell sweeps back the crimson curtain to show off her racks.",
                    "fail_text": "Nell sweeps back the crimson curtain.",
                    "success_reward": {},
                    "fail_reward": {},
                },
                {
                    "id": "charm",
                    "label": "Model your outfit for sewing tips",
                    "stat_check": {"stat": "moon", "min": 2},
                    "success_text": "Nell claps once—'Sublime silhouette!'—and tucks Moon Tokens into your pocket.",
                    "fail_text": "She adjusts your collar with a smirk and hands you a couple tokens.",
                    "success_reward": {"tokens": 5, "stat_bonus": {"moon": 1}},
                    "fail_reward": {"tokens": 2},
                },
                {
                    "id": "slip",
                    "label": "Promise to come back with more tokens",
                    "stat_check": {"stat": "cozy", "min": 1},
                    "success_text": "Nell winks. 'Don't keep the velvet waiting.'",
                    "fail_text": "Nell waves from behind her glowing rack.",
                    "success_reward": {"tokens": 1},
                    "fail_reward": {},
                },
            ],
        },
    ]
    (data_dir / "encounters.json").write_text(json.dumps(encounters, indent=2), encoding="utf-8")
    print("Exported catalog.json and encounters.json!")


def main():
    root = Path("/workspace/projects/sad-clown/game")
    env_dir = root / "assets" / "env"
    env_dir.mkdir(parents=True, exist_ok=True)
    gen_home_cart(env_dir)
    gen_second_cart(env_dir)
    gen_midway(env_dir)
    gen_ui_and_icons(root / "assets", Path("/workspace/projects/sad-clown/web-export"))
    export_json_data(root / "data")

    # Compose a quick visual sheet of all 3 environments for inspection
    sheet = Image.new("RGBA", (216 + 216 + 432 + 16, 384), rgba("void"))
    c1 = Image.open(env_dir / "cart_bg.png")
    c1.alpha_composite(Image.open(env_dir / "decor_curtains_velvet.png"))
    c1.alpha_composite(Image.open(env_dir / "decor_rug_crescent.png"))
    c1.alpha_composite(Image.open(env_dir / "decor_cushions_moons.png"))
    c1.alpha_composite(Image.open(env_dir / "decor_shelf_bottles.png"))
    c1.alpha_composite(Image.open(env_dir / "door_blocked.png"), (156, 164))
    c1.alpha_composite(Image.open(env_dir / "lantern_on.png"), (92, 54))
    sheet.paste(c1, (0, 0))

    c2 = Image.open(env_dir / "cart2_bg.png")
    c2.alpha_composite(Image.open(env_dir / "prop_crescent_hat.png"), (124, 166))
    sheet.paste(c2, (224, 0))

    mw = Image.open(env_dir / "midway_bg.png")
    sheet.paste(mw, (448, 0))
    sheet.save("/tmp/sad_worlds_v2.png")
    print("Saved world preview to /tmp/sad_worlds_v2.png")


if __name__ == "__main__":
    main()
