import numpy as np, wave, math, os
from PIL import Image, ImageDraw
SR = 22050
OUT = "/workspace/projects/sad-clown/game/assets/audio"
UIDIR = "/workspace/projects/sad-clown/game/assets/ui"
rng = np.random.default_rng(8)

def periodic_noise(n, lo, hi):
    spec = np.fft.rfft(rng.standard_normal(n))
    f = np.fft.rfftfreq(n, 1/SR)
    gain = np.zeros_like(f)
    band = (f >= lo) & (f <= hi)
    gain[band] = 1.0 / np.sqrt(np.maximum(f[band], 1.0))
    # smooth band edges
    return np.fft.irfft(spec * gain, n)

def norm(x, peak=0.6):
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak

def slow_lfo(n, cycles, depth=0.5, phase=0.0):
    t = np.arange(n) / n
    return 1.0 - depth + depth * (0.5 + 0.5 * np.sin(2*np.pi*cycles*t + phase))

def creak(n, t0, dur, f0, f1):
    out = np.zeros(n)
    s = int(t0*SR); L = int(dur*SR)
    if s + L > n: L = n - s
    tt = np.arange(L)/SR
    fr = f0 + (f1-f0)*(tt/max(dur,1e-3))
    ph = 2*np.pi*np.cumsum(fr)/SR
    env = np.sin(np.pi*tt/max(dur,1e-3))**2
    stick = 0.6 + 0.4*np.sin(2*np.pi*7.0*tt)**2
    out[s:s+L] = np.sin(ph) * env * stick
    return out

def clack(n, t0, f=180.0):
    out = np.zeros(n); s = int(t0*SR); L = int(0.25*SR)
    if s+L > n: L = n-s
    tt = np.arange(L)/SR
    out[s:s+L] = (np.sin(2*np.pi*f*tt) + 0.4*np.sin(2*np.pi*f*2.7*tt)) * np.exp(-tt*22)
    return out

def bell(n, t0, f, decay=1.6, amp=1.0):
    out = np.zeros(n); s = int(t0*SR)
    L = min(int(4.0*SR), n - s)
    if L <= 0: return out
    tt = np.arange(L)/SR
    tone = np.sin(2*np.pi*f*tt) + 0.35*np.sin(2*np.pi*f*2.76*tt)*np.exp(-tt*2.5) + 0.15*np.sin(2*np.pi*f*5.4*tt)*np.exp(-tt*5)
    out[s:s+L] = tone * np.exp(-tt/decay) * np.minimum(1.0, tt*200) * amp
    return out

def whistle(n, t0, f=740.0, dur=1.8):
    out = np.zeros(n); s = int(t0*SR); L = min(int(dur*SR), n-s)
    tt = np.arange(L)/SR
    env = np.sin(np.pi*tt/dur)**1.5
    vib = 1.0 + 0.004*np.sin(2*np.pi*5.0*tt)
    tone = np.sin(2*np.pi*f*vib*tt) + 0.5*np.sin(2*np.pi*f*1.5*vib*tt) + 0.12*np.sin(2*np.pi*f*2*tt)
    out[s:s+L] = tone * env
    return out

def hum(n, f, cycles_mod):
    t = np.arange(n)/SR
    k = round(f * n / SR)  # integer cycles -> seamless
    return np.sin(2*np.pi*k*np.arange(n)/n) * slow_lfo(n, cycles_mod, 0.35)

def save_wav(name, x):
    x = np.clip(x, -1, 1)
    data = (x*32767*0.9).astype(np.int16)
    with wave.open(os.path.join(OUT, name), "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(data.tobytes())
    print(name, len(x)/SR, "s", os.path.getsize(os.path.join(OUT, name))//1024, "KB")

def seamless(x):
    cf = int(0.3*SR)
    ramp = np.linspace(0, 1, cf)
    head = x[:cf].copy(); tail = x[-cf:].copy()
    x[:cf] = head*ramp + tail*(1-ramp)
    return x[:-cf]

D = 16.0
n0 = int((D + 0.3) * SR)

# Train carts: warm wooden creak + soft lantern hum
x = norm(periodic_noise(n0, 40, 500), 0.35) * slow_lfo(n0, 3, 0.6)
x += 0.22*hum(n0, 110.0, 2) + 0.08*hum(n0, 220.0, 3)
x += 0.55*creak(n0, 2.1, 1.6, 140, 190) + 0.45*creak(n0, 7.4, 2.0, 175, 130) + 0.5*creak(n0, 12.2, 1.3, 150, 200)
x += 0.35*clack(n0, 4.9, 150) + 0.3*clack(n0, 5.35, 150) + 0.35*clack(n0, 10.1, 140) + 0.3*clack(n0, 10.55, 140)
save_wav("amb_train_cart.wav", norm(seamless(x), 0.55))

# Lantern row / fortune tent: twilight breeze + faint velvet rustle
x = norm(periodic_noise(n0, 120, 1400), 0.5) * slow_lfo(n0, 2, 0.75)
x += norm(periodic_noise(n0, 1800, 5000), 0.12) * slow_lfo(n0, 5, 0.8, 1.0)
x += norm(periodic_noise(n0, 30, 200), 0.25) * slow_lfo(n0, 4, 0.5, 2.0)
save_wav("amb_lantern_breeze.wav", norm(seamless(x), 0.5))

# Big top: hushed tent air + distant soft chimes
x = norm(periodic_noise(n0, 60, 700), 0.4) * slow_lfo(n0, 3, 0.6, 0.7)
for t0, f in [(1.5, 1318.5), (1.9, 1568.0), (5.6, 1760.0), (6.0, 1318.5), (9.8, 1568.0), (13.1, 1975.5), (13.5, 1760.0)]:
    x += 0.10*bell(n0, t0, f, 1.3)
save_wav("amb_big_top.wav", norm(seamless(x), 0.5))

# Station: cool midnight breeze + distant whistle resonance
x = norm(periodic_noise(n0, 150, 2200), 0.5) * slow_lfo(n0, 3, 0.7, 1.5)
x += norm(periodic_noise(n0, 40, 180), 0.2)
x += 0.16*whistle(n0, 5.0, 740.0, 2.2) + 0.10*whistle(n0, 12.0, 622.0, 1.6)
save_wav("amb_station.wav", norm(seamless(x), 0.5))

# ---- Milestone stamp icons (24x24), locked silhouette + unlocked wax/brass seal ----
S = 24
def scallop_mask():
    m = Image.new("L", (S*4, S*4), 0)
    d = ImageDraw.Draw(m)
    c = S*2; R = 38
    d.ellipse([c-R, c-R, c+R, c+R], fill=255)
    for i in range(12):
        a = i/12*2*math.pi
        x = c + math.cos(a)*R; y = c + math.sin(a)*R
        d.ellipse([x-9, y-9, x+9, y+9], fill=255)
    return m.resize((S, S), Image.LANCZOS)

MASK = scallop_mask()

def glyph(d, kind, col, cx=12, cy=12):
    if kind == "curtain":
        d.polygon([(cx-5, cy+5), (cx-4, cy-5), (cx-1, cy-5), (cx-2, cy+5)], fill=col)
        d.polygon([(cx+5, cy+5), (cx+4, cy-5), (cx+1, cy-5), (cx+2, cy+5)], fill=col)
        d.line([(cx-6, cy-5), (cx+6, cy-5)], fill=col)
    elif kind == "heart":
        d.ellipse([cx-4, cy-3, cx, cy+1], fill=col); d.ellipse([cx, cy-3, cx+4, cy+1], fill=col)
        d.polygon([(cx-4, cy), (cx+4, cy), (cx, cy+5)], fill=col)
    elif kind == "crown":
        d.polygon([(cx-5, cy+4), (cx-5, cy-3), (cx-2, cy), (cx, cy-5), (cx+2, cy), (cx+5, cy-3), (cx+5, cy+4)], fill=col)
    elif kind == "hanger":
        d.line([(cx, cy-5), (cx, cy-3)], fill=col); d.arc([cx-1, cy-6, cx+2, cy-3], 180, 90, fill=col)
        d.polygon([(cx-6, cy+3), (cx, cy-2), (cx+6, cy+3)], outline=col)
        d.line([(cx-6, cy+3), (cx+6, cy+3)], fill=col)
    elif kind == "drop":
        d.ellipse([cx-3, cy-1, cx+3, cy+5], fill=col); d.polygon([(cx-3, cy+1), (cx, cy-6), (cx+3, cy+1)], fill=col)
    elif kind == "ring":
        d.ellipse([cx-5, cy-5, cx+5, cy+5], outline=col); d.ellipse([cx-4, cy-4, cx+4, cy+4], outline=col)
        d.line([(cx-2, cy+5), (cx, cy+1)], fill=col)
    elif kind == "star":
        pts = []
        for i in range(10):
            a = -math.pi/2 + i*math.pi/5; r = 6 if i % 2 == 0 else 2.6
            pts.append((cx + math.cos(a)*r, cy + math.sin(a)*r))
        d.polygon(pts, fill=col)
    elif kind == "laurel":
        d.arc([cx-6, cy-6, cx+6, cy+6], 30, 150, fill=col); d.arc([cx-6, cy-6, cx+6, cy+6], 210, 330, fill=col)
        d.polygon([(cx, cy-3), (cx+3, cy), (cx, cy+3), (cx-3, cy)], fill=col)
    elif kind == "paw":
        d.ellipse([cx-3, cy-1, cx+3, cy+5], fill=col)
        for dx, dy in [(-4, -3), (-1.5, -5), (1.5, -5), (4, -3)]:
            d.ellipse([cx+dx-1.2, cy+dy-1.2, cx+dx+1.2, cy+dy+1.2], fill=col)
    elif kind == "envelope":
        d.rectangle([cx-6, cy-4, cx+6, cy+4], outline=col)
        d.line([(cx-6, cy-4), (cx, cy+1), (cx+6, cy-4)], fill=col)

KINDS = ["curtain", "heart", "crown", "hanger", "drop", "ring", "star", "laurel", "paw", "envelope"]

def make_locked():
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    base = Image.new("RGBA", (S, S), (46, 34, 66, 255))
    im.paste(base, (0, 0), MASK)
    d = ImageDraw.Draw(im)
    # rim
    edge = MASK.point(lambda v: 255 if v > 120 else 0)
    rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    er = edge.filter(__import__("PIL.ImageFilter", fromlist=["x"]).FIND_EDGES)
    rim.paste(Image.new("RGBA", (S, S), (92, 72, 110, 255)), (0, 0), er)
    im.alpha_composite(rim)
    d = ImageDraw.Draw(im)
    d.ellipse([7, 7, 17, 17], outline=(78, 60, 96, 255))
    # question mark
    q = (104, 84, 128, 255)
    d.arc([9, 8, 15, 13], 180, 60, fill=q)
    d.line([(13, 12), (12, 14)], fill=q)
    d.point((12, 16), fill=q)
    return im

def make_unlocked(kind, wax):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    if wax:
        body, dark, light, glyph_c = (150, 32, 52, 255), (92, 16, 34, 255), (206, 70, 84, 255), (244, 206, 120, 255)
    else:
        body, dark, light, glyph_c = (196, 146, 62, 255), (120, 82, 30, 255), (246, 214, 132, 255), (70, 40, 20, 255)
    im.paste(Image.new("RGBA", (S, S), body), (0, 0), MASK)
    from PIL import ImageFilter
    edge = MASK.point(lambda v: 255 if v > 120 else 0).filter(ImageFilter.FIND_EDGES)
    rim = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    rim.paste(Image.new("RGBA", (S, S), dark), (0, 0), edge)
    im.alpha_composite(rim)
    d = ImageDraw.Draw(im)
    d.ellipse([5, 5, 19, 19], outline=dark)
    d.arc([5, 5, 19, 19], 190, 300, fill=light)
    d.arc([2, 2, 9, 8], 180, 270, fill=light)
    glyph(d, kind, glyph_c)
    return im

make_locked().save(os.path.join(UIDIR, "stamp_locked.png"))
for i, k in enumerate(KINDS):
    make_unlocked(k, wax=(i % 2 == 1)).save(os.path.join(UIDIR, "stamp_%02d.png" % (i+1)))
# Brass Scrapbook Seal keepsake icon (28x28)
seal = make_unlocked("star", False).resize((28, 28), Image.NEAREST)
seal.save(os.path.join(UIDIR, "icons", "ks_scrapbook_seal.png"))
# preview sheet
sheet = Image.new("RGBA", (S*11, S*2), (20, 14, 34, 255))
sheet.paste(make_locked(), (0, 0), make_locked())
for i in range(10):
    s = Image.open(os.path.join(UIDIR, "stamp_%02d.png" % (i+1)))
    sheet.paste(s, ((i+1)*S, 0), s)
sheet.resize((S*11*6, S*2*6), Image.NEAREST).save("/workspace/projects/sad-clown/screenshots/v08-stamp-sheet.png")
print("stamps done")
