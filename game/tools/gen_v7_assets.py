#!/usr/bin/env python3
"""Generate Sad Clown v0.7 pixel-art assets and celesta music-box bell chimes."""
import math
import struct
import wave
from pathlib import Path
from PIL import Image, ImageDraw

GAME_DIR = Path("/workspace/projects/sad-clown/game")
PORTRAIT_DIR = GAME_DIR / "assets/portrait"
ICON_DIR = GAME_DIR / "assets/ui/icons"
ENV_DIR = GAME_DIR / "assets/env"
AUDIO_DIR = GAME_DIR / "assets/audio"

# Locked 29-color Archadia Twilight Palette
C = {
    "void": (11, 8, 22, 255),
    "midnight": (23, 17, 43, 255),
    "deep": (36, 26, 64, 255),
    "night": (50, 36, 84, 255),
    "bruised": (68, 48, 106, 255),
    "plum": (92, 67, 127, 255),
    "twilight": (126, 102, 160, 255),
    "pale": (168, 149, 196, 255),
    "mist": (207, 195, 226, 255),
    "plum_shadow": (58, 36, 72, 255),
    "burgundy_shadow": (46, 19, 34, 255),
    "burgundy": (85, 32, 58, 255),
    "crimson": (126, 46, 66, 255),
    "rust": (163, 74, 60, 255),
    "burnt": (201, 110, 58, 255),
    "amber": (233, 162, 90, 255),
    "warm_shadow": (90, 64, 54, 255),
    "cream_shade": (142, 98, 80, 255),
    "warm_cream": (194, 148, 122, 255),
    "lantern": (236, 201, 164, 255),
    "mauve": (110, 74, 114, 255),
    "moon": (233, 223, 200, 255),
    "paint": (189, 179, 198, 255),
    "nose": (158, 59, 69, 255),
    "tear": (110, 134, 184, 255),
    "brass": (140, 106, 51, 255),
    "gold": (194, 154, 78, 255),
    "twinkle": (235, 203, 122, 255),
    "glint": (248, 233, 184, 255),
}
TRANSP = (0, 0, 0, 0)


def outline_sprite(img: Image.Image, col=C["void"]) -> Image.Image:
    w, h = img.size
    src = img.load()
    out = img.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 200:
                        dst[x, y] = col
                        break
    return out


def gen_patchwork_dye_masks():
    """Extract y >= 74 torso/coat pixels from base_{f,m}_t0.png so starter coat can be dyed cleanly."""
    for g in ("f", "m"):
        base = Image.open(PORTRAIT_DIR / f"base_{g}_t0.png").convert("RGBA")
        out = Image.new("RGBA", base.size, TRANSP)
        px_in = base.load()
        px_out = out.load()
        for y in range(74, base.height):
            for x in range(base.width):
                r, gr, b, a = px_in[x, y]
                if a > 10:
                    px_out[x, y] = (r, gr, b, a)
        out.save(PORTRAIT_DIR / f"coat_patchwork_dye_{g}.png")
    print("Generated coat_patchwork_dye_{f,m}.png")


def gen_accessories_portrait():
    """Generate 6 crisp 120x140 portrait accessory overlays."""
    # 1. acc_monocle — Crescent Monocle (over right eye x=56..70, y=33..47 + hanging gold chain)
    im = Image.new("RGBA", (120, 140), TRANSP)
    d = ImageDraw.Draw(im)
    # Soft pale-mist lens tint
    d.ellipse([58, 35, 68, 45], fill=(207, 195, 226, 72))
    # Gilded monocle rim
    d.ellipse([57, 34, 69, 46], outline=C["gold"], width=2)
    d.arc([58, 35, 68, 45], start=200, end=330, fill=C["glint"], width=1)
    # Tiny crescent accent at outer edge
    d.ellipse([67, 37, 72, 43], fill=C["twinkle"])
    d.ellipse([69, 38, 73, 42], fill=TRANSP)
    # Delicate gold chain draping from temple to collar
    chain_pts = [(70, 42), (73, 48), (75, 56), (76, 65), (75, 74), (72, 82)]
    for i in range(len(chain_pts) - 1):
        d.line([chain_pts[i], chain_pts[i + 1]], fill=C["brass"], width=1)
    for px, py in chain_pts[::2]:
        d.point((px, py), fill=C["twinkle"])
    im = outline_sprite(im, C["void"])
    im.save(PORTRAIT_DIR / "acc_monocle.png")

    # 2. acc_lantern_brooch — Lantern Lapel Brooch (warm glowing brass lantern pin on right lapel)
    im = Image.new("RGBA", (120, 140), TRANSP)
    d = ImageDraw.Draw(im)
    # Brass lantern cap & ring
    d.rectangle([66, 80, 74, 82], fill=C["gold"])
    d.point((70, 79), fill=C["twinkle"])
    # Warm glowing glass chamber
    d.rectangle([67, 83, 73, 91], fill=C["amber"])
    d.rectangle([68, 84, 72, 90], fill=C["glint"])
    d.line([(70, 83), (70, 91)], fill=C["brass"])
    # Lantern base & tiny burgundy ribbon tail
    d.rectangle([66, 92, 74, 94], fill=C["gold"])
    d.polygon([(68, 94), (66, 99), (70, 97)], fill=C["crimson"])
    d.polygon([(72, 94), (74, 99), (70, 97)], fill=C["burgundy"])
    im = outline_sprite(im, C["void"])
    im.save(PORTRAIT_DIR / "acc_lantern_brooch.png")

    # 3. acc_capelet — Velvet Opera Capelet (deep burgundy velvet shoulder mantle + gold clasp & trim)
    im = Image.new("RGBA", (120, 140), TRANSP)
    d = ImageDraw.Draw(im)
    # Left & right velvet shoulder drapes (keeps center ruff visible!)
    d.polygon([(22, 78), (48, 76), (52, 86), (34, 118), (15, 112)], fill=C["burgundy"])
    d.polygon([(98, 78), (72, 76), (68, 86), (86, 118), (105, 112)], fill=C["burgundy"])
    # Shaded velvet folds
    d.polygon([(22, 78), (34, 84), (24, 114), (15, 112)], fill=C["burgundy_shadow"])
    d.polygon([(98, 78), (86, 84), (96, 114), (105, 112)], fill=C["burgundy_shadow"])
    # Crimson highlight crest
    d.line([(30, 82), (24, 108)], fill=C["crimson"], width=2)
    d.line([(90, 82), (96, 108)], fill=C["crimson"], width=2)
    # Gold braided trim along bottom & inner edges
    d.line([(16, 111), (34, 117), (51, 86)], fill=C["gold"], width=2)
    d.line([(104, 111), (86, 117), (69, 86)], fill=C["gold"], width=2)
    # Ornate center collar chain & crescent clasp
    d.line([(50, 82), (60, 85), (70, 82)], fill=C["twinkle"], width=2)
    d.ellipse([57, 81, 63, 87], fill=C["gold"])
    d.point((60, 83), fill=C["glint"])
    im = outline_sprite(im, C["void"])
    im.save(PORTRAIT_DIR / "acc_capelet.png")

    # 4. acc_star_pins — Starlight Collar Pins (twin golden star brooches linked by delicate collar chain)
    im = Image.new("RGBA", (120, 140), TRANSP)
    d = ImageDraw.Draw(im)
    # Delicate dipping chain connecting left & right collar points
    for i in range(0, 29):
        x = 46 + i
        t = (i - 14) / 14.0
        y = int(85 + (1.0 - t * t) * 7)
        d.point((x, y), fill=C["twinkle"] if i % 2 == 0 else C["brass"])
    # Twin 4-point star pins at (45, 84) and (75, 84)
    for cx, cy in ((45, 84), (75, 84)):
        d.polygon([(cx, cy - 5), (cx + 2, cy - 2), (cx + 5, cy), (cx + 2, cy + 2),
                   (cx, cy + 5), (cx - 2, cy + 2), (cx - 5, cy), (cx - 2, cy - 2)], fill=C["gold"])
        d.line([(cx, cy - 4), (cx, cy + 4)], fill=C["twinkle"])
        d.line([(cx - 4, cy), (cx + 4, cy)], fill=C["twinkle"])
        d.point((cx, cy), fill=C["glint"])
    im = outline_sprite(im, C["void"])
    im.save(PORTRAIT_DIR / "acc_star_pins.png")

    # 5. acc_chain — Gilded Pocket Chain (double-swag antique gold fob chain & crescent charm across waistcoat)
    im = Image.new("RGBA", (120, 140), TRANSP)
    d = ImageDraw.Draw(im)
    # Upper swag
    for i in range(0, 35):
        x = 43 + i
        t = (i - 17) / 17.0
        y = int(98 + (1.0 - t * t) * 10)
        d.point((x, y), fill=C["gold"] if i % 2 == 0 else C["brass"])
        d.point((x, y + 1), fill=C["twinkle"] if i % 3 == 0 else C["gold"])
    # Lower swag
    for i in range(0, 29):
        x = 47 + i
        t = (i - 14) / 14.0
        y = int(103 + (1.0 - t * t) * 13)
        d.point((x, y), fill=C["brass"] if i % 2 == 0 else C["gold"])
    # Center dangling brass crescent fob charm
    d.line([(60, 108), (60, 118)], fill=C["twinkle"])
    d.ellipse([56, 118, 64, 126], fill=C["gold"])
    d.ellipse([58, 119, 64, 125], fill=C["midnight"])
    d.point((58, 121), fill=C["glint"])
    im = outline_sprite(im, C["void"])
    im.save(PORTRAIT_DIR / "acc_chain.png")

    # 6. acc_moth_pin — Midnight Moth Hairpin (velvet-violet twilight moth perched near right temple/hair)
    im = Image.new("RGBA", (120, 140), TRANSP)
    d = ImageDraw.Draw(im)
    cx, cy = 74, 24
    # Upper wings
    d.polygon([(cx, cy), (cx - 10, cy - 8), (cx - 12, cy - 1), (cx - 3, cy + 3)], fill=C["plum"])
    d.polygon([(cx, cy), (cx + 10, cy - 7), (cx + 12, cy), (cx + 3, cy + 3)], fill=C["plum"])
    # Lower wings
    d.polygon([(cx - 1, cy + 2), (cx - 9, cy + 5), (cx - 6, cy + 10), (cx - 1, cy + 6)], fill=C["bruised"])
    d.polygon([(cx + 1, cy + 2), (cx + 9, cy + 5), (cx + 6, cy + 10), (cx + 1, cy + 6)], fill=C["bruised"])
    # Golden eye-spots & moon highlights on wings
    d.ellipse([cx - 9, cy - 5, cx - 5, cy - 1], fill=C["twinkle"])
    d.ellipse([cx + 5, cy - 4, cx + 9, cy], fill=C["twinkle"])
    d.point((cx - 7, cy - 3), fill=C["glint"])
    d.point((cx + 7, cy - 2), fill=C["glint"])
    # Moth body & feathery gold antennae
    d.rectangle([cx - 1, cy - 3, cx + 1, cy + 6], fill=C["midnight"])
    d.line([(cx - 1, cy - 3), (cx - 4, cy - 8)], fill=C["gold"])
    d.line([(cx + 1, cy - 3), (cx + 4, cy - 8)], fill=C["gold"])
    im = outline_sprite(im, C["void"])
    im.save(PORTRAIT_DIR / "acc_moth_pin.png")
    print("Generated 6 portrait accessories (120x140)")


def gen_accessories_icons():
    """Generate 6 crisp 24x24 UI icons for the new Atelier accessories."""
    # 1. acc_monocle
    im = Image.new("RGBA", (24, 24), TRANSP)
    d = ImageDraw.Draw(im)
    d.ellipse([5, 4, 17, 16], fill=(207, 195, 226, 90))
    d.ellipse([4, 3, 18, 17], outline=C["gold"], width=2)
    d.arc([6, 5, 16, 15], start=200, end=330, fill=C["glint"], width=1)
    d.line([(17, 13), (20, 17), (19, 21)], fill=C["twinkle"], width=1)
    outline_sprite(im).save(ICON_DIR / "acc_monocle.png")

    # 2. acc_lantern_brooch
    im = Image.new("RGBA", (24, 24), TRANSP)
    d = ImageDraw.Draw(im)
    d.rectangle([8, 4, 16, 6], fill=C["gold"])
    d.point((12, 3), fill=C["twinkle"])
    d.rectangle([8, 7, 16, 16], fill=C["amber"])
    d.rectangle([10, 8, 14, 15], fill=C["glint"])
    d.line([(12, 7), (12, 16)], fill=C["brass"])
    d.rectangle([8, 17, 16, 19], fill=C["gold"])
    d.polygon([(9, 19), (7, 22), (12, 21)], fill=C["crimson"])
    d.polygon([(15, 19), (17, 22), (12, 21)], fill=C["burgundy"])
    outline_sprite(im).save(ICON_DIR / "acc_lantern_brooch.png")

    # 3. acc_capelet
    im = Image.new("RGBA", (24, 24), TRANSP)
    d = ImageDraw.Draw(im)
    d.polygon([(4, 19), (6, 7), (12, 6), (18, 7), (20, 19), (14, 17), (12, 10), (10, 17)], fill=C["burgundy"])
    d.line([(5, 18), (10, 16), (12, 10), (14, 16), (19, 18)], fill=C["gold"], width=1)
    d.ellipse([10, 6, 14, 10], fill=C["twinkle"])
    outline_sprite(im).save(ICON_DIR / "acc_capelet.png")

    # 4. acc_star_pins
    im = Image.new("RGBA", (24, 24), TRANSP)
    d = ImageDraw.Draw(im)
    d.arc([5, 10, 19, 20], start=0, end=180, fill=C["brass"], width=1)
    for cx, cy in ((6, 11), (18, 11)):
        d.polygon([(cx, cy - 5), (cx + 2, cy - 2), (cx + 5, cy), (cx + 2, cy + 2),
                   (cx, cy + 5), (cx - 2, cy + 2), (cx - 5, cy), (cx - 2, cy - 2)], fill=C["gold"])
        d.point((cx, cy), fill=C["glint"])
    outline_sprite(im).save(ICON_DIR / "acc_star_pins.png")

    # 5. acc_chain
    im = Image.new("RGBA", (24, 24), TRANSP)
    d = ImageDraw.Draw(im)
    d.arc([3, 4, 21, 15], start=10, end=170, fill=C["gold"], width=2)
    d.arc([5, 7, 19, 18], start=15, end=165, fill=C["brass"], width=1)
    d.ellipse([9, 14, 15, 20], fill=C["twinkle"])
    d.ellipse([11, 15, 15, 19], fill=C["midnight"])
    outline_sprite(im).save(ICON_DIR / "acc_chain.png")

    # 6. acc_moth_pin
    im = Image.new("RGBA", (24, 24), TRANSP)
    d = ImageDraw.Draw(im)
    d.polygon([(12, 11), (3, 5), (2, 12), (9, 14)], fill=C["plum"])
    d.polygon([(12, 11), (21, 5), (22, 12), (15, 14)], fill=C["plum"])
    d.polygon([(11, 13), (5, 16), (8, 20), (11, 16)], fill=C["bruised"])
    d.polygon([(13, 13), (19, 16), (16, 20), (13, 16)], fill=C["bruised"])
    d.ellipse([5, 8, 8, 11], fill=C["twinkle"])
    d.ellipse([16, 8, 19, 11], fill=C["twinkle"])
    d.rectangle([11, 8, 13, 17], fill=C["midnight"])
    d.line([(11, 8), (9, 4)], fill=C["gold"])
    d.line([(13, 8), (15, 4)], fill=C["gold"])
    outline_sprite(im).save(ICON_DIR / "acc_moth_pin.png")
    print("Generated 6 accessory UI icons (24x24)")


def gen_new_makeups():
    """Generate makeup_10.png (Crescent Tears) and makeup_11.png (Gilded Harlequin)."""
    # 10: Crescent Tears — delicate silver-gold crescent moons under both eyes
    im = Image.new("RGBA", (120, 140), TRANSP)
    d = ImageDraw.Draw(im)
    # Left under-eye crescent (x=38..43, y=44..49)
    d.ellipse([38, 44, 43, 49], fill=C["mist"])
    d.ellipse([40, 44, 44, 48], fill=TRANSP)
    d.point((39, 48), fill=C["twinkle"])
    # Right under-eye crescent (x=60..65, y=44..49)
    d.ellipse([60, 44, 65, 49], fill=C["mist"])
    d.ellipse([59, 44, 63, 48], fill=TRANSP)
    d.point((64, 48), fill=C["twinkle"])
    # Subtle star glint dot beneath each crescent
    d.point((40, 51), fill=C["glint"])
    d.point((63, 51), fill=C["glint"])
    im.save(PORTRAIT_DIR / "makeup_10.png")

    # 11: Gilded Harlequin — antique gold diamond accents & soft twilight rose blush
    im = Image.new("RGBA", (120, 140), TRANSP)
    d = ImageDraw.Draw(im)
    # Soft blush dots on cheekbones
    d.ellipse([34, 46, 39, 49], fill=(158, 59, 69, 130))
    d.ellipse([64, 46, 69, 49], fill=(158, 59, 69, 130))
    # Antique gold harlequin diamonds under & above both eyes
    for cx in (41, 62):
        # Under-eye diamond
        d.polygon([(cx, 44), (cx + 2, 47), (cx, 50), (cx - 2, 47)], fill=C["gold"])
        d.point((cx, 47), fill=C["glint"])
        # Delicate upper brow dot
        d.point((cx, 35), fill=C["twinkle"])
    im.save(PORTRAIT_DIR / "makeup_11.png")
    print("Generated makeup_10.png and makeup_11.png")


def gen_music_box_prop():
    """Generate gilded twilight music box booth prop (36x42) for Lantern Midway."""
    im = Image.new("RGBA", (36, 42), TRANSP)
    d = ImageDraw.Draw(im)
    # Velvet-draped wooden pedestal stand
    d.rectangle([6, 22, 30, 39], fill=C["burgundy"])
    d.rectangle([8, 24, 28, 37], fill=C["burgundy_shadow"])
    d.line([(6, 23), (30, 23)], fill=C["gold"], width=2)
    d.line([(6, 38), (30, 38)], fill=C["brass"], width=1)
    # Ornate gilded brass music box chest on top
    d.rectangle([7, 13, 29, 22], fill=C["deep"])
    d.rectangle([7, 13, 29, 22], outline=C["gold"], width=1)
    # Open velvet lid with crescent moon emblem
    d.polygon([(7, 13), (11, 5), (25, 5), (29, 13)], fill=C["midnight"])
    d.line([(7, 13), (11, 5), (25, 5), (29, 13)], fill=C["gold"], width=1)
    d.ellipse([15, 7, 21, 13], fill=C["twinkle"])
    d.ellipse([17, 7, 22, 12], fill=C["midnight"])
    # 4 tiny glowing musical bells inside the open box
    for bx, col in ((10, C["twilight"]), (15, C["amber"]), (20, C["crimson"]), (25, C["glint"])):
        d.rectangle([bx, 15, bx + 2, 19], fill=col)
        d.point((bx + 1, 15), fill=C["glint"])
    # Brass wind-up key on right side
    d.line([(29, 17), (33, 17)], fill=C["gold"], width=2)
    d.ellipse([32, 14, 35, 20], outline=C["twinkle"], width=1)
    outline_sprite(im).save(ENV_DIR / "prop_music_box.png")
    print("Generated prop_music_box.png")


def gen_bell_sfx():
    """Synthesize 4 lush celesta/music-box bell chimes tuned to Dm9 (D5, F5, A5, E6)."""
    sr = 22050
    notes = [
        ("sfx_bell_0.wav", 587.33),   # D5 (MOON)
        ("sfx_bell_1.wav", 698.46),   # F5 (LANTERN)
        ("sfx_bell_2.wav", 880.00),   # A5 (ROSE)
        ("sfx_bell_3.wav", 1318.51),  # E6 (STAR)
    ]
    dur = 0.72
    n_samples = int(sr * dur)
    for fname, hz in notes:
        frames = bytearray()
        for i in range(n_samples):
            t = i / sr
            attack = 1.0 - math.exp(-t * 220.0)
            env = attack * math.exp(-t * 4.8)
            # Celesta / brass music box tine harmonics + shimmer
            s = (
                1.00 * math.sin(2.0 * math.pi * hz * t)
                + 0.34 * math.sin(2.0 * math.pi * hz * 2.0 * t) * math.exp(-t * 3.8)
                + 0.14 * math.sin(2.0 * math.pi * hz * 3.0 * t) * math.exp(-t * 6.5)
                + 0.08 * math.sin(2.0 * math.pi * hz * 4.0 * t) * math.exp(-t * 9.0)
                + 0.05 * math.sin(2.0 * math.pi * hz * 6.2 * t) * math.exp(-t * 16.0)
            )
            val = max(-0.95, min(0.95, s * env * 0.42))
            frames += struct.pack("<h", int(val * 32767))
        out_path = AUDIO_DIR / fname
        with wave.open(str(out_path), "wb") as wf:
            wf.setnchannels(1)
            wf.setsampwidth(2)
            wf.setframerate(sr)
            wf.writeframes(bytes(frames))
    print("Generated 4 celesta bell chimes (sfx_bell_0..3.wav)")


if __name__ == "__main__":
    gen_patchwork_dye_masks()
    gen_accessories_portrait()
    gen_accessories_icons()
    gen_new_makeups()
    gen_music_box_prop()
    gen_bell_sfx()
    print("All v0.7 assets & audio generated successfully!")
