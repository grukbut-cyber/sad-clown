import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/workspace/projects/sad-clown/game/tools")
sys.path.insert(0, "/workspace/projects/sad-clown/styles/locked")
import pipeline_v2 as pv2
RGB = {n: tuple(int(v[i:i+2], 16) for i in (0, 2, 4)) for n, v in pv2.PAL}
def rgba(name, a=255):
    return RGB[name] + (a,)
from catalog import ITEMS, HAIR_STYLES, HAIR_COLORS, MAKEUP

ASSETS = Path("/workspace/projects/sad-clown/game/assets")
ENV_DIR = ASSETS / "env"
NPC_DIR = ASSETS / "npc"
PORT_DIR = ASSETS / "portrait"
ISO_DIR = ASSETS / "iso"
PREVIEW_DIR = Path("/workspace/projects/sad-clown/game/tools/preview_v2")
PREVIEW_DIR.mkdir(parents=True, exist_ok=True)

PW, PH = 120, 140
IW, IH = 40, 64

# ---------------------------------------------------------------------------
# 1. PORTRAIT CUSTOMIZATION OVERLAYS (aligned to base_m_t0 & base_f_t0)
# ---------------------------------------------------------------------------
HAIR_RAMPS = [
    ("midnight violet", "deep violet", "bruised purple", "twilight lavender"), # 0 Void Black
    ("burgundy shadow", "deep burgundy", "crimson", "rust"),                   # 1 Plum Wine
    ("warm shadow", "brass", "antique gold", "twinkle gold"),                  # 2 Antique Gold
    ("plum shadow", "dusty mauve", "twilight lavender", "moon mist"),          # 3 Lavender Mist
    ("burgundy shadow", "rust", "burnt orange", "amber glow"),                 # 4 Burnt Auburn
    ("night violet", "twilight lavender", "pale lavender", "moon cream"),      # 5 Moon Silver
]

COAT_RAMPS = {
    "burgundy": ("burgundy shadow", "deep burgundy", "crimson", "rust", "amber glow"),
    "plum":     ("void", "midnight violet", "deep violet", "dusty plum", "twilight lavender"),
    "amber":    ("burgundy shadow", "warm shadow", "rust", "burnt orange", "amber glow"),
    "violet":   ("void", "deep violet", "night violet", "bruised purple", "pale lavender"),
    "gold":     ("warm shadow", "brass", "antique gold", "twinkle gold", "pale gold glint"),
    "crimson":  ("burgundy shadow", "deep burgundy", "crimson", "burnt orange", "amber glow"),
    "cream":    ("warm shadow", "warm cream shade", "warm cream", "lantern cream", "moon cream"),
    "midnight": ("void", "midnight violet", "deep violet", "night violet", "bruised purple"),
}

def pick_coat_ramp(item):
    iid = item["id"]
    if "opera" in iid or "crimson" in iid or "velvet" in iid:
        return COAT_RAMPS["crimson"]
    if "ringmaster" in iid or "gilt" in iid or "brass" in iid or "gold" in iid:
        return COAT_RAMPS["gold"]
    if "amber" in iid or "rust" in iid or "autumn" in iid or "lantern" in iid:
        return COAT_RAMPS["amber"]
    if "moon" in iid or "cream" in iid or "pierrot" in iid or "lace" in iid:
        return COAT_RAMPS["cream"]
    if "violet" in iid or "star" in iid or "twilight" in iid or "duster" in iid:
        return COAT_RAMPS["violet"]
    if "patch" in iid:
        return COAT_RAMPS["plum"]
    return COAT_RAMPS["burgundy"]

# Dark fabric colors present in the base coat region (y >= 74)
BASE_COAT_DARK = {RGB["void"], RGB["midnight violet"], RGB["deep violet"], RGB["plum shadow"], RGB["burgundy shadow"]}
BASE_COAT_MID  = {RGB["night violet"], RGB["bruised purple"], RGB["deep burgundy"]}
BASE_COAT_HI   = {RGB["dusty plum"], RGB["dusty mauve"], RGB["crimson"], RGB["rust"]}

def gen_illustrated_coats():
    """Recolor the real illustrated coat folds of base_m & base_f for every coat item!"""
    for g in ["m", "f"]:
        base = Image.open(PORT_DIR / f"base_{g}_t0.png").convert("RGBA")
        px_b = base.load()
        for item in ITEMS:
            if item["slot"] != "coat":
                continue
            c0, c1, c2, c3, c4 = [RGB[n] for n in pick_coat_ramp(item)]
            ov = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
            px = ov.load()
            for y in range(72, PH):
                for x in range(PW):
                    r, gr, b, a = px_b[x, y]
                    if a == 0:
                        continue
                    col = (r, gr, b)
                    if col in BASE_COAT_DARK:
                        # Preserve deepest outlines as c0, shadows as c1
                        nc = c0 if col == RGB["void"] else c1
                        px[x, y] = nc + (255,)
                    elif col in BASE_COAT_MID:
                        px[x, y] = c2 + (255,)
                    elif col in BASE_COAT_HI:
                        px[x, y] = c3 + (255,)
            # Add distinct antique gold buttons / trim down the front lapel for premium coats
            d = ImageDraw.Draw(ov)
            if "ringmaster" in item["id"] or "opera" in item["id"] or "gilt" in item["id"]:
                for by in (92, 106, 120):
                    d.rectangle([52, by, 54, by+2], fill=rgba("antique gold"))
                    d.point((53, by), fill=rgba("pale gold glint"))
                # Gold braided trim on lapels
                for k in range(12):
                    px_x = 46 - k // 3
                    px_y = 84 + k * 3
                    if px_y < PH and px_b[px_x, px_y][3] > 0:
                        d.point((px_x, px_y), fill=rgba("twinkle gold"))
            ov.save(PORT_DIR / f"{item['id']}_{g}.png")
    print("Generated illustrated coat overlays.")

def shaded_ellipse(d_im: Image.Image, bbox, ramp):
    """Draw a soft-shaded directional-lit pixel ellipse."""
    x0, y0, x1, y1 = bbox
    cx, cy = (x0 + x1) * 0.5, (y0 + y1) * 0.5
    rx, ry = max(1.0, (x1 - x0) * 0.5), max(1.0, (y1 - y0) * 0.5)
    px = d_im.load()
    cols = [rgba(c) for c in ramp]
    for y in range(max(0, int(y0)), min(d_im.height, int(y1) + 1)):
        for x in range(max(0, int(x0)), min(d_im.width, int(x1) + 1)):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                lit = 0.55 + nx * 0.35 - ny * 0.35 + (((x & 1) * 2 + (y & 1)) * 0.05 - 0.07)
                idx = min(len(cols) - 1, max(0, int(lit * len(cols))))
                px[x, y] = cols[idx]

def gen_hats():
    """Shaded pixel hats perched cleanly on the crown (x~56, y~4..26) of the 120x140 portraits."""
    for item in ITEMS:
        if item["slot"] != "hat":
            continue
        im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        iid = item["id"]
        if "crescent" in iid:
            # Iconic tall curved crescent clown hat in deep violet + antique gold trim + hanging gold star
            pts = [(36, 22), (44, 6), (56, 2), (70, 5), (80, 14), (72, 16), (62, 12), (56, 22)]
            d.polygon(pts, fill=rgba("deep violet"), outline=rgba("void"))
            d.polygon([(46, 10), (58, 4), (68, 7), (60, 12), (48, 16)], fill=rgba("bruised purple"))
            d.line([(48, 6), (64, 5), (74, 11)], fill=rgba("twilight lavender"))
            # Gold crescent emblem & brass band
            d.rectangle([38, 19, 74, 23], fill=rgba("brass"), outline=rgba("void"))
            d.line([(40, 20), (72, 20)], fill=rgba("twinkle gold"))
            d.arc([50, 8, 60, 18], 40, 270, fill=rgba("twinkle gold"), width=2)
            # Dangling gold bell at tip
            d.ellipse([76, 13, 82, 19], fill=rgba("antique gold"), outline=rgba("void"))
            d.point((79, 15), fill=rgba("pale gold glint"))
        elif "bowler" in iid or "derby" in iid:
            shaded_ellipse(im, (38, 6, 76, 24), ["midnight violet", "deep violet", "bruised purple", "twilight lavender"])
            d.ellipse([32, 18, 82, 26], fill=rgba("midnight violet"), outline=rgba("void"))
            d.line([(40, 19), (74, 19)], fill=rgba("crimson"), width=2)
            d.point((68, 18), fill=rgba("twinkle gold"))
        elif "top" in iid or "silk" in iid:
            d.polygon([(42, 2), (72, 2), (70, 20), (44, 20)], fill=rgba("deep violet"), outline=rgba("void"))
            d.rectangle([45, 4, 68, 18], fill=rgba("night violet"))
            d.rectangle([60, 4, 68, 18], fill=rgba("bruised purple"))
            d.rectangle([43, 16, 71, 20], fill=rgba("crimson"))
            d.ellipse([32, 18, 82, 25], fill=rgba("midnight violet"), outline=rgba("void"))
            d.point((64, 17), fill=rgba("twinkle gold"))
        elif "beret" in iid or "star" in iid:
            shaded_ellipse(im, (34, 6, 80, 23), ["burgundy shadow", "deep burgundy", "crimson", "rust"])
            d.line([(44, 10), (70, 10)], fill=rgba("burnt orange"))
            # Little gold star pin
            d.point((64, 14), fill=rgba("pale gold glint"))
            for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                d.point((64+dx, 14+dy), fill=rgba("antique gold"))
        elif "bonnet" in iid or "lace" in iid:
            shaded_ellipse(im, (34, 6, 78, 25), ["deep burgundy", "crimson", "dusty mauve", "lantern cream"])
            d.arc([34, 7, 78, 28], 180, 360, fill=rgba("moon cream"), width=2)
        else:
            # Classic pointed clown party/bell cap
            d.polygon([(40, 22), (56, 2), (74, 22)], fill=rgba("deep burgundy"), outline=rgba("void"))
            d.polygon([(52, 8), (56, 2), (70, 21), (56, 21)], fill=rgba("crimson"))
            d.line([(40, 21), (74, 21)], fill=rgba("antique gold"), width=2)
            d.ellipse([53, 1, 59, 7], fill=rgba("twinkle gold"), outline=rgba("void"))
        im.save(PORT_DIR / f"{item['id']}.png")
    print("Generated shaded hats.")

def gen_makeup():
    """Tasteful pixel makeup overlays aligned to exact eye/cheek coords of base_m & base_f."""
    # Eyes sit around x=44..62, y=35..44; nose around x=49, y=46; cheeks around x=42..64, y=46..54
    for idx in range(len(MAKEUP)):
        im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        if idx == 0:
            # Classic Tear (already on base — subtle extra glint)
            d.point((58, 46), fill=rgba("pale gold glint"))
        elif idx == 1:
            # Twin Tears (adds second blue tear under left eye)
            d.polygon([(38, 43), (40, 47), (38, 50), (36, 47)], fill=rgba("tear blue"))
            d.point((38, 45), fill=rgba("moon mist"))
        elif idx == 2:
            # Gold Stars on cheeks
            for (sx, sy) in [(36, 47), (61, 47)]:
                d.point((sx, sy), fill=rgba("pale gold glint"))
                for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
                    d.point((sx+dx, sy+dy), fill=rgba("twinkle gold"))
        elif idx == 3:
            # Velvet Blush
            for (bx, by) in [(36, 48), (60, 47)]:
                d.ellipse([bx-3, by-2, bx+3, by+2], fill=rgba("crimson"))
                d.point((bx, by), fill=rgba("rust"))
        elif idx == 4:
            # Diamond Eyes
            for (ex, ey) in [(44, 34), (58, 34)]:
                d.polygon([(ex, ey-3), (ex+2, ey), (ex, ey+2), (ex-2, ey)], fill=rgba("deep violet"))
            for (ex, ey) in [(44, 46), (58, 46)]:
                d.polygon([(ex, ey-1), (ex+2, ey+2), (ex, ey+5), (ex-2, ey+2)], fill=rgba("deep violet"))
        elif idx == 5:
            # Crescent Cheek
            d.arc([60, 44, 68, 52], 30, 250, fill=rgba("twinkle gold"), width=2)
        elif idx == 6:
            # Gold Freckles
            for (fx, fy) in [(41, 46), (44, 48), (61, 46), (64, 48), (66, 46), (53, 43)]:
                d.point((fx, fy), fill=rgba("twinkle gold"))
        else:
            # Pierrot Drops
            for (px, py) in [(43, 45), (59, 45)]:
                d.rectangle([px, py, px+1, py+4], fill=rgba("midnight violet"))
                d.point((px, py+5), fill=rgba("twinkle gold"))
        im.save(PORT_DIR / f"makeup_{idx}.png")
    print("Generated makeup overlays.")

def gen_hair():
    """Subtle shaded hair overlays aligned to head (x=34..82, y=8..68). Style 0 keeps pure illustrated hair."""
    for hs in range(len(HAIR_STYLES)):
        for hc in range(len(HAIR_COLORS)):
            ramp = HAIR_RAMPS[hc % len(HAIR_RAMPS)]
            back = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
            front = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
            if hs == 0:
                # Natural base hair — keep completely clean!
                back.save(PORT_DIR / f"hair_back_{hs}_{hc}.png")
                front.save(PORT_DIR / f"hair_front_{hs}_{hc}.png")
                continue
            db = ImageDraw.Draw(back)
            df = ImageDraw.Draw(front)
            c0, c1, c2, c3 = [rgba(c) for c in ramp]
            if hs in (1, 5):  # Long waves / Cascading curls
                shaded_ellipse(back, (28, 22, 86, 88), ramp)
                shaded_ellipse(front, (36, 10, 78, 28), ramp)
                # Soft bangs
                for bx in range(40, 72, 5):
                    df.polygon([(bx, 18), (bx+4, 18), (bx+2, 27)], fill=c1)
            elif hs == 2:  # Chin Bob
                shaded_ellipse(back, (30, 18, 84, 64), ramp)
                shaded_ellipse(front, (36, 10, 78, 25), ramp)
                df.rectangle([40, 20, 72, 25], fill=c1)
            elif hs == 3:  # Tousled Crop
                shaded_ellipse(front, (36, 8, 78, 26), ramp)
                for bx in range(38, 74, 6):
                    df.polygon([(bx, 12), (bx+5, 8), (bx+4, 22)], fill=c2)
            elif hs == 4:  # Twin Puffs / Space Buns
                shaded_ellipse(back, (24, 10, 44, 30), ramp)
                shaded_ellipse(back, (70, 10, 90, 30), ramp)
                shaded_ellipse(front, (38, 12, 76, 24), ramp)
            elif hs == 6:  # Pompadour
                shaded_ellipse(front, (36, 4, 78, 24), ramp)
                df.arc([40, 6, 74, 20], 190, 350, fill=c3, width=2)
            else:  # Twin Braids
                shaded_ellipse(back, (30, 28, 42, 82), ramp)
                shaded_ellipse(back, (72, 28, 84, 82), ramp)
                shaded_ellipse(front, (38, 10, 76, 24), ramp)
            back.save(PORT_DIR / f"hair_back_{hs}_{hc}.png")
            front.save(PORT_DIR / f"hair_front_{hs}_{hc}.png")
    print("Generated hair overlays.")

def gen_accessories():
    """Shaded brooches, necklaces, velvet bows, lace trims aligned to ruff/collar (x~54, y~66..94)."""
    for item in ITEMS:
        if item["slot"] != "accessory":
            continue
        im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        iid = item["id"]
        if "crescent" in iid or "moon" in iid or "locket" in iid:
            # Hanging gold crescent pendant on collar
            d.line([(46, 68), (54, 80), (64, 68)], fill=rgba("brass"))
            d.arc([50, 78, 59, 88], 30, 260, fill=rgba("twinkle gold"), width=2)
            d.point((53, 81), fill=rgba("pale gold glint"))
        elif "bow" in iid or "ribbon" in iid:
            # Burgundy velvet bow at throat
            d.polygon([(44, 70), (54, 74), (44, 79)], fill=rgba("crimson"), outline=rgba("void"))
            d.polygon([(64, 70), (54, 74), (64, 79)], fill=rgba("crimson"), outline=rgba("void"))
            d.ellipse([51, 71, 57, 77], fill=rgba("antique gold"), outline=rgba("void"))
        elif "scarf" in iid or "shawl" in iid:
            d.polygon([(34, 68), (78, 68), (74, 84), (38, 84)], fill=rgba("deep burgundy"), outline=rgba("void"))
            d.line([(38, 74), (74, 74)], fill=rgba("rust"), width=2)
            d.line([(40, 80), (72, 80)], fill=rgba("antique gold"))
        else:
            # Gold star brooch pinned on lapel
            d.ellipse([66, 82, 74, 90], fill=rgba("antique gold"), outline=rgba("void"))
            d.point((70, 86), fill=rgba("pale gold glint"))
        im.save(PORT_DIR / f"{item['id']}.png")
    print("Generated accessories.")

# ---------------------------------------------------------------------------
# 2. UPGRADED ADULT ISOMETRIC WALKING SPRITES (32x48) + NPC WORLD SPRITES
# ---------------------------------------------------------------------------
def draw_adult_iso_sprite(coat_ramp, hair_ramp, face_col, hat_type=None, facing="s", frame=0, is_female=False):
    im = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c_out = rgba("void")
    c0, c1, c2 = [rgba(c) for c in coat_ramp]
    h0, h1 = [rgba(c) for c in hair_ramp]
    skin = rgba(face_col)
    skin_sh = rgba("warm cream shade")

    # Soft elliptical floor shadow (anchored at y=58..63)
    d.ellipse([10, 57, 30, 63], fill=(11, 8, 22, 190))
    d.ellipse([12, 58, 28, 62], fill=rgba("void"))

    l_dy = -2 if frame == 1 else (1 if frame == 2 else 0)
    r_dy = 1 if frame == 1 else (-2 if frame == 2 else 0)
    bob = -1 if frame in (1, 2) else 0

    # Shaded baggy clown trousers & chunky vintage boots (matching 01-iso-cart-v2)
    d.polygon([(14, 42 + bob), (19, 42 + bob), (18, 55 + l_dy), (13, 55 + l_dy)], fill=rgba("midnight violet"), outline=c_out)
    d.polygon([(21, 42 + bob), (26, 42 + bob), (27, 55 + r_dy), (22, 55 + r_dy)], fill=rgba("deep violet"), outline=c_out)
    # Boots with brass buckles & warm lantern highlight
    d.ellipse([11, 54 + l_dy, 19, 60 + l_dy], fill=rgba("warm shadow"), outline=c_out)
    d.point((15, 56 + l_dy), fill=rgba("antique gold"))
    d.ellipse([21, 54 + r_dy, 29, 60 + r_dy], fill=rgba("warm shadow"), outline=c_out)
    d.ellipse([23, 55 + r_dy, 28, 58 + r_dy], fill=rgba("rust"))
    d.point((25, 56 + r_dy), fill=rgba("twinkle gold"))

    # Tailored adult coat with warm right-side amber lighting & burgundy sash
    w_top = 6 if is_female else 7
    d.polygon([
        (20 - w_top, 24 + bob), (20 + w_top, 24 + bob),
        (28, 44 + bob), (12, 44 + bob)
    ], fill=c1, outline=c_out)
    # Left shadow & right lantern-lit fold
    d.polygon([(20 - w_top + 1, 25 + bob), (19, 25 + bob), (18, 43 + bob), (13, 43 + bob)], fill=c0)
    d.polygon([(21, 25 + bob), (20 + w_top - 1, 25 + bob), (27, 43 + bob), (22, 43 + bob)], fill=c2)
    # Burgundy sash & brass buttons when facing south
    d.rectangle([15, 34 + bob, 25, 37 + bob], fill=rgba("crimson"))
    if facing == "s":
        for by in (27, 31, 39):
            d.rectangle([19, by + bob, 20, by + 1 + bob], fill=rgba("antique gold"))
    # Sleeves & cream cuffs
    d.polygon([(12, 25 + bob), (15, 25 + bob), (14, 38 + bob), (10, 38 + bob)], fill=c0, outline=c_out)
    d.polygon([(25, 25 + bob), (28, 25 + bob), (30, 38 + bob), (26, 38 + bob)], fill=c2, outline=c_out)
    d.rectangle([10, 37 + bob, 14, 39 + bob], fill=rgba("warm cream"), outline=c_out)
    d.rectangle([26, 37 + bob, 30, 39 + bob], fill=rgba("lantern cream"), outline=c_out)

    # Full pleated antique-cream clown ruff collar
    d.ellipse([12, 20 + bob, 28, 27 + bob], fill=rgba("lantern cream"), outline=c_out)
    d.ellipse([14, 21 + bob, 26, 26 + bob], fill=rgba("warm cream"))
    for rx in range(14, 27, 2):
        d.line([(rx, 21 + bob), (rx, 25 + bob)], fill=rgba("warm cream shade"))

    # Head (adult proportions: 10x12px)
    d.ellipse([15, 9 + bob, 25, 21 + bob], fill=skin, outline=c_out)
    if facing != "n":
        d.line([(16, 12 + bob), (16, 19 + bob)], fill=skin_sh)
        d.line([(17, 19 + bob), (22, 19 + bob)], fill=skin_sh)
        if facing == "s":
            d.point((18, 14 + bob), fill=c_out)
            d.point((22, 14 + bob), fill=c_out)
            d.rectangle([19, 15 + bob, 20, 16 + bob], fill=rgba("nose red"))
            d.point((22, 16 + bob), fill=rgba("tear blue"))
        else:
            d.point((22, 14 + bob), fill=c_out)
            d.rectangle([23, 15 + bob, 24, 16 + bob], fill=rgba("nose red"))

    # Hair
    d.arc([14, 8 + bob, 26, 18 + bob], 180, 360, fill=h1, width=2)
    d.rectangle([14, 10 + bob, 16, 18 + bob], fill=h0)
    d.rectangle([24, 10 + bob, 26, 18 + bob], fill=h1)
    if facing == "n":
        d.rectangle([15, 10 + bob, 25, 19 + bob], fill=h0)

    # Optional Hat
    if hat_type == "crescent":
        d.polygon([(14, 10 + bob), (20, 1 + bob), (28, 7 + bob), (24, 10 + bob)], fill=rgba("deep violet"), outline=c_out)
        d.line([(15, 9 + bob), (25, 9 + bob)], fill=rgba("twinkle gold"))
    elif hat_type == "cap":
        d.rectangle([15, 6 + bob, 25, 10 + bob], fill=rgba("deep burgundy"), outline=c_out)
        d.line([(15, 10 + bob), (26, 10 + bob)], fill=rgba("brass"))
    elif hat_type == "fascinator":
        d.ellipse([19, 5 + bob, 26, 10 + bob], fill=rgba("crimson"), outline=c_out)
        d.point((22, 7 + bob), fill=rgba("twinkle gold"))
    return im

def gen_all_iso_sprites():
    # Generate upgraded NPC world sprites (vesper, marlowe, bram, nell)
    npc_specs = {
        "vesper":  (("burgundy shadow", "deep burgundy", "crimson"), ("plum shadow", "twilight lavender"), "lantern cream", None, True),
        "marlowe": (("warm shadow", "rust", "burnt orange"), ("void", "warm shadow"), "warm cream", "cap", False),
        "bram":    (("midnight violet", "deep violet", "bruised purple"), ("void", "midnight violet"), "warm cream", None, False),
        "nell":    (("burgundy shadow", "crimson", "rust"), ("void", "dusty plum"), "lantern cream", "fascinator", True),
    }
    for nid, (cr, hr, fc, ht, fem) in npc_specs.items():
        for facing in ("s", "n", "e"):
            sp = draw_adult_iso_sprite(cr, hr, fc, hat_type=ht, facing=facing, frame=0, is_female=fem)
            sp.save(NPC_DIR / f"{nid}_{facing}.png")

    # Generate upgraded player iso base sprites (used by player_iso.gd!)
    # player_iso.gd will use clean base_m / base_f + tintable/swappable coat & hat overlays!
    for g in ("m", "f"):
        for facing in ("s", "n", "e"):
            for fr in (0, 1, 2):
                sp = draw_adult_iso_sprite(
                    ("midnight violet", "deep violet", "bruised purple"),
                    ("void", "dusty plum"),
                    "lantern cream",
                    hat_type=None, facing=facing, frame=fr, is_female=(g == "f")
                )
                sp.save(ISO_DIR / f"v2_player_{g}_{facing}_{fr}.png")
    # Also generate crisp iso hat overlays
    for item in ITEMS:
        if item["slot"] == "hat":
            for facing in ("s", "n", "e"):
                im = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
                d = ImageDraw.Draw(im)
                if "crescent" in item["id"]:
                    d.polygon([(14, 10), (20, 1), (28, 7), (24, 10)], fill=rgba("deep violet"), outline=rgba("void"))
                    d.line([(15, 9), (25, 9)], fill=rgba("twinkle gold"))
                else:
                    d.rectangle([15, 6, 25, 10], fill=rgba("deep burgundy"), outline=rgba("void"))
                    d.line([(14, 10), (26, 10)], fill=rgba("antique gold"))
                im.save(ISO_DIR / f"v2_{item['id']}_{facing}.png")
    print("Generated upgraded adult isometric sprites & NPC sprites.")

# ---------------------------------------------------------------------------
# 3. ALIGNED ROOM OVERLAYS FOR 216x468 cart_bg.png
# ---------------------------------------------------------------------------
def gen_room_overlays():
    W, H = 216, 468
    # Default starter decor = transparent so pure illustrated cart_bg shines!
    for name in [
        "decor_curtains_velvet.png", "decor_rug_crescent.png",
        "decor_cushions_moons.png", "decor_shelf_bottles.png",
    ]:
        Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(ENV_DIR / name)

    # Alternate decor swaps aligned to cart_bg.png (top_pad=34, room occupies y=34..418)
    # 1) Gold-star curtains (twinkling gold stars along the illustrated curtains)
    cs = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(cs)
    for (sx, sy) in [(16,130),(24,158),(14,186),(64,108),(74,132),(68,162),(76,184)]:
        d.point((sx, sy), fill=rgba("pale gold glint"))
        for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
            d.point((sx+dx, sy+dy), fill=rgba("antique gold"))
    cs.save(ENV_DIR / "decor_curtains_stars.png")

    # Bare curtains (muted twilight trim over curtain edges)
    cb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(cb)
    d.line([(6, 110), (78, 74)], fill=rgba("brass"), width=2)
    cb.save(ENV_DIR / "decor_curtains_bare.png")

    # 2) Alternate rugs (rust runner border & bare subtle accent)
    rr = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rr)
    d.polygon([(108, 250), (170, 304), (108, 360), (46, 304)], outline=rgba("burnt orange"))
    d.polygon([(108, 256), (162, 304), (108, 354), (54, 304)], outline=rgba("twinkle gold"))
    rr.save(ENV_DIR / "decor_rug_runner.png")
    Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(ENV_DIR / "decor_rug_bare.png")

    # 3) Star cushions & plain cushions
    cst = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(cst)
    for (sx, sy) in [(26,226),(60,204),(162,216),(194,236)]:
        d.point((sx, sy), fill=rgba("pale gold glint"))
        for dx, dy in [(-1,0),(1,0),(0,-1),(0,1)]:
            d.point((sx+dx, sy+dy), fill=rgba("twinkle gold"))
    cst.save(ENV_DIR / "decor_cushions_stars.png")
    Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(ENV_DIR / "decor_cushions_plain.png")

    # 4) Shelf curios (glowing gold bell jar & candle on right shelf around x=188..208, y=156..170)
    sc = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(sc)
    d.ellipse([186, 152, 194, 162], fill=rgba("amber glow"), outline=rgba("void"))
    d.point((190, 156), fill=rgba("pale gold glint"))
    d.rectangle([198, 154, 203, 164], fill=rgba("twilight lavender"), outline=rgba("void"))
    sc.save(ENV_DIR / "decor_shelf_curios.png")
    Image.new("RGBA", (W, H), (0, 0, 0, 0)).save(ENV_DIR / "decor_shelf_empty.png")

    # 5) Door Blocked & Door Open (48x72, placed on right corner of home cart)
    db_im = Image.new("RGBA", (48, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(db_im)
    # Isometric right-wall door frame
    d.polygon([(8, 6), (42, 22), (42, 66), (8, 50)], fill=rgba("midnight violet"), outline=rgba("brass"))
    d.polygon([(11, 10), (39, 24), (39, 62), (11, 48)], fill=rgba("burgundy shadow"), outline=rgba("void"))
    # Crossed timber planks barring the door
    d.line([(6, 22), (44, 52)], fill=rgba("warm shadow"), width=5)
    d.line([(6, 22), (44, 52)], fill=rgba("rust"), width=2)
    d.line([(44, 28), (6, 46)], fill=rgba("warm shadow"), width=5)
    d.line([(44, 28), (6, 46)], fill=rgba("burnt orange"), width=2)
    # Brass nails
    for (nx, ny) in [(10, 25), (40, 49), (40, 30), (10, 44)]:
        d.point((nx, ny), fill=rgba("twinkle gold"))
    db_im.save(ENV_DIR / "door_blocked.png")

    do_im = Image.new("RGBA", (48, 72), (0, 0, 0, 0))
    d = ImageDraw.Draw(do_im)
    d.polygon([(8, 6), (42, 22), (42, 66), (8, 50)], fill=rgba("deep violet"), outline=rgba("twinkle gold"))
    d.polygon([(12, 11), (38, 24), (38, 61), (12, 48)], fill=rgba("night violet"), outline=rgba("void"))
    # Cool moonlight beam spilling out
    d.polygon([(16, 18), (34, 27), (34, 55), (16, 46)], fill=rgba("twilight lavender"))
    d.point((25, 32), fill=rgba("pale gold glint"))
    do_im.save(ENV_DIR / "door_open.png")

    # 6) Subtle lantern glow & off cap (illustrated lantern sits at x=96, y=98 in cart_bg.png)
    # Keep lantern_on transparent so the illustrated brass lantern shines untouched!
    Image.new("RGBA", (32, 48), (0, 0, 0, 0)).save(ENV_DIR / "lantern_on.png")
    lo = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    d = ImageDraw.Draw(lo)
    d.ellipse([6, 12, 26, 36], fill=(11, 8, 22, 170))
    lo.save(ENV_DIR / "lantern_off.png")

    lg = Image.new("RGBA", (120, 120), (0, 0, 0, 0))
    px = lg.load()
    for y in range(120):
        for x in range(120):
            dist = math.hypot(x - 60, y - 60)
            if dist < 48:
                # Subtle stippled warm amber aura (not a harsh solid circle!)
                a = int((1.0 - dist / 48.0) ** 2 * 52)
                if ((x + y) & 1) == 0 and a > 4:
                    px[x, y] = RGB["amber glow"] + (a,)
    lg.save(ENV_DIR / "lantern_glow.png")
    print("Generated aligned 216x468 room overlays.")

gen_illustrated_coats()
gen_hats()
gen_makeup()
gen_hair()
gen_accessories()
gen_all_iso_sprites()
gen_room_overlays()

# Quick composite preview: Female clown wearing Crescent Hat + Crimson Opera Coat + Twin Tears over dialogue_bg!
dlg_bg = Image.open(ENV_DIR / "dialogue_bg.png").convert("RGBA")
comp = dlg_bg.crop((10, 60, 130, 200))
for layer in ["base_f_t0.png", "coat_opera_f.png", "makeup_1.png", "hat_crescent.png"]:
    p = PORT_DIR / layer
    if p.exists():
        comp.alpha_composite(Image.open(p).convert("RGBA"))
comp.resize((240, 280), Image.NEAREST).save(PREVIEW_DIR / "custom_female_preview.png")

# Quick composite preview: Upgraded adult sprite standing on cart_bg rug!
cart = Image.open(ENV_DIR / "cart_bg.png").convert("RGBA")
sp = Image.open(ISO_DIR / "v2_player_f_s_0.png").convert("RGBA")
cart.alpha_composite(sp, (108 - 16, 300 - 44))
cart.resize((432, 936), Image.NEAREST).save(PREVIEW_DIR / "cart_with_sprite_preview.png")
print("Done gen_v2_overlays_and_sprites.py!")
