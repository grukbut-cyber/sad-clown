import shutil
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, "/workspace/projects/sad-clown/game/tools")
sys.path.insert(0, "/workspace/projects/sad-clown/styles/locked")
import pipeline_v2 as pv2
import reprocess_natural_v3 as rv3

RAW_DIR = Path("/workspace/projects/sad-clown/game/tools/raw_v2")
ASSETS = Path("/workspace/projects/sad-clown/game/assets")
ENV_DIR = ASSETS / "env"
PORT_DIR = ASSETS / "portrait"
NPC_DIR = ASSETS / "npc"
ISO_DIR = ASSETS / "iso"
ICON_DIR = ASSETS / "ui" / "icons"

RGB = {n: tuple(int(v[i:i+2], 16) for i in (0, 2, 4)) for n, v in pv2.PAL}
def rgba(name, a=255):
    return RGB[name] + (a,)

SRC_MAP = {
    "fortune_tent.jpg": "/cursor/stores/user/grok-bot/agents/46115f88-cfdf-43bc-b814-5e74a75325a0/assets/9bd5ec520e7cb106abeb60905a100db6633c3c1f3c4e62982e67c5222bf1c3a5.jpg",
    "npc_sable.jpg": "/cursor/stores/user/grok-bot/agents/46115f88-cfdf-43bc-b814-5e74a75325a0/assets/0ebc50d346410874cc94efee550bf3ea9b8a8aa9c9ef8cb56d263a39a7d73ca7.jpg",
    "npc_pietro.jpg": "/cursor/stores/user/grok-bot/agents/46115f88-cfdf-43bc-b814-5e74a75325a0/assets/16a2e95499cf457185bd8a9439ebca5827237490f49f199763831492395722ca.jpg",
    "iso_sable.jpg": "/cursor/stores/user/grok-bot/agents/46115f88-cfdf-43bc-b814-5e74a75325a0/assets/5a971c0e4214ee101edde520e10c408cbd60a39cdc2928f93e2ae4518ef84d0d.jpg",
    "iso_pietro.jpg": "/cursor/stores/user/grok-bot/agents/46115f88-cfdf-43bc-b814-5e74a75325a0/assets/d7ba25ea87845b4b3de8f6b5abe6c897e8a44b1148c21f8cfebb339449138bae.jpg",
}

for name, src in SRC_MAP.items():
    shutil.copyfile(src, RAW_DIR / name)
print("Copied 5 raw v0.3 art assets to raw_v2/.")

# 1. Process Velvet Fortune Tent background (216x468 Natural pixel base)
ft_raw = Image.open(RAW_DIR / "fortune_tent.jpg").convert("RGB")
# Cleanly paint out the "Rong Toss" sign board on the upper-right booth before downscaling
w, h = ft_raw.size
# Sign board sits around x: 67%..90%, y: 15%..23% (angled wooden fascia)
d = ImageDraw.Draw(ft_raw)
poly = [
    (int(w * 0.675), int(h * 0.148)),
    (int(w * 0.885), int(h * 0.195)),
    (int(w * 0.885), int(h * 0.236)),
    (int(w * 0.675), int(h * 0.188)),
]
d.polygon(poly, fill=(38, 25, 22))
# Draw an ornate brass crescent + flanking diamond stars on the sign fascia
cx, cy = int(w * 0.78), int(h * 0.192)
r = int(w * 0.022)
d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(214, 168, 94))
d.ellipse([cx - r + int(r*0.55), cy - r - int(r*0.18), cx + r + int(r*0.55), cy + r - int(r*0.18)], fill=(38, 25, 22))
for dx, dy in [(-int(w*0.065), -int(h*0.015)), (int(w*0.065), int(h*0.015))]:
    sx, sy = cx + dx, cy + dy
    sr = int(w * 0.010)
    d.polygon([(sx, sy-sr), (sx+sr, sy), (sx, sy+sr), (sx-sr, sy)], fill=(232, 192, 118))

ft_small = ft_raw.resize((216, 384), Image.Resampling.LANCZOS)
ft_q = rv3.quantize_natural_rgb(ft_small, n_colors=72)
ft_ext = rv3.extend_vertical_to_468(ft_q, 40, 44)
ft_ext = rv3.add_sparkles(ft_ext, [
    (36, 134, True), (98, 92, True), (172, 152, True),
    (56, 206, False), (154, 196, False), (108, 308, True), (72, 342, False)
])
ft_ext.save(ENV_DIR / "fortune_tent.png")
print("Saved assets/env/fortune_tent.png (216x468).")

# 2. Process Sable & Pietro portraits (120x140 Natural pixel base)
def place_portrait(cropped: Image.Image) -> Image.Image:
    cw, ch = cropped.size
    scale = min((rv3.PW - 4) / float(cw), (rv3.PH - 4) / float(ch))
    nw, nh = max(1, int(round(cw * scale))), max(1, int(round(ch * scale)))
    resized = cropped.resize((nw, nh), Image.Resampling.LANCZOS)
    q = rv3.quantize_natural_rgba(resized, n_colors=64)
    canvas = Image.new("RGBA", (rv3.PW, rv3.PH), (0, 0, 0, 0))
    canvas.paste(q, ((rv3.PW - nw) // 2, rv3.PH - nh), q)
    return canvas

for npc_id in ("sable", "pietro"):
    cropped = rv3.chroma_key_and_crop(RAW_DIR / f"npc_{npc_id}.jpg", erode_px=2)
    p = place_portrait(cropped)
    p.save(PORT_DIR / f"npc_{npc_id}.png")
    print(f"Saved assets/portrait/npc_{npc_id}.png")

# 3. Process Sable & Pietro isometric standing sprites (68x104 with floor shadow)
for npc_id in ("sable", "pietro"):
    cropped = rv3.chroma_key_and_crop(RAW_DIR / f"iso_{npc_id}.jpg", erode_px=2)
    placed = rv3.place_iso_on_canvas(cropped, target_h=rv3.CHAR_H, foot_y=rv3.FOOT_Y)
    with_shadow = rv3.add_floor_shadow(placed)
    with_shadow.save(NPC_DIR / f"{npc_id}_s.png")
    print(f"Saved assets/npc/{npc_id}_s.png")

# 4. Generate Bond Gift wearable icons + portrait/iso overlays
def save_icon(item_id: str, fn):
    im = Image.new("RGBA", (18, 18), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    fn(d)
    im.save(ICON_DIR / f"{item_id}.png")

# Accessories (portrait overlay at neck/chest 120x140 + 18x18 icon)
def make_acc(item_id: str, icon_fn, port_fn):
    save_icon(item_id, icon_fn)
    p = Image.new("RGBA", (120, 140), (0, 0, 0, 0))
    port_fn(ImageDraw.Draw(p))
    p.save(PORT_DIR / f"{item_id}.png")

make_acc(
    "acc_vesper_ribbon",
    lambda d: (
        d.polygon([(3, 6), (9, 9), (3, 12)], fill=rgba("crimson"), outline=rgba("void")),
        d.polygon([(15, 6), (9, 9), (15, 12)], fill=rgba("crimson"), outline=rgba("void")),
        d.rectangle([8, 7, 10, 11], fill=rgba("twinkle gold")),
        d.line([(8, 11), (6, 16)], fill=rgba("deep burgundy"), width=2),
        d.line([(10, 11), (12, 16)], fill=rgba("deep burgundy"), width=2),
    ),
    lambda d: (
        d.polygon([(46, 86), (56, 90), (46, 94)], fill=rgba("crimson")),
        d.polygon([(66, 86), (56, 90), (66, 94)], fill=rgba("crimson")),
        d.rectangle([54, 88, 58, 92], fill=rgba("twinkle gold")),
    ),
)

make_acc(
    "acc_marlowe_wick",
    lambda d: (
        d.rectangle([6, 5, 12, 14], fill=rgba("brass"), outline=rgba("void")),
        d.rectangle([7, 7, 11, 12], fill=rgba("amber glow")),
        d.point((9, 9), fill=rgba("pale gold glint")),
        d.arc([6, 2, 12, 6], 180, 360, fill=rgba("antique gold")),
    ),
    lambda d: (
        d.line([(56, 86), (56, 96)], fill=rgba("brass"), width=1),
        d.rectangle([53, 95, 59, 103], fill=rgba("antique gold")),
        d.rectangle([54, 97, 58, 101], fill=rgba("amber glow")),
    ),
)

make_acc(
    "acc_nell_thimble",
    lambda d: (
        d.polygon([(6, 14), (7, 5), (11, 5), (12, 14)], fill=rgba("antique gold"), outline=rgba("void")),
        d.line([(7, 8), (11, 8)], fill=rgba("pale gold glint")),
        d.line([(7, 11), (11, 11)], fill=rgba("brass")),
    ),
    lambda d: (
        d.line([(50, 86), (56, 95), (62, 86)], fill=rgba("antique gold"), width=1),
        d.ellipse([54, 94, 58, 99], fill=rgba("twinkle gold")),
    ),
)

make_acc(
    "acc_sable_tarot",
    lambda d: (
        d.rectangle([4, 3, 14, 15], fill=rgba("deep violet"), outline=rgba("twinkle gold")),
        d.arc([6, 6, 12, 12], 40, 310, fill=rgba("pale gold glint"), width=2),
    ),
    lambda d: (
        d.line([(48, 84), (56, 94), (64, 84)], fill=rgba("twinkle gold"), width=1),
        d.ellipse([52, 93, 60, 101], fill=rgba("deep burgundy"), outline=rgba("twinkle gold")),
        d.arc([54, 95, 58, 99], 40, 310, fill=rgba("pale gold glint")),
    ),
)

# Hats (icon + portrait overlay + iso overlays e/n/s)
def make_hat(item_id: str, main_c: str, band_c: str, badge_c: str):
    save_icon(item_id, lambda d: (
        d.ellipse([3, 6, 15, 13], fill=rgba(main_c), outline=rgba("void")),
        d.rectangle([4, 11, 14, 13], fill=rgba(band_c)),
        d.rectangle([3, 13, 13, 15], fill=rgba("void")),
        d.point((9, 9), fill=rgba(badge_c)),
    ))
    p = Image.new("RGBA", (120, 140), (0, 0, 0, 0))
    dp = ImageDraw.Draw(p)
    dp.ellipse([34, 4, 78, 22], fill=rgba(main_c))
    dp.rectangle([36, 16, 76, 21], fill=rgba(band_c))
    dp.rectangle([34, 20, 74, 23], fill=rgba("void"))
    dp.ellipse([53, 10, 59, 15], fill=rgba(badge_c))
    p.save(PORT_DIR / f"{item_id}.png")
    for dname in ("s", "n", "e"):
        iso = Image.new("RGBA", (rv3.SW, rv3.SH), (0, 0, 0, 0))
        di = ImageDraw.Draw(iso)
        di.ellipse([24, 6, 44, 15], fill=rgba(main_c))
        di.rectangle([25, 13, 43, 16], fill=rgba(band_c))
        di.point((34, 10), fill=rgba(badge_c))
        iso.save(ISO_DIR / f"v2_{item_id}_{dname}.png")

make_hat("hat_bram_cap", "plum shadow", "rust", "twinkle gold")
make_hat("hat_pietro_beret", "deep burgundy", "brass", "pale gold glint")

# 5. Generate Bond 3 Cart Decor overlays (216x468 matching existing decor_curtains/rug/cushions/shelf)
def make_decor_curtains(cid: str, c1: str, c2: str, trim: str):
    im = Image.new("RGBA", (216, 468), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # Left window drape accents
    d.polygon([(14, 132), (38, 124), (34, 202), (10, 206)], fill=rgba(c1, 210))
    d.polygon([(62, 114), (84, 108), (82, 186), (60, 190)], fill=rgba(c2, 210))
    d.line([(36, 124), (32, 202)], fill=rgba(trim, 230), width=1)
    d.line([(62, 114), (60, 190)], fill=rgba(trim, 230), width=1)
    for y in range(132, 190, 14):
        d.point((24, y), fill=rgba("pale gold glint", 230))
        d.point((72, y - 10), fill=rgba("pale gold glint", 230))
    im.save(ENV_DIR / f"decor_curtains_{cid}.png")

def make_decor_rug(rid: str, c1: str, c2: str, accent: str):
    im = Image.new("RGBA", (216, 468), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    poly = [(108, 256), (174, 294), (108, 344), (42, 300)]
    d.polygon(poly, fill=rgba(c1, 180), outline=rgba(accent, 220))
    inner = [(108, 266), (160, 295), (108, 333), (56, 299)]
    d.polygon(inner, fill=rgba(c2, 165), outline=rgba("twinkle gold", 200))
    d.ellipse([96, 288, 120, 310], outline=rgba("pale gold glint", 230))
    im.save(ENV_DIR / f"decor_rug_{rid}.png")

def make_decor_cushions(cid: str, c1: str, trim: str):
    im = Image.new("RGBA", (216, 468), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (x, y) in [(16, 212), (48, 196), (144, 196)]:
        d.rounded_rectangle([x, y, x+24, y+20], radius=4, fill=rgba(c1, 210), outline=rgba(trim, 235))
        d.point((x+12, y+10), fill=rgba("pale gold glint", 235))
    im.save(ENV_DIR / f"decor_cushions_{cid}.png")

def make_decor_shelf(sid: str, c1: str, glow: str):
    im = Image.new("RGBA", (216, 468), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for (x, y) in [(182, 174), (192, 179), (200, 184)]:
        d.ellipse([x-3, y-3, x+3, y+3], fill=rgba(c1, 230), outline=rgba(glow, 240))
        d.point((x, y-1), fill=rgba("pale gold glint", 255))
    im.save(ENV_DIR / f"decor_shelf_{sid}.png")

make_decor_curtains("fortune_drapes", "deep burgundy", "crimson", "twinkle gold")
make_decor_curtains("nell_silk", "night violet", "bruised purple", "pale gold glint")
make_decor_rug("lantern_weave", "burgundy shadow", "rust", "amber glow")
make_decor_cushions("vesper_lace", "night violet", "moon cream")
make_decor_shelf("brass_orbs", "amber glow", "pale gold glint")
make_decor_shelf("mender_tools", "brass", "twinkle gold")
print("Generated all v0.3 Bond gift icons, overlays, and decor!")
