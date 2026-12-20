"""Layered adult portraits and isometric sprites for Sad Clown.

Portrait canvas is 120x168 (waist-up, head about a quarter of the crop).
Isometric canvas is 40x64 with feet pinned to y=61. Head stays 6-7px so the
full figure reads about 1:6 to 1:7. West is the east sprite flipped in Godot.
"""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image, ImageDraw

from catalog import (
    BUILDS,
    HAIR_COLORS,
    HAIR_STYLES,
    HEIGHTS,
    ITEMS,
    MAKEUP,
    RATIOS,
    TONE_COLORS,
    TONES,
)
from palette import rgba

PW, PH = 120, 168
IW, IH = 40, 64
ROOT = Path(__file__).resolve().parents[1]


class Pix:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.im)

    def col(self, c):
        return rgba(c) if isinstance(c, str) else c

    def rect(self, x, y, w, h, c):
        if w <= 0 or h <= 0:
            return
        x, y, w, h = int(x), int(y), int(w), int(h)
        self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=self.col(c))

    def px(self, x, y, c):
        x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h:
            self.im.putpixel((x, y), self.col(c))

    def ellipse(self, cx, cy, rx, ry, c):
        self.d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=self.col(c))

    def poly(self, pts, c):
        self.d.polygon([(int(x), int(y)) for x, y in pts], fill=self.col(c))

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)


def metrics(gender: str, build: int, ratio: int):
    """Shoulder, hip, neck width, jaw radius. ratio 0 hips, 1 even, 2 shoulders."""
    shoulder = 36 + build * 8 + (6 if gender == "m" else 0) + (ratio - 1) * 6
    hip = 34 + build * 6 + (2 if gender == "m" else 6) + (1 - ratio) * 6
    neck = 8 if gender == "f" else 11
    jaw = 16 if gender == "f" else 18
    return shoulder, hip, neck, jaw


def draw_face(p: Pix, cx: int, gender: str, main: str, mid: str, shadow: str):
    eye_y = 37
    gap = 7
    for s in (-1, 1):
        ex = cx + s * gap
        p.rect(ex - 3, eye_y, 6, 4, shadow)
        p.rect(ex - 2, eye_y, 4, 3, "midnight")
        p.px(ex - 1, eye_y + 1, "deep")
        p.px(ex + 1, eye_y, mid)
        # tired lid, outer corner slightly lower
        p.hline(ex - 3, eye_y - 1, 6, shadow)
        p.px(ex + s * 2, eye_y - 2, shadow)
        # brow, sad adult angle
        brow_y = eye_y - 4
        p.hline(ex - 3, brow_y, 5, "warm_shadow")
        p.px(ex - s * 3, brow_y - 1, "warm_shadow")
    # nose bridge and tip, not a button
    p.vline(cx, 42, 4, shadow)
    p.px(cx - 1, 46, shadow)
    p.px(cx + 1, 46, mid)
    # mouth, closed, slightly down
    p.hline(cx - 3, 52, 7, "mauve")
    p.px(cx - 4, 51, "mauve")
    p.px(cx + 4, 51, "mauve")
    p.hline(cx - 2, 53, 5, shadow)
    # cheek hollows, not blush dots
    p.px(cx - 10, 48, shadow)
    p.px(cx + 10, 48, shadow)
    p.px(cx - 9, 49, shadow)
    p.px(cx + 9, 49, shadow)
    # under-eye line
    p.hline(cx - 9, 42, 3, mid)
    p.hline(cx + 6, 42, 3, mid)
    if gender == "m":
        p.hline(cx - 5, 57, 11, shadow)
        p.px(cx - 6, 56, shadow)
        p.px(cx + 6, 56, shadow)


def draw_body(gender: str, build: int, ratio: int, tone: int) -> Image.Image:
    p = Pix(PW, PH)
    main, mid, shadow = TONE_COLORS[tone]
    sh, hip, neck_w, jaw = metrics(gender, build, ratio)
    cx = 60
    waist = max(18, (sh + hip) // 2 - (10 if gender == "f" else 4))
    arm_w = 6 + build
    # arms and hands, adult length
    for s in (-1, 1):
        outer = cx + s * (sh // 2 + arm_w - 2)
        inner = cx + s * (sh // 2 - 2)
        x0 = min(outer, inner)
        p.rect(x0, 80, abs(outer - inner) + 1, 58, mid)
        p.rect(x0 if s < 0 else x0 + abs(outer - inner) - 1, 80, 2, 58, shadow)
        hand_x = cx + s * (sh // 2 + arm_w // 2)
        p.ellipse(hand_x, 140, 4, 5, main)
        p.px(hand_x - 1, 142, shadow)
        p.px(hand_x + 1, 142, shadow)
    # undershirt torso
    shirt = "moon" if tone == 2 else "lantern"
    p.poly(
        [
            (cx - sh // 2, 78),
            (cx + sh // 2, 78),
            (cx + waist // 2, 114),
            (cx + hip // 2, 150),
            (cx + hip // 2 - 4, 167),
            (cx - hip // 2 + 4, 167),
            (cx - hip // 2, 150),
            (cx - waist // 2, 114),
        ],
        shirt,
    )
    p.poly(
        [
            (cx - sh // 2, 80),
            (cx - sh // 2 + 5, 82),
            (cx - waist // 2, 116),
            (cx - hip // 2, 150),
            (cx - sh // 2, 100),
        ],
        "warm_cream" if tone != 1 else "cream_shade",
    )
    # neck
    p.rect(cx - neck_w // 2, 62, neck_w, 18, mid)
    p.rect(cx - neck_w // 2, 62, 2, 16, shadow)
    p.rect(cx + neck_w // 2 - 2, 64, 2, 14, main)
    # ears
    p.ellipse(cx - jaw - 1, 46, 3, 5, mid)
    p.ellipse(cx + jaw + 1, 46, 3, 5, mid)
    p.px(cx - jaw - 1, 46, shadow)
    p.px(cx + jaw + 1, 46, shadow)
    # cranium and jaw
    p.ellipse(cx, 38, jaw, 20, main)
    jw = jaw if gender == "m" else jaw - 3
    p.rect(cx - jw, 42, jw * 2, 16, main)
    p.ellipse(cx, 56, jw - (0 if gender == "m" else 1), 7, main)
    p.hline(cx - jw + 2, 62, jw * 2 - 4, shadow)
    # temple shadow
    p.vline(cx - jaw + 2, 32, 16, mid)
    p.vline(cx + jaw - 2, 32, 16, mid)
    draw_face(p, cx, gender, main, mid, shadow)
    return p.im


def _erase_face(im: Image.Image):
    px = im.load()
    for y in range(32, 64):
        for x in range(40, 82):
            nx = (x - 60) / 15.5
            ny = (y - 46) / 18.0
            if nx * nx + ny * ny < 1.0:
                px[x, y] = (0, 0, 0, 0)


def draw_hair(style: int, color: str) -> Image.Image:
    p = Pix(PW, PH)
    shadow = {
        "midnight": "void",
        "bruised": "plum_shadow",
        "burgundy": "burgundy_shadow",
        "gold": "brass",
        "mist": "pale",
        "rust": "warm_shadow",
    }[color]
    cx = 60
    if style == 0:  # side part, jaw length
        p.ellipse(cx + 2, 26, 20, 12, color)
        p.poly([(cx - 18, 30), (cx + 22, 24), (cx + 18, 64), (cx - 16, 66)], color)
        p.vline(cx - 2, 18, 14, shadow)
        p.hline(cx - 16, 64, 8, shadow)
        p.hline(cx + 8, 60, 8, shadow)
    elif style == 1:  # long waves
        p.ellipse(cx, 26, 20, 13, color)
        p.poly([(cx - 20, 28), (cx + 20, 28), (cx + 24, 78), (cx + 14, 124), (cx + 6, 80), (cx - 6, 80), (cx - 16, 126), (cx - 24, 76)], color)
        p.px(cx - 16, 100, shadow)
        p.px(cx + 16, 96, shadow)
        p.px(cx - 14, 112, shadow)
        p.px(cx + 18, 108, shadow)
        p.hline(cx - 18, 122, 6, shadow)
        p.hline(cx + 12, 120, 6, shadow)
    elif style == 2:  # low bun
        p.ellipse(cx, 28, 18, 12, color)
        p.poly([(cx - 16, 30), (cx + 16, 30), (cx + 12, 58), (cx - 12, 58)], color)
        p.ellipse(cx + 10, 70, 8, 8, color)
        p.ellipse(cx + 12, 70, 3, 3, shadow)
        p.px(cx - 8, 40, shadow)
    elif style == 3:  # cropped
        p.ellipse(cx, 30, 18, 11, color)
        p.rect(cx - 16, 32, 32, 12, color)
        p.hline(cx - 14, 42, 28, shadow)
        p.vline(cx - 4, 20, 8, shadow)
    elif style == 4:  # blunt bob
        p.ellipse(cx, 26, 20, 12, color)
        p.poly([(cx - 20, 30), (cx + 20, 28), (cx + 18, 74), (cx - 18, 76)], color)
        p.hline(cx - 18, 74, 36, shadow)
        p.vline(cx + 2, 18, 10, shadow)
    elif style == 5:  # curtain bangs, long
        p.ellipse(cx - 8, 24, 12, 10, color)
        p.ellipse(cx + 8, 24, 12, 10, color)
        p.poly([(cx - 22, 30), (cx - 6, 34), (cx - 10, 118), (cx - 22, 112)], color)
        p.poly([(cx + 22, 30), (cx + 6, 34), (cx + 12, 116), (cx + 22, 108)], color)
        p.rect(cx - 20, 32, 8, 28, color)
        p.rect(cx + 12, 32, 8, 28, color)
        p.hline(cx - 20, 114, 8, shadow)
        p.hline(cx + 12, 112, 8, shadow)
    elif style == 6:  # swept up, short sides
        p.ellipse(cx, 18, 16, 10, color)
        p.ellipse(cx + 6, 16, 10, 8, color)
        p.poly([(cx - 16, 24), (cx + 18, 20), (cx + 14, 48), (cx - 14, 50)], color)
        p.hline(cx - 8, 14, 10, shadow)
        p.px(cx + 8, 12, "twinkle" if color == "gold" else shadow)
    elif style == 7:  # two low twists, adult, resting on the chest
        p.ellipse(cx, 28, 18, 11, color)
        p.rect(cx - 16, 30, 32, 14, color)
        p.poly([(cx - 14, 46), (cx - 6, 46), (cx - 18, 118), (cx - 26, 112)], color)
        p.poly([(cx + 6, 46), (cx + 14, 46), (cx + 26, 112), (cx + 16, 120)], color)
        for yy in (60, 76, 92, 108):
            p.hline(cx - 18, yy, 4, shadow)
            p.hline(cx + 16, yy, 4, shadow)
    else:
        p.ellipse(cx, 28, 18, 12, color)
    # strand shadow along one edge
    p.vline(cx - 18, 36, 10, shadow)
    _erase_face(p.im)
    return p.im


def draw_makeup(kind: int) -> Image.Image:
    p = Pix(PW, PH)
    cx = 60
    if kind == 0:  # single tear, small nose
        p.rect(cx - 1, 46, 2, 2, "nose")
        p.vline(cx - 8, 43, 6, "tear")
        p.px(cx - 8, 49, "pale")
    elif kind == 1:  # twin tears
        p.rect(cx - 1, 45, 3, 3, "nose")
        p.vline(cx - 9, 42, 7, "tear")
        p.vline(cx + 8, 42, 5, "tear")
        p.px(cx - 9, 49, "mist")
        p.px(cx + 8, 47, "mist")
    elif kind == 2:  # star cheek, moon cheek
        p.rect(cx - 1, 45, 2, 2, "nose")
        for dx, dy in ((0, 0), (-2, 1), (2, 1), (0, 2), (0, -2)):
            p.px(cx - 11 + dx, 49 + dy, "twinkle")
        p.ellipse(cx + 11, 50, 3, 3, "pale")
        p.ellipse(cx + 12, 50, 1, 2, "midnight")
        p.px(cx + 10, 49, "glint")
    elif kind == 3:  # goth eyes
        p.rect(cx - 10, 36, 8, 5, "void")
        p.rect(cx + 3, 36, 8, 5, "void")
        p.hline(cx - 11, 35, 9, "plum_shadow")
        p.hline(cx + 2, 35, 9, "plum_shadow")
        p.px(cx - 7, 38, "mist")
        p.px(cx + 6, 38, "mist")
        p.rect(cx - 1, 45, 2, 2, "burgundy")
        p.hline(cx - 3, 52, 7, "burgundy")
    elif kind == 4:  # subtle
        p.vline(cx, 44, 3, "cream_shade")
        p.hline(cx - 2, 52, 5, "mauve")
    elif kind == 5:  # dramatic lips, round nose
        p.ellipse(cx, 46, 2, 2, "nose")
        p.ellipse(cx, 53, 4, 2, "crimson")
        p.hline(cx - 3, 52, 7, "burgundy")
        p.px(cx, 52, "rust")
    elif kind == 6:  # crescent under eye
        p.rect(cx - 1, 45, 2, 2, "nose")
        p.hline(cx - 11, 43, 5, "twinkle")
        p.px(cx - 12, 44, "gold")
        p.px(cx - 7, 44, "gold")
        p.px(cx - 10, 44, "pale")
        p.vline(cx + 8, 42, 4, "tear")
    elif kind == 7:  # diamond eyes, gold tear
        p.poly([(cx - 7, 38), (cx - 4, 36), (cx - 1, 38), (cx - 4, 41)], "deep")
        p.poly([(cx + 7, 38), (cx + 4, 36), (cx + 1, 38), (cx + 4, 41)], "deep")
        p.px(cx - 4, 38, "glint")
        p.px(cx + 4, 38, "glint")
        p.vline(cx + 9, 42, 5, "gold")
        p.px(cx + 9, 47, "twinkle")
        p.rect(cx - 1, 45, 2, 2, "nose")
    return p.im


def _torso_poly(cx, sh, hip, waist, y0, y1, flare=0):
    return [
        (cx - sh // 2 - flare, y0),
        (cx + sh // 2 + flare, y0),
        (cx + waist // 2 + flare, (y0 + y1) // 2),
        (cx + hip // 2 + flare, y1),
        (cx - hip // 2 - flare, y1),
        (cx - waist // 2 - flare, (y0 + y1) // 2),
    ]


def _buttons(p: Pix, cx, y, n, c):
    for i in range(n):
        p.rect(cx - 1, y + i * 8, 2, 2, c)


def _patches(p: Pix, cx, sh, colors):
    a, b, trim = colors[1], colors[2], colors[3]
    p.rect(cx - sh // 2 + 4, 96, 10, 8, a)
    p.rect(cx + 4, 112, 12, 9, b)
    p.rect(cx - 8, 126, 9, 7, a)
    for x, y in ((cx - sh // 2 + 4, 96), (cx + 4, 112), (cx - 8, 126)):
        p.px(x, y, trim)
        p.px(x + 4, y + 3, trim)


def draw_coat(item, gender, build, ratio) -> Image.Image:
    p = Pix(PW, PH)
    sh, hip, _neck, _jaw = metrics(gender, build, ratio)
    cx = 60
    waist = max(18, (sh + hip) // 2 - (8 if gender == "f" else 3))
    main, shadow, trim, hi = item["colors"]
    shape = item["shape"]
    flare = 4 if shape in ("duster", "cape") else 1
    if shape == "bolero":
        p.poly(_torso_poly(cx, sh + 4, sh, sh, 76, 108, 2), main)
        p.poly([(cx - sh // 2 - 2, 78), (cx - sh // 2 + 6, 78), (cx - sh // 2 + 2, 106), (cx - sh // 2 - 4, 100)], shadow)
        p.hline(cx - sh // 2, 76, sh, trim)
        for yy in (86, 96):
            p.hline(cx - sh // 2 + 2, yy, sh - 4, shadow)
        return p.im
    if shape == "cape":
        p.poly(
            [
                (cx - 8, 74),
                (cx + 8, 74),
                (cx + sh // 2 + 8, 92),
                (cx + sh // 2 + 4, 150),
                (cx - sh // 2 - 4, 150),
                (cx - sh // 2 - 8, 92),
            ],
            main,
        )
        p.poly([(cx - 6, 74), (cx + 6, 74), (cx + 4, 150), (cx - 4, 150)], shadow)
        p.hline(cx - sh // 2, 90, 8, trim)
        p.px(cx, 86, hi)
        return p.im
    if shape == "wrap":
        p.poly(_torso_poly(cx, sh + 2, hip, waist, 78, 156, 2), main)
        p.poly([(cx - 2, 80), (cx + sh // 2, 96), (cx + 4, 150), (cx - 2, 150)], shadow)
        p.hline(cx - sh // 2, 78, sh, trim)
        p.px(cx + 6, 100, hi)
        return p.im
    if shape == "vest":
        p.poly(_torso_poly(cx, sh - 4, hip - 6, waist - 4, 78, 132, 0), main)
        p.rect(cx - 3, 80, 6, 48, shadow)
        _buttons(p, cx, 88, 4, trim)
        p.hline(cx - sh // 2 + 4, 78, sh // 3, hi)
        return p.im
    if shape == "jacket":
        p.poly(_torso_poly(cx, sh + 2, hip, waist, 76, 140, 2), main)
        p.rect(cx - 4, 84, 8, 50, shadow)
        _buttons(p, cx, 90, 4, hi)
        # tails hint
        p.poly([(cx - sh // 2, 120), (cx - 6, 120), (cx - 8, 156), (cx - sh // 2 - 2, 150)], shadow)
        p.poly([(cx + 6, 120), (cx + sh // 2, 120), (cx + sh // 2 + 2, 150), (cx + 8, 156)], shadow)
        p.hline(cx - sh // 2, 76, sh, trim)
        return p.im
    # duster default, long
    p.poly(_torso_poly(cx, sh + 4, hip + 4, waist + 2, 76, 164, 3), main)
    p.rect(cx - 4, 86, 8, 70, shadow)
    _buttons(p, cx, 92, 5, trim)
    p.hline(cx - sh // 2 - 2, 76, 10, trim)
    p.hline(cx + sh // 2 - 8, 76, 10, trim)
    if "patch" in item["id"] or item["id"] == "coat_harlequin":
        _patches(p, cx, sh, item["colors"])
    if item["id"] == "coat_harlequin":
        for i, yy in enumerate(range(88, 160, 10)):
            col = main if i % 2 == 0 else shadow
            p.rect(cx - sh // 2 + 2, yy, 8, 8, "deep" if i % 2 == 0 else "crimson")
    return p.im


def draw_bottom(item, gender, build, ratio) -> Image.Image:
    p = Pix(PW, PH)
    sh, hip, _n, _j = metrics(gender, build, ratio)
    cx = 60
    waist = max(18, (sh + hip) // 2 - (8 if gender == "f" else 3))
    main, shadow, trim, hi = item["colors"]
    shape = item["shape"]
    if shape == "dress":
        p.poly(_torso_poly(cx, sh + 2, hip + 10, waist, 78, 167, 4), main)
        p.poly([(cx - 4, 84), (cx + 8, 100), (cx + 2, 166), (cx - 10, 166)], shadow)
        # stars
        for x, y in ((cx - 16, 104), (cx + 12, 120), (cx - 6, 136), (cx + 18, 148), (cx - 20, 150)):
            p.px(x, y, hi)
            p.px(x + 1, y, trim)
        p.hline(cx - 10, 80, 20, trim)
        return p.im
    if shape == "skirt":
        p.poly(
            [
                (cx - waist // 2, 132),
                (cx + waist // 2, 132),
                (cx + hip // 2 + 8, 167),
                (cx - hip // 2 - 8, 167),
            ],
            main,
        )
        p.poly([(cx - 2, 134), (cx + 6, 140), (cx + 2, 166), (cx - 6, 166)], shadow)
        p.hline(cx - waist // 2, 132, waist, trim)
        if "bustle" in item["id"]:
            p.ellipse(cx + hip // 3, 150, 8, 6, shadow)
            p.px(cx + hip // 3, 148, hi)
        return p.im
    if shape == "bloomers":
        p.rect(cx - hip // 2, 136, hip // 2 - 1, 28, main)
        p.rect(cx + 2, 136, hip // 2 - 1, 28, main)
        p.hline(cx - hip // 2, 136, hip, trim)
        p.hline(cx - hip // 2, 162, hip // 2 - 2, shadow)
        p.hline(cx + 2, 162, hip // 2 - 2, shadow)
        p.px(cx, 148, hi)
        return p.im
    if shape == "sash":
        p.rect(cx - waist // 2 - 2, 124, waist + 4, 10, main)
        p.rect(cx - waist // 2 - 2, 132, waist + 4, 2, shadow)
        p.rect(cx - 3, 126, 6, 6, trim)
        return p.im
    if shape == "tails":
        p.poly([(cx - sh // 2, 128), (cx - 4, 128), (cx - 10, 167), (cx - sh // 2 - 4, 160)], main)
        p.poly([(cx + 4, 128), (cx + sh // 2, 128), (cx + sh // 2 + 4, 160), (cx + 10, 167)], main)
        p.px(cx - sh // 2, 140, trim)
        p.px(cx + sh // 2, 140, trim)
        return p.im
    # trousers, only the top shows at the waist-up crop, plus a stripe
    p.rect(cx - hip // 2, 146, hip // 2 - 2, 22, main)
    p.rect(cx + 2, 146, hip // 2 - 2, 22, main)
    p.rect(cx - 2, 146, 4, 22, shadow)
    p.vline(cx - hip // 4, 148, 18, trim)
    p.vline(cx + hip // 4, 148, 18, hi if "gold" in item["id"] else trim)
    return p.im


def draw_hat(item) -> Image.Image:
    p = Pix(PW, PH)
    if item is None:
        return p.im
    main, shadow, trim, hi = item["colors"]
    cx = 60
    shape = item["shape"]
    if shape == "nightcap":
        p.poly([(cx - 16, 34), (cx + 14, 30), (cx + 8, 18), (cx - 20, 16), (cx - 8, 6), (cx + 4, 14)], main)
        p.ellipse(cx - 18, 14, 4, 3, shadow)
        p.px(cx - 18, 13, hi)
        p.ellipse(cx, 32, 16, 5, shadow)
    elif shape == "pin":
        p.ellipse(cx - 14, 30, 4, 4, main)
        p.ellipse(cx - 14, 30, 2, 2, "midnight")
        p.px(cx - 16, 28, hi)
    elif shape == "ribbon":
        p.poly([(cx - 6, 22), (cx + 4, 18), (cx + 10, 36), (cx + 2, 40), (cx - 2, 28)], main)
        p.poly([(cx + 2, 24), (cx + 16, 20), (cx + 18, 46), (cx + 8, 42)], shadow)
        p.px(cx + 4, 22, trim)
    elif shape == "crescent":
        # two soft horns and a crescent plaque, adult hat not a hood
        p.poly([(cx - 18, 30), (cx - 10, 8), (cx - 2, 28)], main)
        p.poly([(cx + 18, 30), (cx + 10, 8), (cx + 2, 28)], main)
        p.ellipse(cx, 30, 14, 6, shadow)
        p.ellipse(cx, 26, 6, 6, trim)
        p.ellipse(cx + 2, 26, 3, 4, "midnight")
        p.px(cx - 12, 16, hi)
        p.px(cx + 12, 14, hi)
    elif shape == "tophat":
        p.rect(cx - 10, 8, 20, 22, main)
        p.rect(cx - 16, 28, 32, 5, shadow)
        p.rect(cx - 10, 18, 20, 3, trim)
        p.px(cx + 4, 12, hi)
    elif shape == "veil":
        p.ellipse(cx, 24, 14, 6, main)
        p.rect(cx - 16, 28, 32, 28, shadow)
        for yy in range(30, 54, 3):
            p.hline(cx - 14, yy, 28, "plum_shadow")
        p.px(cx, 22, trim)
    elif shape == "hood":
        p.poly([(cx - 20, 40), (cx - 16, 16), (cx, 10), (cx + 16, 16), (cx + 20, 40), (cx + 12, 36), (cx, 22), (cx - 12, 36)], main)
        p.hline(cx - 12, 34, 24, trim)
        p.px(cx, 16, hi)
    return p.im


def draw_acc(item) -> Image.Image:
    p = Pix(PW, PH)
    if item is None:
        return p.im
    main, shadow, trim, hi = item["colors"]
    cx = 60
    shape = item["shape"]
    if shape == "ruff":
        for i, rad in enumerate((16, 13, 10)):
            p.ellipse(cx, 70, rad, 7, main if i % 2 == 0 else shadow)
        p.ellipse(cx, 70, 6, 4, "midnight")
        p.px(cx - 8, 68, hi)
    elif shape == "scarf":
        p.poly([(cx - 18, 66), (cx + 18, 64), (cx + 14, 82), (cx - 16, 84)], main)
        p.poly([(cx + 4, 74), (cx + 14, 74), (cx + 18, 118), (cx + 8, 120)], shadow)
        p.hline(cx - 16, 74, 20, trim)
        for yy in range(84, 116, 6):
            p.px(cx + 12, yy, hi)
    elif shape == "brooch":
        p.ellipse(cx, 78, 4, 4, main)
        p.ellipse(cx, 78, 2, 2, "midnight")
        p.px(cx - 1, 77, hi)
    elif shape == "choker":
        p.rect(cx - 14, 66, 28, 5, main)
        p.ellipse(cx, 68, 3, 3, trim)
        p.px(cx, 67, hi)
    elif shape == "gloves":
        # hands sit near y=140, x around shoulders; draw both cuffs broadly
        p.ellipse(28, 142, 6, 6, main)
        p.ellipse(92, 142, 6, 6, main)
        p.px(26, 140, trim)
        p.px(90, 140, trim)
        p.px(30, 144, hi)
        p.px(94, 144, hi)
    elif shape == "boa":
        y = 72
        x = 24
        while x < 96:
            p.ellipse(x, y + (0 if (x // 6) % 2 == 0 else 2), 5, 4, main if (x // 8) % 2 == 0 else shadow)
            x += 7
        p.px(40, 70, hi)
        p.px(70, 74, trim)
    return p.im


# --- isometric ----------------------------------------------------------------

def iso_metrics(gender: str, build: int, height: int):
    head_h = 6 if height == 0 else 7
    head_top = {0: 22, 1: 14, 2: 7}[height]
    shoulder = 9 + build * 2 + (1 if gender == "m" else 0)
    return head_top, head_h, shoulder


def draw_iso_body(gender, build, height, tone, direction, frame) -> Image.Image:
    p = Pix(IW, IH)
    main, mid, shadow = TONE_COLORS[tone]
    top, hh, sh = iso_metrics(gender, build, height)
    cx = 20
    head_cx = cx + (2 if direction == "e" else 0)
    # legs, feet pinned at y=61
    leg_y = 46
    leg_h = 61 - leg_y
    step = 2 if frame else 0
    if direction == "n":
        p.rect(cx - 3, leg_y, 3, leg_h - step, "night")
        p.rect(cx + 1, leg_y, 3, leg_h - (0 if frame else 2), "deep")
    elif direction == "e":
        p.rect(cx - 1, leg_y + step, 3, leg_h - step, "night")
        p.rect(cx + 2, leg_y, 3, leg_h - (0 if frame else 1), "deep")
    else:
        p.rect(cx - 4, leg_y + (step if frame else 0), 3, leg_h - (step if frame else 0), "night")
        p.rect(cx + 1, leg_y + (0 if frame else step), 3, leg_h - (0 if frame else step), "deep")
    # shoes
    p.rect(cx - 5, 59, 4, 2, "burgundy_shadow")
    p.rect(cx + 1, 59, 4, 2, "warm_shadow")
    # torso shirt
    ty = top + hh - 1
    th = max(8, 46 - ty)
    if direction == "e":
        p.rect(cx - 1, ty, sh - 2, th, "lantern")
        p.rect(cx - 1, ty, 2, th, "warm_cream")
    else:
        p.rect(cx - sh // 2, ty, sh, th, "lantern")
        p.rect(cx - sh // 2, ty, 2, th, "warm_cream")
    # arms
    if direction != "e":
        swing = 1 if frame else 0
        p.rect(cx - sh // 2 - 2, ty + 2 + swing, 2, max(6, th - 2), mid)
        p.rect(cx + sh // 2, ty + 2, 2, max(6, th - 2 - swing), mid)
    else:
        p.rect(cx + sh // 2 - 2, ty + 2, 2, max(6, th - 3), mid)
    # neck and head
    p.rect(head_cx - 1, top + hh - 2, 3 if gender == "m" else 2, 3, mid)
    hw = 4 if gender == "f" else 5
    p.rect(head_cx - hw, top, hw * 2, hh, main)
    p.px(head_cx - hw, top, (0, 0, 0, 0))
    p.px(head_cx + hw - 1, top, (0, 0, 0, 0))
    # chin shadow
    p.hline(head_cx - hw + 1, top + hh - 1, hw * 2 - 2, shadow)
    if direction == "s":
        ey = top + 2
        p.px(head_cx - 2, ey, "midnight")
        p.px(head_cx + 1, ey, "midnight")
        p.px(head_cx, ey + 2, shadow)
        p.hline(head_cx - 1, ey + 3, 3, "mauve")
    elif direction == "e":
        p.px(head_cx + 2, top + 2, "midnight")
        p.px(head_cx + hw - 1, top + 3, shadow)
        p.px(head_cx + 1, top + hh - 3, "mauve")
    return p.im


def draw_iso_hair(style, color, direction) -> Image.Image:
    """Hair placed for the medium height (head top 14). Godot shifts it."""
    p = Pix(IW, IH)
    shadow = {
        "midnight": "void",
        "bruised": "plum_shadow",
        "burgundy": "burgundy_shadow",
        "gold": "brass",
        "mist": "pale",
        "rust": "warm_shadow",
    }[color]
    top = 14
    cx = 20 if direction != "e" else 22
    if direction == "n":
        p.rect(cx - 5, top - 1, 10, 8, color)
        if style in (1, 5, 7):
            p.rect(cx - 6, top + 6, 3, 14, color)
            p.rect(cx + 3, top + 6, 3, 14, color)
            p.px(cx - 6, top + 16, shadow)
        elif style == 2:
            p.ellipse(cx + 3, top + 10, 3, 3, color)
        elif style == 4:
            p.rect(cx - 6, top + 4, 12, 6, color)
        else:
            p.rect(cx - 5, top + 5, 10, 3, color)
        p.hline(cx - 4, top + 6, 8, shadow)
        return p.im
    # cap
    tall = 3 if style == 6 else 2
    p.rect(cx - 5, top - tall, 10, 4 + tall, color)
    if style == 3:
        p.hline(cx - 4, top + 3, 8, shadow)
    elif style == 0:
        p.rect(cx - 6, top + 2, 3, 6, color)
        p.rect(cx + 3, top + 1, 3, 5, color)
        p.vline(cx - 1, top - 1, 3, shadow)
    elif style == 1:
        p.rect(cx - 7, top + 2, 3, 16, color)
        p.rect(cx + 4, top + 2, 3, 15, color)
        p.px(cx - 7, top + 14, shadow)
        p.px(cx + 6, top + 12, shadow)
    elif style == 2:
        p.rect(cx - 5, top + 2, 3, 4, color)
        p.ellipse(cx + 4, top + 9, 3, 3, color)
    elif style == 4:
        p.rect(cx - 6, top + 2, 12, 7, color)
        p.hline(cx - 6, top + 8, 12, shadow)
    elif style == 5:
        p.rect(cx - 7, top - 1, 4, 14, color)
        p.rect(cx + 3, top - 1, 4, 14, color)
        p.px(cx - 1, top - 1, (0, 0, 0, 0))
        p.px(cx, top - 1, (0, 0, 0, 0))
    elif style == 6:
        p.rect(cx - 3, top - 5, 8, 4, color)
        p.px(cx + 2, top - 5, shadow)
    elif style == 7:
        p.rect(cx - 7, top + 3, 3, 14, color)
        p.rect(cx + 4, top + 3, 3, 14, color)
        p.px(cx - 6, top + 8, shadow)
        p.px(cx + 5, top + 10, shadow)
    if direction == "e":
        # knock out the face side so the profile reads
        p.rect(cx + 2, top + 1, 4, 5, (0, 0, 0, 0))
        p.rect(cx + 3, top - tall, 3, 3, color)
    return p.im


def draw_iso_makeup(kind, direction) -> Image.Image:
    p = Pix(IW, IH)
    if direction == "n":
        return p.im
    top = 14
    cx = 20 if direction == "s" else 22
    if direction == "e":
        if kind in (0, 1, 6):
            p.px(cx + 3, top + 3, "tear")
        if kind != 4:
            p.px(cx + 4, top + 4, "nose")
        if kind == 3:
            p.px(cx + 3, top + 2, "void")
        if kind == 5:
            p.px(cx + 3, top + 5, "crimson")
        return p.im
    # front
    if kind == 0:
        p.px(cx, top + 4, "nose")
        p.px(cx - 2, top + 3, "tear")
    elif kind == 1:
        p.px(cx, top + 4, "nose")
        p.px(cx - 2, top + 3, "tear")
        p.px(cx + 2, top + 3, "tear")
    elif kind == 2:
        p.px(cx, top + 4, "nose")
        p.px(cx - 3, top + 4, "twinkle")
        p.px(cx + 3, top + 4, "pale")
    elif kind == 3:
        p.px(cx - 2, top + 2, "void")
        p.px(cx + 1, top + 2, "void")
        p.px(cx, top + 4, "burgundy")
    elif kind == 4:
        p.px(cx, top + 5, "mauve")
    elif kind == 5:
        p.px(cx, top + 4, "nose")
        p.px(cx - 1, top + 5, "crimson")
        p.px(cx + 1, top + 5, "crimson")
    elif kind == 6:
        p.px(cx, top + 4, "nose")
        p.px(cx - 2, top + 3, "gold")
    elif kind == 7:
        p.px(cx - 2, top + 2, "glint")
        p.px(cx + 1, top + 2, "glint")
        p.px(cx + 2, top + 3, "gold")
    return p.im


def draw_iso_coat(item, gender, build, direction, frame) -> Image.Image:
    p = Pix(IW, IH)
    _top, hh, sh = iso_metrics(gender, build, 1)
    top = 14
    ty = top + hh - 1
    cx = 20 if direction != "e" else 21
    main, shadow, trim, hi = item["colors"]
    shape = item["shape"]
    length = 16 if shape in ("duster",) else 12 if shape != "bolero" else 7
    if shape == "cape":
        w = sh + 4
        p.rect(cx - w // 2, ty, w, length + 2, main)
        p.rect(cx - 1, ty, 2, length, shadow)
        p.px(cx, ty + 2, hi)
        return p.im
    if shape == "vest":
        p.rect(cx - sh // 2 + 1, ty, sh - 2, 9, main)
        if direction == "s":
            p.vline(cx, ty + 1, 7, trim)
        return p.im
    if shape == "bolero":
        p.rect(cx - sh // 2 - 1, ty, sh + 2, 6, main)
        p.hline(cx - sh // 2, ty, sh, trim)
        return p.im
    w = sh + (2 if shape == "duster" else 1)
    x0 = cx - w // 2
    p.rect(x0, ty, w, length, main)
    if direction != "n":
        p.rect(cx - 1, ty + 1, 2, length - 2, shadow)
        if frame == 0 and direction == "s":
            p.px(cx, ty + 3, trim)
            p.px(cx, ty + 6, trim)
    else:
        p.hline(x0, ty + length // 2, w, shadow)
    if shape == "jacket" and direction != "n":
        p.rect(x0, ty + length - 2, 2, 4, shadow)
        p.rect(x0 + w - 2, ty + length - 2, 2, 4, shadow)
    if "patch" in item["id"] and direction == "s":
        p.rect(x0 + 1, ty + 3, 3, 2, "rust")
        p.px(x0 + 1, ty + 3, "gold")
    if item["id"] == "coat_silk":
        p.px(cx + 2, ty + 2, hi)
    return p.im


def draw_iso_bottom(item, gender, build, direction, frame) -> Image.Image:
    p = Pix(IW, IH)
    _top, hh, sh = iso_metrics(gender, build, 1)
    cx = 20 if direction != "e" else 21
    main, shadow, trim, hi = item["colors"]
    shape = item["shape"]
    if shape == "dress":
        top = 14 + hh - 1
        p.rect(cx - sh // 2 - 1, top, sh + 3, 30, main)
        if direction != "n":
            p.px(cx - 2, top + 6, hi)
            p.px(cx + 2, top + 12, hi)
            p.px(cx, top + 18, trim)
        return p.im
    y = 46
    if shape == "skirt":
        p.rect(cx - sh // 2 - 1, y - 2, sh + 2, 12, main)
        p.hline(cx - sh // 2, y + 8, sh, shadow)
        return p.im
    if shape == "bloomers":
        p.rect(cx - 4, y, 3, 8, main)
        p.rect(cx + 1, y, 3, 8, main)
        return p.im
    if shape == "sash":
        p.rect(cx - sh // 2, 42, sh, 3, main)
        p.px(cx, 43, trim)
        return p.im
    if shape == "tails":
        p.rect(cx - sh // 2 - 1, 44, 2, 10, main)
        p.rect(cx + sh // 2 - 1, 44, 2, 10, main)
        return p.im
    # trousers
    step = 2 if frame else 0
    if direction == "e":
        p.rect(cx - 1, y + step, 3, 12 - step, main)
        p.rect(cx + 2, y, 2, 12, shadow)
    else:
        p.rect(cx - 4, y + (step if frame else 0), 3, 12, main)
        p.rect(cx + 1, y + (0 if frame else step), 3, 12, shadow if direction == "s" else main)
        if direction == "s":
            p.vline(cx - 3, y + 1, 8, trim)
    return p.im


def draw_iso_hat(item, direction) -> Image.Image:
    p = Pix(IW, IH)
    if item is None:
        return p.im
    main, shadow, trim, hi = item["colors"]
    top = 14
    cx = 20 if direction != "e" else 22
    shape = item["shape"]
    if shape == "nightcap":
        p.poly([(cx - 4, top + 1), (cx + 3, top), (cx - 6, top - 6), (cx - 2, top - 2)], main)
        p.px(cx - 6, top - 6, hi)
    elif shape == "pin":
        p.px(cx - 4, top + 1, main)
        p.px(cx - 4, top, hi)
    elif shape == "ribbon":
        p.rect(cx + 2, top - 2, 2, 6, main)
        p.px(cx + 3, top - 2, trim)
    elif shape == "crescent":
        p.rect(cx - 6, top - 6, 2, 6, main)
        p.rect(cx + 4, top - 6, 2, 6, main)
        p.px(cx - 5, top - 6, hi)
        p.px(cx + 5, top - 6, hi)
        p.hline(cx - 3, top, 6, trim)
    elif shape == "tophat":
        p.rect(cx - 3, top - 8, 6, 7, main)
        p.rect(cx - 5, top - 1, 10, 2, shadow)
        p.hline(cx - 3, top - 4, 6, trim)
    elif shape == "veil":
        p.rect(cx - 5, top - 2, 10, 2, main)
        if direction != "n":
            p.rect(cx - 5, top, 10, 6, shadow)
    elif shape == "hood":
        p.rect(cx - 6, top - 3, 12, 6, main)
        p.px(cx, top - 2, hi)
    return p.im


def draw_iso_acc(item, direction, frame) -> Image.Image:
    p = Pix(IW, IH)
    if item is None:
        return p.im
    main, shadow, trim, hi = item["colors"]
    cx = 20 if direction != "e" else 21
    shape = item["shape"]
    y = 22
    if shape == "ruff":
        p.hline(cx - 4, y, 8, main)
        p.hline(cx - 3, y + 1, 6, shadow)
    elif shape == "scarf":
        p.rect(cx - 5, y, 10, 3, main)
        p.rect(cx + 2, y + 2, 2, 8 + frame, shadow)
        p.px(cx + 2, y + 8, hi)
    elif shape == "brooch":
        if direction != "n":
            p.px(cx, y + 2, main)
            p.px(cx, y + 1, hi)
    elif shape == "choker":
        p.hline(cx - 3, y, 6, main)
        if direction == "s":
            p.px(cx, y, hi)
    elif shape == "gloves":
        p.px(cx - 6, 36, main)
        p.px(cx + 5, 36, main)
    elif shape == "boa":
        p.hline(cx - 6, y + 1, 12, main)
        p.px(cx - 4, y, trim)
        p.px(cx + 3, y + 1, hi)
    return p.im


class Sheet:
    def __init__(self, cell_w, cell_h, cols, pad=1):
        self.cell_w = cell_w
        self.cell_h = cell_h
        self.cols = cols
        self.pad = pad
        self.keys = []
        self.cells = []

    def add(self, key: str, im: Image.Image):
        if im.size != (self.cell_w, self.cell_h):
            raise ValueError(f"{key} is {im.size}, expected {(self.cell_w, self.cell_h)}")
        self.keys.append(key)
        self.cells.append(im)

    def save(self, path: Path) -> dict:
        n = len(self.cells)
        rows = (n + self.cols - 1) // self.cols
        pitch_x = self.cell_w + self.pad
        pitch_y = self.cell_h + self.pad
        sheet = Image.new("RGBA", (self.cols * pitch_x, max(1, rows * pitch_y)), (0, 0, 0, 0))
        for i, im in enumerate(self.cells):
            x = (i % self.cols) * pitch_x
            y = (i // self.cols) * pitch_y
            sheet.paste(im, (x, y))
        path.parent.mkdir(parents=True, exist_ok=True)
        sheet.save(path)
        return {
            "file": "res://assets/atlases/" + path.name,
            "cell": [self.cell_w, self.cell_h],
            "pad": self.pad,
            "cols": self.cols,
            "count": n,
            "keys": {k: i for i, k in enumerate(self.keys)},
        }


def build_atlases(assets: Path):
    portrait = Sheet(PW, PH, 16)
    iso = Sheet(IW, IH, 32)
    # bodies and hair and makeup, portraits
    for g in ("f", "m"):
        for b in range(3):
            for r in range(3):
                for t in range(3):
                    portrait.add(f"body_{g}_{b}_{r}_{t}", draw_body(g, b, r, t))
    for s in range(8):
        for ci, (_n, col) in enumerate(HAIR_COLORS):
            portrait.add(f"hair_{s}_{ci}", draw_hair(s, col))
    for m in range(8):
        portrait.add(f"mk_{m}", draw_makeup(m))
    portrait.add("hat_none", Image.new("RGBA", (PW, PH), (0, 0, 0, 0)))
    portrait.add("acc_none", Image.new("RGBA", (PW, PH), (0, 0, 0, 0)))
    for item in ITEMS:
        if item["slot"] == "coat":
            for g in ("f", "m"):
                for b in range(3):
                    for r in range(3):
                        portrait.add(f"coat_{item['id']}_{g}_{b}_{r}", draw_coat(item, g, b, r))
        elif item["slot"] == "bottom":
            for g in ("f", "m"):
                for b in range(3):
                    for r in range(3):
                        portrait.add(f"bot_{item['id']}_{g}_{b}_{r}", draw_bottom(item, g, b, r))
        elif item["slot"] == "hat":
            portrait.add(f"hat_{item['id']}", draw_hat(item))
        elif item["slot"] == "accessory":
            portrait.add(f"acc_{item['id']}", draw_acc(item))

    for g in ("f", "m"):
        for b in range(3):
            for h in range(3):
                for t in range(3):
                    for d in ("s", "e", "n"):
                        for f in (0, 1):
                            iso.add(
                                f"body_{g}_{b}_{h}_{t}_{d}_{f}",
                                draw_iso_body(g, b, h, t, d, f),
                            )
    for s in range(8):
        for ci, (_n, col) in enumerate(HAIR_COLORS):
            for d in ("s", "e", "n"):
                iso.add(f"hair_{s}_{ci}_{d}", draw_iso_hair(s, col, d))
    for m in range(8):
        for d in ("s", "e", "n"):
            iso.add(f"mk_{m}_{d}", draw_iso_makeup(m, d))
    empty_iso = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
    iso.add("hat_none", empty_iso.copy())
    iso.add("acc_none", empty_iso.copy())
    for item in ITEMS:
        if item["slot"] == "coat":
            for g in ("f", "m"):
                for b in range(3):
                    for d in ("s", "e", "n"):
                        for f in (0, 1):
                            iso.add(
                                f"coat_{item['id']}_{g}_{b}_{d}_{f}",
                                draw_iso_coat(item, g, b, d, f),
                            )
        elif item["slot"] == "bottom":
            for g in ("f", "m"):
                for b in range(3):
                    for d in ("s", "e", "n"):
                        for f in (0, 1):
                            iso.add(
                                f"bot_{item['id']}_{g}_{b}_{d}_{f}",
                                draw_iso_bottom(item, g, b, d, f),
                            )
        elif item["slot"] == "hat":
            for d in ("s", "e", "n"):
                iso.add(f"hat_{item['id']}_{d}", draw_iso_hat(item, d))
        elif item["slot"] == "accessory":
            for d in ("s", "e", "n"):
                for f in (0, 1):
                    iso.add(f"acc_{item['id']}_{d}_{f}", draw_iso_acc(item, d, f))

    atlas = {
        "portrait": portrait.save(assets / "atlases" / "portrait.png"),
        "iso": iso.save(assets / "atlases" / "iso.png"),
    }
    return atlas


def composite_portrait(look, equipped) -> Image.Image:
    g = "f" if look["gender"] == "female" else "m"
    b, r, t = look["build"], look["ratio"], look["tone"]
    im = draw_body(g, b, r, t)
    for slot, prefix, drawer in (
        ("bottom", "bot", draw_bottom),
        ("coat", "coat", draw_coat),
    ):
        iid = equipped.get(slot, "")
        if not iid:
            continue
        item = next(i for i in ITEMS if i["id"] == iid)
        layer = drawer(item, g, b, r)
        im.alpha_composite(layer)
    iid = equipped.get("accessory", "")
    # makeup then hair then acc then hat, matching the game
    im.alpha_composite(draw_makeup(look["makeup"]))
    color = HAIR_COLORS[look["hair_color"]][1]
    im.alpha_composite(draw_hair(look["hair"], color))
    if iid:
        item = next(i for i in ITEMS if i["id"] == iid)
        im.alpha_composite(draw_acc(item))
    hid = equipped.get("hat", "")
    if hid:
        item = next(i for i in ITEMS if i["id"] == hid)
        im.alpha_composite(draw_hat(item))
    return im


def bake_npc(spec) -> tuple[Image.Image, dict]:
    look = spec["look"]
    equipped = spec["equipped"]
    portrait = composite_portrait(look, equipped)
    isos = {}
    g = "f" if look["gender"] == "female" else "m"
    for d in ("s", "e", "n"):
        im = draw_iso_body(g, look["build"], look["height"], look["tone"], d, 0)
        for slot, fn in (("bottom", draw_iso_bottom), ("coat", draw_iso_coat)):
            iid = equipped.get(slot, "")
            if iid:
                item = next(i for i in ITEMS if i["id"] == iid)
                im.alpha_composite(fn(item, g, look["build"], d, 0))
        im.alpha_composite(draw_iso_makeup(look["makeup"], d))
        color = HAIR_COLORS[look["hair_color"]][1]
        hair = draw_iso_hair(look["hair"], color, d)
        # shift hair/hat/makeup/acc from medium head top 14 to this height
        delta = {0: 22, 1: 14, 2: 7}[look["height"]] - 14
        if delta:
            moved = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
            moved.paste(hair, (0, delta))
            hair = moved
        im.alpha_composite(hair)
        if equipped.get("accessory"):
            item = next(i for i in ITEMS if i["id"] == equipped["accessory"])
            acc = draw_iso_acc(item, d, 0)
            if delta:
                moved = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
                moved.paste(acc, (0, delta))
                acc = moved
            im.alpha_composite(acc)
        if equipped.get("hat"):
            item = next(i for i in ITEMS if i["id"] == equipped["hat"])
            hat = draw_iso_hat(item, d)
            if delta:
                moved = Image.new("RGBA", (IW, IH), (0, 0, 0, 0))
                moved.paste(hat, (0, delta))
                hat = moved
            im.alpha_composite(hat)
        isos[d] = im
    return portrait, isos


NPCS = [
    dict(
        id="marlowe",
        name="Marlowe",
        role="Lantern keeper",
        blurb="A tall man in his forties. Lantern soot in the creases of his hands.",
        look=dict(gender="male", build=2, height=2, ratio=2, tone=1, hair=0, hair_color=0, makeup=3),
        equipped=dict(coat="coat_ringmaster", bottom="bot_stripes", hat="", accessory="acc_scarf"),
    ),
    dict(
        id="vesper",
        name="Vesper",
        role="Ticket cutter",
        blurb="A woman with silver at the temples, cutting tickets like they still matter.",
        look=dict(gender="female", build=1, height=1, ratio=1, tone=0, hair=4, hair_color=4, makeup=0),
        equipped=dict(coat="coat_opera", bottom="bot_rust_skirt", hat="hat_ribbon", accessory="acc_brooch"),
    ),
    dict(
        id="bram",
        name="Bram",
        role="Quiet mender",
        blurb="Broad-shouldered, past his strongman years, mending crates without fuss.",
        look=dict(gender="male", build=2, height=2, ratio=2, tone=1, hair=3, hair_color=5, makeup=4),
        equipped=dict(coat="coat_waistcoat", bottom="bot_stripes", hat="", accessory="acc_gloves"),
    ),
    dict(
        id="nell",
        name="Nell",
        role="Circus tailor",
        blurb="The midway tailor. Adult, precise, and very sure about buttons.",
        look=dict(gender="female", build=1, height=1, ratio=0, tone=2, hair=2, hair_color=2, makeup=5),
        equipped=dict(coat="coat_silk", bottom="bot_starry", hat="hat_pin", accessory="acc_choker"),
    ),
]


def save_npcs(assets: Path):
    npc_dir = assets / "npc"
    npc_dir.mkdir(parents=True, exist_ok=True)
    meta = []
    for spec in NPCS:
        portrait, isos = bake_npc(spec)
        portrait.save(npc_dir / f"{spec['id']}_portrait.png")
        for d, im in isos.items():
            im.save(npc_dir / f"{spec['id']}_{d}.png")
        meta.append({k: spec[k] for k in ("id", "name", "role", "blurb")})
    return meta


def save_preview(path: Path):
    looks = []
    base_eq = dict(coat="coat_patchwork", bottom="bot_stripes", hat="hat_crescent", accessory="acc_ruff")
    samples = [
        dict(gender="female", build=1, height=1, ratio=1, tone=0, hair=1, hair_color=2, makeup=0),
        dict(gender="female", build=0, height=1, ratio=0, tone=2, hair=5, hair_color=4, makeup=6),
        dict(gender="female", build=2, height=2, ratio=2, tone=1, hair=6, hair_color=3, makeup=3),
        dict(gender="male", build=2, height=2, ratio=2, tone=1, hair=0, hair_color=0, makeup=3),
        dict(gender="male", build=0, height=0, ratio=1, tone=0, hair=3, hair_color=5, makeup=4),
        dict(gender="male", build=1, height=1, ratio=0, tone=2, hair=7, hair_color=1, makeup=1),
    ]
    row = Image.new("RGBA", (PW * len(samples), PH), (11, 8, 22, 255))
    for i, look in enumerate(samples):
        im = composite_portrait(look, base_eq)
        row.alpha_composite(im, (i * PW, 0))
    # iso strip under first look
    g = "f"
    look = samples[0]
    iso_row = Image.new("RGBA", (IW * 6, IH), (11, 8, 22, 255))
    for i, d in enumerate(("s", "e", "n", "s", "e", "n")):
        frame = i // 3
        im = draw_iso_body(g, look["build"], look["height"], look["tone"], d, frame)
        item = next(x for x in ITEMS if x["id"] == "coat_patchwork")
        im.alpha_composite(draw_iso_coat(item, g, look["build"], d, frame))
        bot = next(x for x in ITEMS if x["id"] == "bot_stripes")
        im.alpha_composite(draw_iso_bottom(bot, g, look["build"], d, frame))
        im.alpha_composite(draw_iso_makeup(look["makeup"], d))
        im.alpha_composite(draw_iso_hair(look["hair"], HAIR_COLORS[look["hair_color"]][1], d))
        im.alpha_composite(draw_iso_acc(next(x for x in ITEMS if x["id"] == "acc_ruff"), d, frame))
        im.alpha_composite(draw_iso_hat(next(x for x in ITEMS if x["id"] == "hat_crescent"), d))
        iso_row.alpha_composite(im, (i * IW, 0))
    sheet = Image.new("RGBA", (row.width, PH + IH + 8), (11, 8, 22, 255))
    sheet.paste(row, (0, 0))
    sheet.paste(iso_row, (0, PH + 4))
    path.parent.mkdir(parents=True, exist_ok=True)
    # scale x3 nearest for inspection
    big = sheet.resize((sheet.width * 3, sheet.height * 3), Image.NEAREST)
    big.save(path)


if __name__ == "__main__":
    save_preview(Path("/tmp/sad_preview.png"))
    print("preview", "/tmp/sad_preview.png")
