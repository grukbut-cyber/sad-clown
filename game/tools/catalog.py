"""Wardrobe, shop, and decor catalog. Art generator and JSON export share this."""

# stats are added on top of base stats. Prices are Moon Tokens. starter pieces are owned at new game.
# slot: coat, bottom, hat, accessory

ITEMS = [
    # --- coats / tops (starters) ---
    dict(id="coat_patchwork", name="Patchwork Duster", slot="coat", shape="duster",
         starter=True, price=0, stats={"cozy": 1},
         colors=("burgundy", "rust", "plum", "gold")),
    dict(id="coat_waistcoat", name="Plum Waistcoat", slot="coat", shape="vest",
         starter=True, price=0, stats={"bold": 1},
         colors=("plum", "night", "gold", "pale")),
    dict(id="coat_capelet", name="Burgundy Capelet", slot="coat", shape="cape",
         starter=True, price=0, stats={"moon": 1},
         colors=("burgundy", "burgundy_shadow", "gold", "crimson")),
    # coats shop
    dict(id="coat_opera", name="Velvet Opera Coat", slot="coat", shape="duster",
         starter=False, price=12, stats={"bold": 2, "tears": 1},
         colors=("crimson", "burgundy", "gold", "lantern")),
    dict(id="coat_ringmaster", name="Ringmaster Jacket", slot="coat", shape="jacket",
         starter=False, price=10, stats={"bold": 2},
         colors=("rust", "burgundy_shadow", "twinkle", "warm_cream")),
    dict(id="coat_silk", name="Lantern Silk Wrap", slot="coat", shape="wrap",
         starter=False, price=8, stats={"moon": 1, "cozy": 1},
         colors=("burnt", "rust", "amber", "glint")),
    dict(id="coat_bolero", name="Quilted Bolero", slot="coat", shape="bolero",
         starter=False, price=7, stats={"cozy": 2},
         colors=("mauve", "plum_shadow", "gold", "pale")),
    dict(id="coat_moth", name="Mothwing Capelet", slot="coat", shape="cape",
         starter=False, price=9, stats={"moon": 2},
         colors=("night", "midnight", "pale", "twinkle")),
    dict(id="coat_harlequin", name="Harlequin Longcoat", slot="coat", shape="duster",
         starter=False, price=11, stats={"tears": 1, "bold": 1},
         colors=("deep", "crimson", "gold", "moon")),
    # bottoms / dresses starters
    dict(id="bot_stripes", name="Striped Trousers", slot="bottom", shape="trousers",
         starter=True, price=0, stats={"bold": 1},
         colors=("deep", "plum", "gold", "night")),
    dict(id="bot_rust_skirt", name="Rust Skirt", slot="bottom", shape="skirt",
         starter=True, price=0, stats={"cozy": 1},
         colors=("rust", "burgundy", "gold", "cream_shade")),
    dict(id="bot_bloomers", name="Violet Bloomers", slot="bottom", shape="bloomers",
         starter=True, price=0, stats={"tears": 1},
         colors=("plum", "night", "pale", "gold")),
    # bottoms shop
    dict(id="bot_starry", name="Starry Night Dress", slot="bottom", shape="dress",
         starter=False, price=14, stats={"moon": 2, "cozy": 1},
         colors=("midnight", "deep", "twinkle", "pale")),
    dict(id="bot_bustle", name="Crimson Bustle", slot="bottom", shape="skirt",
         starter=False, price=9, stats={"bold": 1, "tears": 1},
         colors=("crimson", "burgundy_shadow", "gold", "lantern")),
    dict(id="bot_goldthread", name="Gold-Thread Trousers", slot="bottom", shape="trousers",
         starter=False, price=8, stats={"bold": 1, "moon": 1},
         colors=("plum_shadow", "night", "twinkle", "gold")),
    dict(id="bot_sash", name="Antique Sash", slot="bottom", shape="sash",
         starter=False, price=5, stats={"cozy": 1},
         colors=("gold", "brass", "burgundy", "glint")),
    dict(id="bot_tail", name="Tailcoat Tails", slot="bottom", shape="tails",
         starter=False, price=6, stats={"bold": 1},
         colors=("burgundy", "midnight", "gold", "warm_cream")),
    # hats starters (crescent is found, not starter)
    dict(id="hat_nightcap", name="Soft Nightcap", slot="hat", shape="nightcap",
         starter=True, price=0, stats={"cozy": 1},
         colors=("burgundy", "crimson", "gold", "lantern")),
    dict(id="hat_pin", name="Brass Moon Pin", slot="hat", shape="pin",
         starter=True, price=0, stats={"moon": 1},
         colors=("gold", "brass", "twinkle", "glint")),
    dict(id="hat_ribbon", name="Drooped Ribbon", slot="hat", shape="ribbon",
         starter=True, price=0, stats={"tears": 1},
         colors=("mauve", "pale", "gold", "burgundy")),
    # hats shop + special
    dict(id="hat_crescent", name="Crescent Clown Hat", slot="hat", shape="crescent",
         starter=False, price=0, special=True, stats={"moon": 2, "bold": 1},
         colors=("moon", "paint", "gold", "twinkle")),
    dict(id="hat_tophat", name="Ticket-Stub Top Hat", slot="hat", shape="tophat",
         starter=False, price=10, stats={"bold": 2},
         colors=("midnight", "deep", "gold", "rust")),
    dict(id="hat_veil", name="Widow Veil", slot="hat", shape="veil",
         starter=False, price=8, stats={"tears": 2},
         colors=("midnight", "plum_shadow", "pale", "mist")),
    dict(id="hat_hood", name="Lantern Hood", slot="hat", shape="hood",
         starter=False, price=7, stats={"cozy": 1, "moon": 1},
         colors=("burnt", "rust", "amber", "burgundy")),
    # accessories starters
    dict(id="acc_ruff", name="Ruffled Collar", slot="accessory", shape="ruff",
         starter=True, price=0, stats={"cozy": 1},
         colors=("lantern", "warm_cream", "cream_shade", "moon")),
    dict(id="acc_scarf", name="Knit Dusk Scarf", slot="accessory", shape="scarf",
         starter=True, price=0, stats={"tears": 1, "cozy": 1},
         colors=("mauve", "plum", "gold", "pale")),
    dict(id="acc_brooch", name="Moon Brooch", slot="accessory", shape="brooch",
         starter=True, price=0, stats={"moon": 1},
         colors=("twinkle", "gold", "brass", "glint")),
    # accessories shop
    dict(id="acc_tears", name="Tear-Stitch Scarf", slot="accessory", shape="scarf",
         starter=False, price=6, stats={"tears": 2},
         colors=("tear", "night", "mist", "pale")),
    dict(id="acc_choker", name="Brass Bell Choker", slot="accessory", shape="choker",
         starter=False, price=5, stats={"bold": 1},
         colors=("brass", "gold", "twinkle", "warm_shadow")),
    dict(id="acc_gloves", name="Moon-Button Gloves", slot="accessory", shape="gloves",
         starter=False, price=6, stats={"cozy": 1, "moon": 1},
         colors=("moon", "paint", "gold", "cream_shade")),
    dict(id="acc_boa", name="Dusty Feather Boa", slot="accessory", shape="boa",
         starter=False, price=9, stats={"tears": 1, "bold": 1},
         colors=("pale", "plum", "mist", "gold")),
]

assert sum(1 for i in ITEMS if not i.get("starter") and not i.get("special")) >= 12

DECOR = {
    "curtains": [
        dict(id="bare", name="Bare rods", unlock="start"),
        dict(id="velvet", name="Burgundy velvet", unlock="start"),
        dict(id="stars", name="Gold-star sheers", unlock="curio_scrap"),
    ],
    "rug": [
        dict(id="bare", name="Bare boards", unlock="start"),
        dict(id="crescent", name="Crescent rug", unlock="start"),
        dict(id="runner", name="Rust runner", unlock="curio_scrap"),
    ],
    "cushions": [
        dict(id="plain", name="Plain cushions", unlock="start"),
        dict(id="moons", name="Moon cushions", unlock="start"),
        dict(id="stars", name="Star cushions", unlock="curio_glass"),
    ],
    "shelf": [
        dict(id="empty", name="Empty shelf", unlock="start"),
        dict(id="curios", name="Curio shelf", unlock="curio_glass"),
        dict(id="bottles", name="Lantern bottles", unlock="start"),
    ],
}

HAIR_STYLES = [
    "Side part",
    "Long waves",
    "Low bun",
    "Cropped",
    "Jaw bob",
    "Curtain hair",
    "Swept up",
    "Low twists",
]
HAIR_COLORS = [
    ("Midnight", "midnight"),
    ("Bruise", "bruised"),
    ("Burgundy", "burgundy"),
    ("Antique", "gold"),
    ("Mist", "mist"),
    ("Rust", "rust"),
]
MAKEUP = [
    "Single tear",
    "Twin tears",
    "Star and moon",
    "Goth eyes",
    "Subtle line",
    "Dramatic lips",
    "Crescent tear",
    "Diamond eyes",
]
TONES = ["Lantern paint", "Warm paint", "Moon paint"]
BUILDS = ["Slender", "Balanced", "Broad"]
HEIGHTS = ["Shorter", "Average", "Tall"]
RATIOS = ["Hips", "Even", "Shoulders"]

TONE_COLORS = {
    0: ("lantern", "warm_cream", "cream_shade"),
    1: ("warm_cream", "cream_shade", "warm_shadow"),
    2: ("moon", "paint", "warm_cream"),
}
