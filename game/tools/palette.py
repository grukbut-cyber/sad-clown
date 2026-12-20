"""Locked v2 palette for Sad Clown. Every generated pixel uses these colors."""

PALETTE = [
    ("void", "0B0816"),
    ("midnight", "17112B"),
    ("deep", "241A40"),
    ("night", "322454"),
    ("bruised", "44306A"),
    ("plum", "5C437F"),
    ("twilight", "7E66A0"),
    ("pale", "A895C4"),
    ("mist", "CFC3E2"),
    ("plum_shadow", "3A2448"),
    ("burgundy_shadow", "2E1322"),
    ("burgundy", "55203A"),
    ("crimson", "7E2E42"),
    ("rust", "A34A3C"),
    ("burnt", "C96E3A"),
    ("amber", "E9A25A"),
    ("warm_shadow", "5A4036"),
    ("cream_shade", "8E6250"),
    ("warm_cream", "C2947A"),
    ("lantern", "ECC9A4"),
    ("mauve", "6E4A72"),
    ("moon", "E9DFC8"),
    ("paint", "BDB3C6"),
    ("nose", "9E3B45"),
    ("tear", "6E86B8"),
    ("brass", "8C6A33"),
    ("gold", "C29A4E"),
    ("twinkle", "EBCB7A"),
    ("glint", "F8E9B8"),
]

HEX = {name: value for name, value in PALETTE}
RGB = {
    name: (int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16), 255)
    for name, value in PALETTE
}
ALLOWED = {rgb[:3] for rgb in RGB.values()}


def rgba(name: str) -> tuple:
    return RGB[name]


def rgb(name: str) -> tuple:
    return RGB[name][:3]
