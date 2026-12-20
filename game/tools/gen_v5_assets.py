import json
import math
from pathlib import Path
from PIL import Image, ImageDraw

GAME_DIR = Path("/workspace/projects/sad-clown/game")
WEB_DIR = Path("/workspace/projects/sad-clown/web-export")
WEB_DIR.mkdir(parents=True, exist_ok=True)

with open(GAME_DIR / "data/catalog.json", "r") as f:
    PAL_HEX = json.load(f)["palette"]

def rgb(name: str, a: int = 255):
    h = PAL_HEX[name]
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

C = {k: rgb(k) for k in PAL_HEX}
TRANSP = (0, 0, 0, 0)

def outline_sprite(img: Image.Image, col=None) -> Image.Image:
    if col is None:
        col = C["void"]
    w, h = img.size
    src = img.load()
    out = img.copy()
    dst = out.load()
    for y in range(h):
        for x in range(w):
            if src[x, y][3] == 0:
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < w and 0 <= ny < h and src[nx, ny][3] > 0:
                        dst[x, y] = col
                        break
    return out

def draw_star(d: ImageDraw.ImageDraw, cx: int, cy: int, r: int, col):
    d.line([(cx - r, cy), (cx + r, cy)], fill=col)
    d.line([(cx, cy - r), (cx, cy + r)], fill=col)
    d.point((cx, cy), fill=C["glint"])

def gen_starlight_gala_coats():
    """Recolor opera coat silhouette into deep velvet indigo/burgundy with gold starlight trim."""
    for g in ["f", "m"]:
        src = Image.open(GAME_DIR / f"assets/portrait/coat_opera_{g}.png").convert("RGBA")
        w, h = src.size
        out = Image.new("RGBA", (w, h), TRANSP)
        sp = src.load()
        op = out.load()
        # Map opera coat luminance into rich Starlight Gala velvet indigo -> plum -> burgundy -> antique gold trim
        for y in range(h):
            for x in range(w):
                r, gr, b, a = sp[x, y]
                if a == 0:
                    continue
                lum = 0.299 * r + 0.587 * gr + 0.114 * b
                # Detect warm gold accents in source (high R+G, lower B)
                if r > 170 and gr > 130 and b < 130:
                    op[x, y] = C["twinkle"] if lum > 175 else C["gold"]
                elif lum < 30:
                    op[x, y] = C["void"]
                elif lum < 56:
                    op[x, y] = C["midnight"]
                elif lum < 84:
                    op[x, y] = C["deep"]
                elif lum < 118:
                    op[x, y] = C["burgundy"] if ((x + y) % 5 == 0) else C["night"]
                elif lum < 155:
                    op[x, y] = C["plum"]
                else:
                    op[x, y] = C["twinkle"]
        # Add subtle gold starlight trim sparkles along lapels/hem
        d = ImageDraw.Draw(out)
        sparkles = [(44, 88), (75, 92), (52, 114), (69, 118), (42, 128), (78, 126)]
        for sx, sy in sparkles:
            if 0 <= sx < w and 0 <= sy < h and sp[sx, sy][3] > 0:
                d.point((sx, sy), fill=C["glint"])
                if sx + 1 < w and sp[sx + 1, sy][3] > 0:
                    d.point((sx + 1, sy), fill=C["gold"])
                if sx - 1 >= 0 and sp[sx - 1, sy][3] > 0:
                    d.point((sx - 1, sy), fill=C["gold"])
        out.save(GAME_DIR / f"assets/portrait/coat_starlight_gala_{g}.png")
    print("Generated coat_starlight_gala_{f,m}.png")

def gen_starlight_crown_portrait():
    """Delicate gilded crescent-and-star circus crown (120x140 portrait overlay)."""
    img = Image.new("RGBA", (120, 140), TRANSP)
    d = ImageDraw.Draw(img)
    # Velvet burgundy inner crown band (x: 42..78, y: 15..23)
    d.rectangle([42, 17, 78, 22], fill=C["burgundy"])
    # Gilded base band
    d.rectangle([40, 20, 80, 23], fill=C["gold"])
    d.line([(41, 20), (79, 20)], fill=C["twinkle"])
    d.line([(41, 23), (79, 23)], fill=C["brass"])
    # Five delicate golden crown spires with star tips
    spires = [(43, 12), (51, 9), (60, 5), (69, 9), (77, 12)]
    for sx, sy in spires:
        d.polygon([(sx - 3, 20), (sx, sy), (sx + 3, 20)], fill=C["gold"])
        d.line([(sx, sy), (sx, 20)], fill=C["twinkle"])
        d.point((sx, sy - 1), fill=C["glint"])
    # Center gilded crescent moon above middle spire
    d.ellipse([56, 7, 64, 15], fill=C["glint"])
    d.ellipse([58, 7, 65, 14], fill=C["night"])
    # Tiny burgundy & moon gems along band
    for gx in [46, 53, 60, 67, 74]:
        d.rectangle([gx - 1, 21, gx, 22], fill=C["glint"] if gx == 60 else C["crimson"])
    img = outline_sprite(img, C["void"])
    img.save(GAME_DIR / "assets/portrait/hat_starlight_crown.png")
    print("Generated hat_starlight_crown.png")

def gen_starlight_crown_iso():
    """68x104 isometric walking hat overlays (s, n, e) aligned to x:24..45, y:6..17."""
    for facing in ["s", "n", "e"]:
        img = Image.new("RGBA", (68, 104), TRANSP)
        d = ImageDraw.Draw(img)
        if facing == "e":
            # Slightly narrower profile for side view
            d.rectangle([27, 13, 42, 16], fill=C["gold"])
            d.line([(28, 13), (41, 13)], fill=C["twinkle"])
            for sx, sy in [(29, 9), (34, 6), (40, 9)]:
                d.polygon([(sx - 2, 13), (sx, sy), (sx + 2, 13)], fill=C["gold"])
                d.point((sx, sy), fill=C["glint"])
        else:
            d.rectangle([25, 13, 44, 16], fill=C["gold"])
            d.line([(26, 13), (43, 13)], fill=C["twinkle"])
            for sx, sy in [(27, 9), (31, 8), (35, 5), (39, 8), (42, 9)]:
                d.polygon([(sx - 2, 13), (sx, sy), (sx + 2, 13)], fill=C["gold"])
                d.point((sx, sy), fill=C["glint"])
            if facing == "s":
                d.point((35, 14), fill=C["crimson"])
                d.point((30, 14), fill=C["glint"])
                d.point((40, 14), fill=C["glint"])
        img = outline_sprite(img, C["void"])
        img.save(GAME_DIR / f"assets/iso/v2_hat_starlight_crown_{facing}.png")
    print("Generated v2_hat_starlight_crown_{s,n,e}.png")

def gen_icons():
    """16x16 icons for coat_starlight_gala, hat_starlight_crown, and 3 companions."""
    # Starlight Gala Coat icon
    im = Image.new("RGBA", (16, 16), TRANSP)
    d = ImageDraw.Draw(im)
    d.polygon([(5, 2), (10, 2), (13, 5), (12, 14), (3, 14), (2, 5)], fill=C["night"])
    d.polygon([(6, 2), (9, 2), (8, 8), (7, 8)], fill=C["burgundy"])
    d.line([(5, 3), (7, 9)], fill=C["gold"])
    d.line([(10, 3), (8, 9)], fill=C["gold"])
    d.line([(3, 13), (12, 13)], fill=C["twinkle"])
    d.point((5, 11), fill=C["glint"])
    d.point((10, 10), fill=C["glint"])
    outline_sprite(im).save(GAME_DIR / "assets/ui/icons/coat_starlight_gala.png")

    # Starlight Crown icon
    im = Image.new("RGBA", (16, 16), TRANSP)
    d = ImageDraw.Draw(im)
    d.rectangle([2, 10, 13, 13], fill=C["gold"])
    d.line([(3, 10), (12, 10)], fill=C["twinkle"])
    for sx, sy in [(3, 6), (7, 3), (8, 3), (12, 6)]:
        d.polygon([(sx - 1, 10), (sx, sy), (sx + 1, 10)], fill=C["gold"])
        d.point((sx, sy), fill=C["glint"])
    d.point((7, 11), fill=C["crimson"])
    d.point((8, 11), fill=C["crimson"])
    outline_sprite(im).save(GAME_DIR / "assets/ui/icons/hat_starlight_crown.png")
    print("Generated coat_starlight_gala & hat_starlight_crown icons")

def gen_companions():
    """Crisp 29-color pixel sprites (28x28) + 16x16 icons for Moon Cat, Velvet Moth, Clockwork Crow."""
    # 1. Moon Cat (velvet black/midnight cat with amber eyes & antique gold crescent collar)
    cat = Image.new("RGBA", (28, 28), TRANSP)
    d = ImageDraw.Draw(cat)
    # Curled tail
    d.arc([16, 13, 25, 23], 240, 90, fill=C["midnight"], width=2)
    d.point((23, 15), fill=C["deep"])
    # Sitting velvet body
    d.ellipse([8, 13, 19, 24], fill=C["midnight"])
    d.ellipse([10, 15, 17, 23], fill=C["deep"])
    # Paws
    d.ellipse([9, 21, 13, 25], fill=C["midnight"])
    d.ellipse([14, 21, 18, 25], fill=C["midnight"])
    # Head + perked ears
    d.polygon([(9, 10), (9, 5), (13, 8)], fill=C["midnight"])
    d.polygon([(19, 10), (19, 5), (15, 8)], fill=C["midnight"])
    d.point((10, 7), fill=C["burgundy"])
    d.point((18, 7), fill=C["burgundy"])
    d.ellipse([8, 7, 20, 16], fill=C["midnight"])
    # Amber eyes + nose
    d.rectangle([10, 10, 12, 12], fill=C["amber"])
    d.point((11, 11), fill=C["void"])
    d.point((10, 10), fill=C["glint"])
    d.rectangle([16, 10, 18, 12], fill=C["amber"])
    d.point((17, 11), fill=C["void"])
    d.point((16, 10), fill=C["glint"])
    d.point((14, 13), fill=C["nose"])
    # Gold crescent collar
    d.line([(10, 15), (18, 15)], fill=C["crimson"])
    d.rectangle([13, 15, 15, 17], fill=C["gold"])
    d.point((14, 16), fill=C["glint"])
    cat = outline_sprite(cat)
    cat.save(GAME_DIR / "assets/env/comp_moon_cat.png")
    cat.resize((16, 16), Image.NEAREST).save(GAME_DIR / "assets/ui/icons/comp_moon_cat.png")

    # 2. Velvet Moth (plush plum-and-gold moon-winged lantern moth)
    moth = Image.new("RGBA", (28, 28), TRANSP)
    d = ImageDraw.Draw(moth)
    # Upper & lower plush plum wings
    d.ellipse([2, 6, 14, 17], fill=C["plum"])
    d.ellipse([14, 6, 26, 17], fill=C["plum"])
    d.ellipse([5, 14, 13, 22], fill=C["burgundy"])
    d.ellipse([15, 14, 23, 22], fill=C["burgundy"])
    # Gold moon eyespots on wings
    d.ellipse([5, 9, 9, 13], fill=C["gold"])
    d.point((7, 11), fill=C["glint"])
    d.ellipse([19, 9, 23, 13], fill=C["gold"])
    d.point((21, 11), fill=C["glint"])
    d.point((8, 17), fill=C["twinkle"])
    d.point((20, 17), fill=C["twinkle"])
    # Fuzzy body + antennae
    d.ellipse([12, 9, 16, 21], fill=C["warm_cream"])
    d.ellipse([12, 8, 16, 12], fill=C["lantern"])
    d.line([(13, 8), (10, 4)], fill=C["gold"])
    d.line([(15, 8), (18, 4)], fill=C["gold"])
    d.point((10, 4), fill=C["glint"])
    d.point((18, 4), fill=C["glint"])
    moth = outline_sprite(moth)
    moth.save(GAME_DIR / "assets/env/comp_velvet_moth.png")
    moth.resize((16, 16), Image.NEAREST).save(GAME_DIR / "assets/ui/icons/comp_velvet_moth.png")

    # 3. Clockwork Crow (dapper tiny brass-and-midnight troupe crow)
    crow = Image.new("RGBA", (28, 28), TRANSP)
    d = ImageDraw.Draw(crow)
    # Tail feathers
    d.polygon([(5, 18), (10, 16), (9, 22), (4, 21)], fill=C["midnight"])
    # Body
    d.ellipse([8, 12, 20, 22], fill=C["midnight"])
    d.ellipse([10, 13, 18, 20], fill=C["deep"])
    # Brass clockwork gear on wing
    d.ellipse([11, 14, 16, 19], fill=C["gold"])
    d.point((13, 16), fill=C["midnight"])
    d.point((14, 16), fill=C["midnight"])
    d.point((13, 13), fill=C["twinkle"])
    d.point((16, 16), fill=C["twinkle"])
    # Head + dapper mini top-crest + golden beak
    d.ellipse([14, 6, 22, 14], fill=C["midnight"])
    d.polygon([(21, 9), (26, 10), (21, 12)], fill=C["gold"])
    d.line([(21, 9), (25, 10)], fill=C["twinkle"])
    # Bright amber clockwork eye
    d.rectangle([17, 8, 19, 10], fill=C["amber"])
    d.point((18, 9), fill=C["glint"])
    # Brass legs
    d.line([(13, 22), (13, 25)], fill=C["brass"])
    d.line([(16, 22), (16, 25)], fill=C["brass"])
    d.line([(12, 25), (14, 25)], fill=C["gold"])
    d.line([(15, 25), (18, 25)], fill=C["gold"])
    crow = outline_sprite(crow)
    crow.save(GAME_DIR / "assets/env/comp_clockwork_crow.png")
    crow.resize((16, 16), Image.NEAREST).save(GAME_DIR / "assets/ui/icons/comp_clockwork_crow.png")
    print("Generated 3 companion sprites & icons")

def gen_furniture_props():
    """Antique Gramophone, Midnight Tea Kettle, Keepsake Wall, Starlight Gala Banner."""
    # 1. Antique Gramophone (28x28)
    gram = Image.new("RGBA", (28, 28), TRANSP)
    d = ImageDraw.Draw(gram)
    # Mahogany wooden base box
    d.rectangle([6, 18, 21, 25], fill=C["burgundy_shadow"])
    d.rectangle([7, 19, 20, 24], fill=C["burgundy"])
    d.line([(7, 19), (20, 19)], fill=C["rust"])
    d.rectangle([12, 21, 15, 23], fill=C["gold"])
    # Turntable disc
    d.ellipse([7, 15, 20, 19], fill=C["void"])
    d.point((13, 17), fill=C["gold"])
    # Brass arm + curved gramophone horn
    d.line([(18, 16), (18, 10)], fill=C["brass"], width=2)
    d.polygon([(17, 11), (8, 4), (7, 12), (16, 13)], fill=C["gold"])
    d.ellipse([5, 3, 11, 13], fill=C["twinkle"])
    d.ellipse([6, 5, 10, 11], fill=C["brass"])
    d.line([(9, 5), (16, 10)], fill=C["glint"])
    outline_sprite(gram).save(GAME_DIR / "assets/env/prop_gramophone.png")

    # 2. Midnight Tea Kettle (24x24)
    tea = Image.new("RGBA", (24, 24), TRANSP)
    d = ImageDraw.Draw(tea)
    # Copper/brass kettle body
    d.ellipse([5, 10, 17, 20], fill=C["rust"])
    d.ellipse([6, 11, 15, 18], fill=C["burnt"])
    d.ellipse([8, 12, 11, 14], fill=C["amber"])
    # Lid + knob + arched handle
    d.ellipse([8, 9, 14, 12], fill=C["gold"])
    d.point((11, 8), fill=C["glint"])
    d.arc([6, 5, 16, 14], 180, 360, fill=C["brass"], width=2)
    # Spout
    d.line([(16, 15), (20, 11)], fill=C["gold"], width=2)
    # Steam wisps
    d.point((20, 8), fill=C["mist"])
    d.point((21, 6), fill=C["pale"])
    d.point((19, 5), fill=C["mist"])
    # Tiny teacup beside kettle
    d.rectangle([16, 18, 21, 21], fill=C["moon"])
    d.line([(17, 18), (20, 18)], fill=C["gold"])
    outline_sprite(tea).save(GAME_DIR / "assets/env/prop_tea_kettle.png")

    # 3. Keepsake Wall shadowbox (36x32)
    kw = Image.new("RGBA", (36, 32), TRANSP)
    d = ImageDraw.Draw(kw)
    d.rectangle([3, 3, 32, 28], fill=C["gold"])
    d.rectangle([5, 5, 30, 26], fill=C["midnight"])
    d.rectangle([6, 6, 29, 25], fill=C["burgundy_shadow"])
    # Inner gilded shelves + miniature keepsake glints
    d.line([(6, 15), (29, 15)], fill=C["brass"])
    # Top row: crescent, moth, lantern
    d.ellipse([9, 8, 13, 12], fill=C["glint"])
    d.ellipse([11, 8, 14, 11], fill=C["burgundy_shadow"])
    d.rectangle([17, 9, 20, 12], fill=C["twinkle"])
    d.ellipse([23, 8, 27, 13], fill=C["amber"])
    # Bottom row: rose, seal, crown
    d.ellipse([9, 18, 13, 22], fill=C["crimson"])
    d.ellipse([16, 17, 21, 22], fill=C["gold"])
    d.point((18, 19), fill=C["glint"])
    d.rectangle([24, 19, 28, 22], fill=C["twinkle"])
    outline_sprite(kw).save(GAME_DIR / "assets/env/prop_keepsake_wall.png")

    # 4. Starlight Gala Banner (76x22)
    bn = Image.new("RGBA", (76, 22), TRANSP)
    d = ImageDraw.Draw(bn)
    # Swag cord
    d.arc([2, -8, 74, 14], 0, 180, fill=C["gold"], width=1)
    # Pennant triangles
    for i in range(7):
        x0 = 6 + i * 9
        col = C["burgundy"] if i % 2 == 0 else C["night"]
        d.polygon([(x0, 5), (x0 + 8, 5), (x0 + 4, 16)], fill=col)
        d.line([(x0, 5), (x0 + 4, 16)], fill=C["gold"])
        d.line([(x0 + 8, 5), (x0 + 4, 16)], fill=C["gold"])
        d.point((x0 + 4, 9), fill=C["glint"] if i == 3 else C["twinkle"])
    # Center glowing starlight medallion
    d.ellipse([33, 4, 43, 14], fill=C["gold"])
    d.ellipse([35, 6, 41, 12], fill=C["glint"])
    draw_star(d, 38, 9, 4, C["twinkle"])
    outline_sprite(bn).save(GAME_DIR / "assets/env/prop_gala_banner.png")
    print("Generated furniture & gala banner props")

def gen_app_icons():
    """Generate crisp illustrated 512x512 & 180x180 twilight-circus app icons for iOS Home Screen / PWA."""
    size = 512
    img = Image.new("RGBA", (size, size), C["void"])
    d = ImageDraw.Draw(img)

    # Twilight radial gradient sky
    px = img.load()
    cx, cy = size // 2, int(size * 0.44)
    for y in range(size):
        for x in range(size):
            dist = math.hypot(x - cx, y - cy) / (size * 0.65)
            dist = min(1.0, dist)
            # Blend night -> deep -> midnight -> void
            r = int(50 * (1 - dist) + 11 * dist)
            g = int(36 * (1 - dist) + 8 * dist)
            b = int(84 * (1 - dist) + 22 * dist)
            px[x, y] = (r, g, b, 255)

    # Subtle golden circus tent stripes behind curtains
    for i in range(-4, 5):
        if i % 2 == 0:
            x0 = size // 2 + i * 64
            d.polygon([(size // 2, 34), (x0 - 32, size), (x0 + 32, size)], fill=(36, 26, 64, 110))

    # Gilded ornate circus arch frame
    d.rounded_rectangle([20, 20, size - 20, size - 20], radius=76, outline=C["gold"], width=10)
    d.rounded_rectangle([36, 36, size - 36, size - 36], radius=64, outline=C["brass"], width=4)

    # Velvet burgundy stage curtains framing left & right
    d.polygon([(28, 28), (156, 28), (112, 230), (68, 484), (28, 484)], fill=C["burgundy"])
    d.polygon([(28, 28), (110, 28), (82, 220), (50, 484), (28, 484)], fill=C["burgundy_shadow"])
    d.line([(156, 28), (112, 230), (68, 484)], fill=C["gold"], width=6)

    d.polygon([(size - 28, 28), (size - 156, 28), (size - 112, 230), (size - 68, 484), (size - 28, 484)], fill=C["burgundy"])
    d.polygon([(size - 28, 28), (size - 110, 28), (size - 82, 220), (size - 50, 484), (size - 28, 484)], fill=C["burgundy_shadow"])
    d.line([(size - 156, 28), (size - 112, 230), (size - 68, 484)], fill=C["gold"], width=6)

    # Soft amber halo behind the moon
    halo = Image.new("RGBA", (size, size), TRANSP)
    hd = ImageDraw.Draw(halo)
    for r, a in [(150, 28), (125, 42), (100, 60)]:
        hd.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(233, 162, 90, a))
    img = Image.alpha_composite(img, halo)
    d = ImageDraw.Draw(img)

    # Warm glowing crescent moon centerpiece
    mr = 96
    moon_layer = Image.new("RGBA", (size, size), TRANSP)
    md = ImageDraw.Draw(moon_layer)
    md.ellipse([cx - mr, cy - mr, cx + mr, cy + mr], fill=C["glint"])
    md.ellipse([cx - mr + 8, cy - mr + 8, cx + mr - 4, cy + mr - 4], fill=C["twinkle"])
    # Carve crescent shadow
    md.ellipse([cx - 28, cy - mr - 14, cx + mr + 44, cy + mr - 28], fill=(0, 0, 0, 0))
    img = Image.alpha_composite(img, moon_layer)
    d = ImageDraw.Draw(img)

    # Delicate hanging circus lantern suspended from the moon's lower tip
    lx, ly = cx + 18, cy + 84
    d.line([(lx, cy + 56), (lx, ly - 18)], fill=C["gold"], width=4)
    d.polygon([(lx - 22, ly - 18), (lx + 22, ly - 18), (lx + 14, ly + 28), (lx - 14, ly + 28)], fill=C["amber"], outline=C["gold"])
    d.polygon([(lx - 12, ly - 12), (lx + 12, ly - 12), (lx + 8, ly + 20), (lx - 8, ly + 20)], fill=C["glint"])
    d.rectangle([lx - 24, ly - 24, lx + 24, ly - 16], fill=C["brass"])
    d.rectangle([lx - 16, ly + 28, lx + 16, ly + 36], fill=C["brass"])

    # Classic sad-clown ruffled collar silhouette at bottom center
    for i in range(-3, 4):
        rx = cx + i * 34
        ry = 416 + abs(i) * 6
        d.ellipse([rx - 24, ry - 18, rx + 24, ry + 22], fill=C["moon"], outline=C["gold"], width=3)
    # Tiny crimson nose-gem / tear diamond accent
    d.polygon([(cx, 386), (cx + 12, 404), (cx, 422), (cx - 12, 404)], fill=C["tear"], outline=C["glint"])

    # Twinkling 4-point stars across the sky
    for sx, sy, sr in [(168, 120, 14), (344, 114, 16), (326, 206, 10), (160, 294, 12), (356, 308, 12), (256, 86, 10)]:
        d.polygon([(sx, sy - sr), (sx + sr // 4, sy - sr // 4), (sx + sr, sy), (sx + sr // 4, sy + sr // 4),
                   (sx, sy + sr), (sx - sr // 4, sy + sr // 4), (sx - sr, sy), (sx - sr // 4, sy - sr // 4)], fill=C["glint"])

    img_rgb = img.convert("RGB")
    img_rgb.save(WEB_DIR / "icon-512.png")
    icon_180 = img_rgb.resize((180, 180), Image.LANCZOS)
    icon_180.save(WEB_DIR / "apple-touch-icon.png")
    icon_180.save(WEB_DIR / "index.apple-touch-icon.png")
    icon_180.save(WEB_DIR / "index.icon.png")
    print("Generated 512x512 & 180x180 iPhone PWA app icons")

if __name__ == "__main__":
    gen_starlight_gala_coats()
    gen_starlight_crown_portrait()
    gen_starlight_crown_iso()
    gen_icons()
    gen_companions()
    gen_furniture_props()
    gen_app_icons()
    print("ALL v0.5 ASSETS GENERATED!")
