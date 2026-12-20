from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

FONTS_DIR = Path("/workspace/projects/sad-clown/game/assets/fonts")
FONTS_DIR.mkdir(parents=True, exist_ok=True)

def build_bmfont(ttf_path: str, out_stem: str, size: int, line_h: int, tracking: int = 0):
    f = ImageFont.truetype(ttf_path, size)
    chars = [chr(c) for c in range(32, 127)]
    cell_w, cell_h = size + 8, line_h + 6
    cols = 16
    rows = (len(chars) + cols - 1) // cols
    atlas = Image.new("RGBA", (cols * cell_w, rows * cell_h), (0, 0, 0, 0))

    lines = [
        f'info face="{out_stem}" size={size} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=0 padding=0,0,0,0 spacing=1,1',
        f'common lineHeight={line_h} base={int(line_h * 0.8)} scaleW={atlas.width} scaleH={atlas.height} pages=1 packed=0',
        f'page id=0 file="{out_stem}.png"',
        f'chars count={len(chars)}',
    ]

    for idx, ch in enumerate(chars):
        r, c = divmod(idx, cols)
        ox, oy = c * cell_w, r * cell_h
        mask = Image.new("1", (cell_w, cell_h), 0)
        md = ImageDraw.Draw(mask)
        md.text((2, 1), ch, font=f, fill=1)
        bbox = mask.getbbox()
        adv = max(3, int(round(f.getlength(ch))) + tracking)
        if ch == " ":
            gw, gh, gx, gy, xoff, yoff = 1, 1, ox + 1, oy + 1, 0, 0
        elif bbox:
            bx0, by0, bx1, by1 = bbox
            gw, gh = bx1 - bx0, by1 - by0
            gx, gy = ox + bx0, oy + by0
            xoff, yoff = bx0 - 2, by0 - 1
            white = Image.new("RGBA", (cell_w, cell_h), (255, 255, 255, 255))
            atlas.paste(white, (ox, oy), mask)
        else:
            gw, gh, gx, gy, xoff, yoff = 1, 1, ox + 1, oy + 1, 0, 0

        lines.append(
            f'char id={ord(ch)} x={gx} y={gy} width={gw} height={gh} xoffset={xoff} yoffset={yoff} xadvance={adv} page=0 chnl=15'
        )

    atlas.save(FONTS_DIR / f"{out_stem}.png")
    (FONTS_DIR / f"{out_stem}.fnt").write_text("\n".join(lines) + "\n")
    print(f"Built crisp 1-bit BMFont: {out_stem}.fnt ({size}px, lineHeight={line_h})")

build_bmfont(
    "/usr/share/fonts/truetype/sand-box/google/IM Fell English SC/IMFellEnglishSC-Regular.ttf",
    "title_serif",
    size=11,
    line_h=12,
    tracking=0,
)
build_bmfont(
    "/usr/share/fonts/truetype/sand-box/google/Averia Serif Libre/AveriaSerifLibre-Regular.ttf",
    "body_serif",
    size=10,
    line_h=11,
    tracking=0,
)
