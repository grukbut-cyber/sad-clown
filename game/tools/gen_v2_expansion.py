import sys
from pathlib import Path
from PIL import Image, ImageDraw

sys.path.insert(0, "/workspace/projects/sad-clown/game/tools")
sys.path.insert(0, "/workspace/projects/sad-clown/styles/locked")
import pipeline_v2 as pv2

RGB = {n: tuple(int(v[i:i+2], 16) for i in (0, 2, 4)) for n, v in pv2.PAL}
def rgba(name, a=255):
    return RGB[name] + (a,)

ASSETS = Path("/workspace/projects/sad-clown/game/assets")
PORT_DIR = ASSETS / "portrait"
ISO_DIR = ASSETS / "iso"
ENV_DIR = ASSETS / "env"
ICON_DIR = ASSETS / "ui" / "icons"
ICON_DIR.mkdir(parents=True, exist_ok=True)

PW, PH = 120, 140

HAIR_RAMPS = [
    ("midnight violet", "deep violet", "bruised purple", "twilight lavender"), # 0 Midnight
    ("burgundy shadow", "deep burgundy", "crimson", "rust"),                   # 1 Bruise / Plum Wine
    ("warm shadow", "brass", "antique gold", "twinkle gold"),                  # 2 Burgundy/Gold
    ("plum shadow", "dusty mauve", "twilight lavender", "moon mist"),          # 3 Antique/Mist
    ("burgundy shadow", "rust", "burnt orange", "amber glow"),                 # 4 Mist/Auburn
    ("night violet", "twilight lavender", "pale lavender", "moon cream"),      # 5 Rust/Silver
    ("burgundy shadow", "deep burgundy", "dusty mauve", "pale lavender"),      # 6 Velvet Rose
    ("warm shadow", "rust", "burnt orange", "twinkle gold"),                   # 7 Lantern Copper
]

COAT_RAMPS = {
    "crimson":  ("burgundy shadow", "deep burgundy", "crimson", "burnt orange", "amber glow"),
    "gold":     ("warm shadow", "brass", "antique gold", "twinkle gold", "pale gold glint"),
    "cream":    ("warm shadow", "warm cream shade", "warm cream", "lantern cream", "moon cream"),
    "violet":   ("void", "deep violet", "night violet", "bruised purple", "pale lavender"),
    "midnight": ("void", "midnight violet", "deep violet", "night violet", "twilight lavender"),
    "burgundy": ("burgundy shadow", "deep burgundy", "crimson", "rust", "amber glow"),
}

BASE_COAT_DARK = {RGB["void"], RGB["midnight violet"], RGB["deep violet"], RGB["plum shadow"], RGB["burgundy shadow"]}
BASE_COAT_MID  = {RGB["night violet"], RGB["bruised purple"], RGB["deep burgundy"]}
BASE_COAT_HI   = {RGB["dusty plum"], RGB["dusty mauve"], RGB["crimson"], RGB["rust"]}


def shaded_ellipse(d_im: Image.Image, bbox, ramp):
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


def gen_expanded_hair():
    # Generate styles 0..9 across colors 0..7 (only creating missing or new ones: hs>=8 or hc>=6)
    for hs in range(10):
        for hc in range(8):
            bp = PORT_DIR / f"hair_back_{hs}_{hc}.png"
            fp = PORT_DIR / f"hair_front_{hs}_{hc}.png"
            if hs < 8 and hc < 6 and bp.exists() and fp.exists():
                continue
            ramp = HAIR_RAMPS[hc % len(HAIR_RAMPS)]
            back = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
            front = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
            if hs == 0:
                back.save(bp)
                front.save(fp)
                continue
            df = ImageDraw.Draw(front)
            c0, c1, c2, c3 = [rgba(c) for c in ramp]
            if hs in (1, 5):
                shaded_ellipse(back, (28, 22, 86, 88), ramp)
                shaded_ellipse(front, (36, 10, 78, 28), ramp)
                for bx in range(40, 72, 5):
                    df.polygon([(bx, 18), (bx+4, 18), (bx+2, 27)], fill=c1)
            elif hs == 2:
                shaded_ellipse(back, (30, 18, 84, 64), ramp)
                shaded_ellipse(front, (36, 10, 78, 25), ramp)
                df.rectangle([40, 20, 72, 25], fill=c1)
            elif hs == 3:
                shaded_ellipse(front, (36, 8, 78, 26), ramp)
                for bx in range(38, 74, 6):
                    df.polygon([(bx, 12), (bx+5, 8), (bx+4, 22)], fill=c2)
            elif hs == 4:
                shaded_ellipse(back, (24, 10, 44, 30), ramp)
                shaded_ellipse(back, (70, 10, 90, 30), ramp)
                shaded_ellipse(front, (38, 12, 76, 24), ramp)
            elif hs == 6:
                shaded_ellipse(front, (36, 4, 78, 24), ramp)
                df.arc([40, 6, 74, 20], 190, 350, fill=c3, width=2)
            elif hs == 7:
                shaded_ellipse(back, (30, 28, 42, 82), ramp)
                shaded_ellipse(back, (72, 28, 84, 82), ramp)
                shaded_ellipse(front, (38, 10, 76, 24), ramp)
            elif hs == 8:
                # Curly bob (soft rounded curls framing jaw)
                shaded_ellipse(back, (28, 18, 86, 66), ramp)
                shaded_ellipse(back, (25, 36, 43, 62), ramp)
                shaded_ellipse(back, (71, 36, 89, 62), ramp)
                shaded_ellipse(front, (36, 9, 78, 26), ramp)
                for bx in range(39, 74, 7):
                    df.ellipse([bx, 18, bx+6, 25], fill=c2)
            elif hs == 9:
                # Troupe waves (dramatic swept vintage waves with side cascade)
                shaded_ellipse(back, (26, 20, 88, 92), ramp)
                shaded_ellipse(front, (34, 8, 80, 26), ramp)
                df.polygon([(36, 16), (56, 14), (44, 29)], fill=c2)
                df.arc([38, 10, 76, 24], 195, 345, fill=c3, width=2)
            back.save(bp)
            front.save(fp)
    print("Generated expanded hair overlays (10 styles x 8 colors).")


def gen_expanded_makeups():
    # 8: Starlight liner (delicate gold starlight flecks & wing liner)
    im8 = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d8 = ImageDraw.Draw(im8)
    d8.line([(39, 38), (43, 37)], fill=rgba("midnight violet"), width=1)
    d8.line([(61, 37), (65, 38)], fill=rgba("midnight violet"), width=1)
    for (sx, sy) in [(37, 42), (65, 42), (41, 47), (62, 47)]:
        d8.point((sx, sy), fill=rgba("pale gold glint"))
        d8.point((sx+1, sy), fill=rgba("twinkle gold"))
    im8.save(PORT_DIR / "makeup_8.png")

    # 9: Velvet diamond (classic burgundy/plum harlequin cheek diamonds)
    im9 = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d9 = ImageDraw.Draw(im9)
    for (cx, cy) in [(40, 47), (62, 47)]:
        d9.polygon([(cx, cy-3), (cx+3, cy), (cx, cy+3), (cx-3, cy)], fill=rgba("crimson"), outline=rgba("void"))
        d9.point((cx, cy), fill=rgba("twinkle gold"))
    im9.save(PORT_DIR / "makeup_9.png")
    print("Generated expanded makeups (8, 9).")


def gen_new_wardrobe_assets():
    # 1) New coats: coat_pierrot_cape (cream/midnight), coat_brass_tailcoat (gold)
    new_coats = [
        ("coat_pierrot_cape", "cream"),
        ("coat_brass_tailcoat", "gold"),
    ]
    for g in ["m", "f"]:
        base = Image.open(PORT_DIR / f"base_{g}_t0.png").convert("RGBA")
        px_b = base.load()
        for cid, ramp_name in new_coats:
            c0, c1, c2, c3, c4 = [RGB[n] for n in COAT_RAMPS[ramp_name]]
            ov = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
            px = ov.load()
            for y in range(72, PH):
                for x in range(PW):
                    r, gr, b, a = px_b[x, y]
                    if a == 0:
                        continue
                    col = (r, gr, b)
                    if col in BASE_COAT_DARK:
                        px[x, y] = (c0 if col == RGB["void"] else c1) + (255,)
                    elif col in BASE_COAT_MID:
                        px[x, y] = c2 + (255,)
                    elif col in BASE_COAT_HI:
                        px[x, y] = c3 + (255,)
            d = ImageDraw.Draw(ov)
            if cid == "coat_brass_tailcoat":
                for by in (88, 100, 112, 124):
                    d.rectangle([50, by, 52, by+2], fill=rgba("pale gold glint"))
                    d.rectangle([60, by, 62, by+2], fill=rgba("antique gold"))
            else:
                # Moon clasp at collar for Pierrot Cape
                d.ellipse([51, 78, 59, 86], fill=rgba("deep violet"), outline=rgba("twinkle gold"))
            ov.save(PORT_DIR / f"{cid}_{g}.png")

    # 2) New hats: hat_moth_fascinator, hat_clockwork_top (portrait 120x140 + iso 68x104)
    # hat_moth_fascinator
    im_mf = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im_mf)
    d.polygon([(36, 18), (48, 8), (56, 16), (44, 22)], fill=rgba("twilight lavender"), outline=rgba("void"))
    d.polygon([(76, 18), (64, 8), (56, 16), (68, 22)], fill=rgba("twilight lavender"), outline=rgba("void"))
    d.ellipse([52, 13, 60, 21], fill=rgba("antique gold"), outline=rgba("void"))
    d.point((44, 14), fill=rgba("twinkle gold"))
    d.point((68, 14), fill=rgba("twinkle gold"))
    im_mf.save(PORT_DIR / "hat_moth_fascinator.png")

    # hat_clockwork_top
    im_ct = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im_ct)
    d.polygon([(40, 2), (74, 2), (71, 20), (43, 20)], fill=rgba("warm shadow"), outline=rgba("void"))
    d.rectangle([44, 4, 69, 18], fill=rgba("brass"))
    d.rectangle([43, 15, 71, 19], fill=rgba("antique gold"))
    d.ellipse([32, 18, 82, 25], fill=rgba("warm shadow"), outline=rgba("void"))
    d.ellipse([56, 8, 64, 16], fill=rgba("twinkle gold"), outline=rgba("void"))
    d.point((60, 12), fill=rgba("void"))
    im_ct.save(PORT_DIR / "hat_clockwork_top.png")

    # Iso hat overlays (68x104, perched around x=24..44, y=6..24 matching existing v2_hat_tophat_s.png)
    ref_hat = Image.open(ISO_DIR / "v2_hat_tophat_s.png").convert("RGBA")
    bbox = ref_hat.getbbox() or (22, 6, 46, 26)
    cx = (bbox[0] + bbox[2]) // 2
    cy = (bbox[1] + bbox[3]) // 2
    for facing in ["s", "n", "e"]:
        # Moth fascinator iso
        iso_mf = Image.new("RGBA", (68, 104), (0, 0, 0, 0))
        dm = ImageDraw.Draw(iso_mf)
        dm.polygon([(cx-10, cy+2), (cx-3, cy-6), (cx, cy), (cx-6, cy+4)], fill=rgba("twilight lavender"), outline=rgba("void"))
        dm.polygon([(cx+10, cy+2), (cx+3, cy-6), (cx, cy), (cx+6, cy+4)], fill=rgba("twilight lavender"), outline=rgba("void"))
        dm.ellipse([cx-2, cy-2, cx+2, cy+2], fill=rgba("twinkle gold"), outline=rgba("void"))
        iso_mf.save(ISO_DIR / f"v2_hat_moth_fascinator_{facing}.png")

        # Clockwork top hat iso
        iso_ct = Image.new("RGBA", (68, 104), (0, 0, 0, 0))
        dc = ImageDraw.Draw(iso_ct)
        dc.rectangle([cx-7, cy-8, cx+7, cy+3], fill=rgba("brass"), outline=rgba("void"))
        dc.rectangle([cx-10, cy+2, cx+10, cy+5], fill=rgba("warm shadow"), outline=rgba("void"))
        dc.rectangle([cx-7, cy, cx+7, cy+2], fill=rgba("twinkle gold"))
        iso_ct.save(ISO_DIR / f"v2_hat_clockwork_top_{facing}.png")

    # 3) New accessories: acc_tear_pendant, acc_pocket_watch, acc_lace_shawl, acc_moon_ribbon
    im_tp = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im_tp)
    d.line([(46, 68), (55, 80), (64, 68)], fill=rgba("moon mist"))
    d.polygon([(55, 78), (58, 84), (55, 88), (52, 84)], fill=rgba("tear blue"), outline=rgba("void"))
    d.point((55, 82), fill=rgba("moon cream"))
    im_tp.save(PORT_DIR / "acc_tear_pendant.png")

    im_pw = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im_pw)
    d.arc([48, 80, 74, 104], 10, 170, fill=rgba("antique gold"), width=1)
    d.ellipse([66, 92, 76, 102], fill=rgba("antique gold"), outline=rgba("void"))
    d.ellipse([68, 94, 74, 100], fill=rgba("lantern cream"))
    d.line([(71, 97), (71, 95)], fill=rgba("void"))
    d.line([(71, 97), (73, 97)], fill=rgba("void"))
    im_pw.save(PORT_DIR / "acc_pocket_watch.png")

    im_ls = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im_ls)
    d.polygon([(30, 68), (82, 68), (78, 86), (34, 86)], fill=rgba("deep burgundy"), outline=rgba("void"))
    for x in range(36, 77, 4):
        d.point((x, 84), fill=rgba("moon cream"))
        d.point((x+1, 74), fill=rgba("crimson"))
    im_ls.save(PORT_DIR / "acc_lace_shawl.png")

    im_mr = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
    d = ImageDraw.Draw(im_mr)
    d.polygon([(44, 70), (54, 74), (44, 79)], fill=rgba("bruised purple"), outline=rgba("void"))
    d.polygon([(64, 70), (54, 74), (64, 79)], fill=rgba("bruised purple"), outline=rgba("void"))
    d.arc([51, 71, 57, 77], 30, 260, fill=rgba("twinkle gold"), width=2)
    im_mr.save(PORT_DIR / "acc_moon_ribbon.png")

    # 4) 16x16 UI icons for all 10 new items
    icon_specs = {
        "coat_pierrot_cape":   ("coat", "warm cream", "twinkle gold"),
        "coat_brass_tailcoat": ("coat", "antique gold", "pale gold glint"),
        "bot_star_trousers":   ("bot",  "deep violet", "twinkle gold"),
        "bot_velvet_skirt":    ("bot",  "crimson", "antique gold"),
        "hat_moth_fascinator": ("hat",  "twilight lavender", "twinkle gold"),
        "hat_clockwork_top":   ("hat",  "brass", "twinkle gold"),
        "acc_tear_pendant":    ("acc",  "tear blue", "moon cream"),
        "acc_pocket_watch":    ("acc",  "antique gold", "lantern cream"),
        "acc_lace_shawl":      ("acc",  "deep burgundy", "moon cream"),
        "acc_moon_ribbon":     ("acc",  "bruised purple", "twinkle gold"),
    }
    for iid, (kind, c_main, c_acc) in icon_specs.items():
        ic = Image.new("RGBA", (16, 16), (0, 0, 0, 0))
        d = ImageDraw.Draw(ic)
        if kind == "coat":
            d.polygon([(3, 3), (12, 3), (14, 13), (1, 13)], fill=rgba(c_main), outline=rgba("void"))
            d.line([(8, 4), (8, 12)], fill=rgba(c_acc))
        elif kind == "bot":
            d.polygon([(3, 3), (12, 3), (13, 13), (9, 13), (8, 8), (7, 13), (2, 13)], fill=rgba(c_main), outline=rgba("void"))
            d.point((5, 7), fill=rgba(c_acc))
            d.point((10, 9), fill=rgba(c_acc))
        elif kind == "hat":
            d.rectangle([4, 3, 11, 10], fill=rgba(c_main), outline=rgba("void"))
            d.rectangle([2, 10, 13, 12], fill=rgba("midnight violet"), outline=rgba("void"))
            d.line([(5, 9), (10, 9)], fill=rgba(c_acc))
        else:
            d.ellipse([4, 4, 11, 11], fill=rgba(c_main), outline=rgba("void"))
            d.ellipse([6, 6, 9, 9], fill=rgba(c_acc))
        ic.save(ICON_DIR / f"{iid}.png")
    print("Generated 10 new wardrobe items' portraits, iso hats & icons.")


def gen_new_decor_and_props():
    # Inspect bounding boxes of existing decor assets so new ones sit cleanly in the exact same spots!
    def bbox_of(name):
        p = ENV_DIR / name
        if p.exists():
            return Image.open(p).convert("RGBA").getbbox()
        return None

    b_curt = bbox_of("decor_curtains_velvet.png") or (20, 60, 196, 175)
    b_rug  = bbox_of("decor_rug_crescent.png") or (56, 268, 160, 344)
    b_cush = bbox_of("decor_cushions_moons.png") or (24, 240, 90, 290)
    b_shlf = bbox_of("decor_shelf_bottles.png") or (124, 116, 194, 168)
    print("Decor bboxes:", {"curtains": b_curt, "rug": b_rug, "cushions": b_cush, "shelf": b_shlf})

    # Recolor/embellish existing decor templates for crisp pixel consistency
    def recolor_decor(src_name, dst_name, tint_map, dots=None):
        im = Image.open(ENV_DIR / src_name).convert("RGBA")
        px = im.load()
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a == 0:
                    continue
                if (r, g, b) in tint_map:
                    px[x, y] = tint_map[(r, g, b)] + (a,)
        if dots:
            d = ImageDraw.Draw(im)
            for (dx, dy, col) in dots:
                d.point((dx, dy), fill=rgba(col))
        im.save(ENV_DIR / dst_name)

    # Curtains: moonlace (pale lavender/moon cream) & troupe_banner (antique gold/deep violet)
    recolor_decor("decor_curtains_velvet.png", "decor_curtains_moonlace.png", {
        RGB["deep burgundy"]: RGB["night violet"],
        RGB["crimson"]: RGB["twilight lavender"],
        RGB["burgundy shadow"]: RGB["deep violet"],
        RGB["rust"]: RGB["pale lavender"],
    })
    recolor_decor("decor_curtains_stars.png", "decor_curtains_troupe_banner.png", {
        RGB["deep violet"]: RGB["deep burgundy"],
        RGB["night violet"]: RGB["crimson"],
        RGB["bruised purple"]: RGB["antique gold"],
    })

    # Rug: starlight (deep violet + twinkle gold) & velvet_patch (crimson + antique gold)
    recolor_decor("decor_rug_crescent.png", "decor_rug_starlight.png", {
        RGB["deep burgundy"]: RGB["deep violet"],
        RGB["crimson"]: RGB["bruised purple"],
        RGB["rust"]: RGB["twilight lavender"],
    })
    recolor_decor("decor_rug_runner.png", "decor_rug_velvet_patch.png", {
        RGB["rust"]: RGB["crimson"],
        RGB["burnt orange"]: RGB["antique gold"],
        RGB["warm shadow"]: RGB["deep burgundy"],
    })

    # Cushions: velvet_gold & moth_silk
    recolor_decor("decor_cushions_moons.png", "decor_cushions_velvet_gold.png", {
        RGB["deep violet"]: RGB["deep burgundy"],
        RGB["bruised purple"]: RGB["crimson"],
        RGB["twilight lavender"]: RGB["antique gold"],
    })
    recolor_decor("decor_cushions_stars.png", "decor_cushions_moth_silk.png", {
        RGB["deep burgundy"]: RGB["night violet"],
        RGB["crimson"]: RGB["twilight lavender"],
        RGB["rust"]: RGB["moon mist"],
    })

    # Shelf: musicbox & troupe_relics
    recolor_decor("decor_shelf_bottles.png", "decor_shelf_musicbox.png", {
        RGB["tear blue"]: RGB["antique gold"],
        RGB["twilight lavender"]: RGB["amber glow"],
    })
    recolor_decor("decor_shelf_curios.png", "decor_shelf_troupe_relics.png", {
        RGB["bruised purple"]: RGB["crimson"],
        RGB["twilight lavender"]: RGB["twinkle gold"],
    })

    # Prop: Antique Keepsake Chest & Troupe Ledger (32x32) for Second Cart discovery beat
    chest = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(chest)
    d.ellipse([3, 23, 29, 30], fill=(11, 8, 22, 180))
    d.rectangle([5, 11, 27, 26], fill=rgba("deep burgundy"), outline=rgba("void"))
    d.rectangle([6, 12, 26, 16], fill=rgba("crimson"))
    d.rectangle([5, 16, 27, 18], fill=rgba("brass"), outline=rgba("void"))
    d.rectangle([14, 15, 18, 20], fill=rgba("twinkle gold"), outline=rgba("void"))
    d.point((16, 17), fill=rgba("void"))
    # Open cream ledger corner peeking on top
    d.polygon([(8, 8), (22, 7), (24, 12), (9, 12)], fill=rgba("lantern cream"), outline=rgba("void"))
    d.line([(11, 10), (20, 9)], fill=rgba("warm shadow"))
    chest.save(ENV_DIR / "prop_ledger_chest.png")
    print("Generated 8 new decor overlays + prop_ledger_chest.png.")


if __name__ == "__main__":
    gen_expanded_hair()
    gen_expanded_makeups()
    gen_new_wardrobe_assets()
    gen_new_decor_and_props()
