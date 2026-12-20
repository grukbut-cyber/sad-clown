import math
import random
import struct
import wave
from pathlib import Path

OUT_DIR = Path("/workspace/projects/sad-clown/game/assets/audio")
OUT_DIR.mkdir(parents=True, exist_ok=True)
SR = 22050


def write_wav(path: Path, samples):
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        buf = bytearray()
        for s in samples:
            v = max(-1.0, min(1.0, s))
            buf.extend(struct.pack("<h", int(v * 32767)))
        wf.writeframes(bytes(buf))


def midi_to_hz(m):
    return 440.0 * (2.0 ** ((m - 69) / 12.0))


def add_bell_note(buf, start_s, dur_s, freq, amp, wrap=False):
    n_total = len(buf)
    i0 = int(start_s * SR)
    n_note = int(dur_s * SR)
    for k in range(n_note):
        t = k / SR
        # Soft attack (8ms), warm exponential bell decay
        atk = min(1.0, t / 0.008)
        env = atk * math.exp(-t * 2.4)
        # Warm music-box celesta partials (fundamental + soft 2nd + delicate 3rd)
        s = (
            math.sin(2.0 * math.pi * freq * t) * 0.72
            + math.sin(2.0 * math.pi * freq * 2.0 * t) * 0.20 * math.exp(-t * 3.5)
            + math.sin(2.0 * math.pi * freq * 3.0 * t) * 0.08 * math.exp(-t * 6.0)
        )
        idx = i0 + k
        if wrap:
            idx %= n_total
            buf[idx] += s * env * amp
        elif idx < n_total:
            buf[idx] += s * env * amp


def add_pad_chord(buf, start_s, dur_s, freqs, amp, wrap=False):
    n_total = len(buf)
    i0 = int(start_s * SR)
    n_note = int(dur_s * SR)
    for k in range(n_note):
        t = k / SR
        # Smooth cosine swell for zero-click warm accordion/strings pad
        frac = t / max(0.001, dur_s)
        env = math.sin(math.pi * frac) ** 0.7
        s = 0.0
        for f in freqs:
            s += math.sin(2.0 * math.pi * f * t) * 0.65
            s += math.sin(2.0 * math.pi * f * 2.0 * t) * 0.12
        s /= max(1, len(freqs))
        idx = i0 + k
        if wrap:
            idx %= n_total
            buf[idx] += s * env * amp
        elif idx < n_total:
            buf[idx] += s * env * amp


def gen_bgm_twilight_waltz():
    # 16 bars of cozy, melancholic 3/4 twilight circus waltz in D minor
    # Beat = 0.40s -> 1 bar (3 beats) = 1.20s -> 16 bars = 19.20s exact loop!
    beat = 0.40
    bar = beat * 3.0
    total_s = bar * 16.0
    n = int(round(total_s * SR))
    buf = [0.0] * n

    # Chord progression (16 bars): Dm | Dm | Gm | A7 | Bb | F | Gm | A7 | Dm | F | Bb | Gm | Dm | A7 | Dm | A7
    chords = [
        [50, 57, 62],  # Dm
        [50, 57, 62],  # Dm
        [43, 55, 58],  # Gm
        [45, 55, 61],  # A7
        [46, 53, 58],  # Bb
        [41, 53, 57],  # F
        [43, 55, 58],  # Gm
        [45, 55, 61],  # A7
        [50, 57, 62],  # Dm
        [41, 53, 57],  # F
        [46, 53, 58],  # Bb
        [43, 55, 58],  # Gm
        [50, 57, 62],  # Dm
        [45, 55, 61],  # A7
        [50, 57, 62],  # Dm
        [45, 55, 61],  # A7
    ]

    # Gentle music-box waltz melody: (bar_idx, beat_offset, midi_note, dur_beats)
    melody = [
        (0, 0.0, 69, 2.0), (0, 2.0, 74, 1.0),
        (1, 0.0, 77, 1.5), (1, 1.5, 76, 0.5), (1, 2.0, 74, 1.0),
        (2, 0.0, 70, 2.0), (2, 2.0, 74, 1.0),
        (3, 0.0, 73, 2.5),
        (4, 0.0, 74, 2.0), (4, 2.0, 70, 1.0),
        (5, 0.0, 69, 2.0), (5, 2.0, 72, 1.0),
        (6, 0.0, 70, 1.5), (6, 1.5, 69, 0.5), (6, 2.0, 67, 1.0),
        (7, 0.0, 69, 2.5),

        (8, 0.0, 74, 2.0), (8, 2.0, 77, 1.0),
        (9, 0.0, 81, 1.5), (9, 1.5, 79, 0.5), (9, 2.0, 77, 1.0),
        (10, 0.0, 74, 2.0), (10, 2.0, 77, 1.0),
        (11, 0.0, 79, 2.0), (11, 2.0, 74, 1.0),
        (12, 0.0, 77, 1.5), (12, 1.5, 76, 0.5), (12, 2.0, 74, 1.0),
        (13, 0.0, 73, 2.0), (13, 2.0, 76, 1.0),
        (14, 0.0, 74, 3.0),
        (15, 0.0, 69, 1.5), (15, 1.5, 73, 1.5),
    ]

    # Warm pad + soft oom-pah-pah waltz bass/chime
    for b_idx, ch in enumerate(chords):
        t0 = b_idx * bar
        add_pad_chord(buf, t0, bar * 1.05, [midi_to_hz(m) for m in ch], 0.11, wrap=True)
        # Beat 1: soft bass bell; Beat 2 & 3: delicate upper chord pluck
        add_bell_note(buf, t0, 1.1, midi_to_hz(ch[0]), 0.13, wrap=True)
        add_bell_note(buf, t0 + beat, 0.65, midi_to_hz(ch[1] + 12), 0.06, wrap=True)
        add_bell_note(buf, t0 + beat * 2.0, 0.65, midi_to_hz(ch[2] + 12), 0.055, wrap=True)

    for b_idx, boff, note, dbeats in melody:
        t0 = b_idx * bar + boff * beat
        add_bell_note(buf, t0, max(0.8, dbeats * beat * 1.15), midi_to_hz(note), 0.19, wrap=True)

    # Normalize gently to cozy background level (~0.48 peak)
    peak = max(0.001, max(abs(x) for x in buf))
    scale = 0.48 / peak
    buf = [x * scale for x in buf]
    write_wav(OUT_DIR / "bgm_twilight_waltz.wav", buf)


def gen_sfx_tap():
    n = int(0.065 * SR)
    buf = []
    for k in range(n):
        t = k / SR
        env = math.exp(-t * 62.0)
        s = (math.sin(2 * math.pi * (420 - 160 * t / 0.065) * t) * 0.7 +
             math.sin(2 * math.pi * 880 * t) * 0.25 * math.exp(-t * 95.0))
        buf.append(s * env * 0.42)
    write_wav(OUT_DIR / "sfx_tap.wav", buf)


def gen_sfx_step():
    rng = random.Random(42)
    n = int(0.08 * SR)
    buf = []
    lp = 0.0
    for k in range(n):
        t = k / SR
        env = math.exp(-t * 48.0) * min(1.0, t / 0.006)
        noise = rng.uniform(-1.0, 1.0)
        lp = lp * 0.86 + noise * 0.14
        thump = math.sin(2 * math.pi * (115 - 45 * t / 0.08) * t) * 0.55
        buf.append((thump + lp * 0.45) * env * 0.26)
    write_wav(OUT_DIR / "sfx_step.wav", buf)


def gen_sfx_lantern():
    n = int(0.38 * SR)
    buf = [0.0] * n
    # Soft brass click
    for k in range(int(0.03 * SR)):
        t = k / SR
        buf[k] += math.sin(2 * math.pi * 1200 * t) * math.exp(-t * 110.0) * 0.25
    # Warm golden two-note chime
    add_bell_note(buf, 0.025, 0.34, midi_to_hz(74), 0.26)
    add_bell_note(buf, 0.095, 0.28, midi_to_hz(81), 0.22)
    write_wav(OUT_DIR / "sfx_lantern.wav", buf)


def gen_sfx_token():
    n = int(0.34 * SR)
    buf = [0.0] * n
    add_bell_note(buf, 0.0, 0.26, midi_to_hz(86), 0.28)
    add_bell_note(buf, 0.065, 0.27, midi_to_hz(93), 0.26)
    write_wav(OUT_DIR / "sfx_token.wav", buf)


def gen_sfx_cloth():
    rng = random.Random(77)
    n = int(0.18 * SR)
    buf = []
    lp1, lp2 = 0.0, 0.0
    for k in range(n):
        t = k / SR
        env = math.sin(math.pi * (t / 0.18)) ** 1.2
        w = rng.uniform(-1.0, 1.0)
        lp1 = lp1 * 0.72 + w * 0.28
        lp2 = lp2 * 0.90 + lp1 * 0.10
        bp = lp1 - lp2
        buf.append(bp * env * 0.55)
    write_wav(OUT_DIR / "sfx_cloth.wav", buf)


def gen_sfx_door():
    n = int(0.55 * SR)
    buf = [0.0] * n
    # Creaky wooden latch groan
    for k in range(int(0.24 * SR)):
        t = k / SR
        f = 155.0 + 45.0 * math.sin(2 * math.pi * 11.0 * t) - 30.0 * t
        env = math.sin(math.pi * t / 0.24) * 0.24
        buf[k] += (math.sin(2 * math.pi * f * t) * 0.7 + math.sin(2 * math.pi * f * 2.0 * t) * 0.3) * env
    # Warm unlock chord
    add_bell_note(buf, 0.18, 0.35, midi_to_hz(69), 0.22)
    add_bell_note(buf, 0.25, 0.30, midi_to_hz(74), 0.24)
    add_bell_note(buf, 0.32, 0.23, midi_to_hz(77), 0.22)
    write_wav(OUT_DIR / "sfx_door.wav", buf)


def gen_sfx_choice():
    n = int(0.22 * SR)
    buf = [0.0] * n
    add_bell_note(buf, 0.0, 0.20, midi_to_hz(76), 0.22)
    add_bell_note(buf, 0.04, 0.18, midi_to_hz(81), 0.18)
    write_wav(OUT_DIR / "sfx_choice.wav", buf)


if __name__ == "__main__":
    gen_bgm_twilight_waltz()
    gen_sfx_tap()
    gen_sfx_step()
    gen_sfx_lantern()
    gen_sfx_token()
    gen_sfx_cloth()
    gen_sfx_door()
    gen_sfx_choice()
    print("Generated all 8 warm twilight audio files in", OUT_DIR)
