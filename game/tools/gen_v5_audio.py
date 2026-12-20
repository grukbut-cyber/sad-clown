import math
import random
import struct
import wave
from pathlib import Path

OUT_DIR = Path("/workspace/projects/sad-clown/game/assets/audio")
OUT_DIR.mkdir(parents=True, exist_ok=True)
SR = 22050


def save_wav(path: Path, samples: list[float]) -> None:
    with wave.open(str(path), "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        buf = bytearray()
        for s in samples:
            v = max(-1.0, min(1.0, s))
            buf.extend(struct.pack("<h", int(v * 32767)))
        wf.writeframes(bytes(buf))


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def musicbox_tone(t: float, hz: float, dur: float, amp: float = 0.22) -> float:
    if t < 0 or t > dur:
        return 0.0
    env = math.exp(-t * 2.9) * (1.0 - math.exp(-t * 140.0))
    s = (
        math.sin(2.0 * math.pi * hz * t)
        + 0.24 * math.sin(2.0 * math.pi * hz * 2.0 * t) * math.exp(-t * 2.4)
        + 0.10 * math.sin(2.0 * math.pi * hz * 3.0 * t) * math.exp(-t * 4.5)
        + 0.06 * math.sin(2.0 * math.pi * hz * 4.0 * t) * math.exp(-t * 6.0)
    )
    return amp * env * s


def warm_harp(t: float, hz: float, dur: float, amp: float = 0.16) -> float:
    if t < 0 or t > dur:
        return 0.0
    env = math.exp(-t * 2.2) * (1.0 - math.exp(-t * 110.0))
    s = (
        math.sin(2.0 * math.pi * hz * t)
        + 0.30 * math.sin(2.0 * math.pi * hz * 2.0 * t) * math.exp(-t * 3.0)
    )
    return amp * env * s


def gen_bgm_starlight_nocturne() -> None:
    """8-bar dreamy 4/4 twilight nocturne in G minor / Eb major (16.0s seamless loop)."""
    total_dur = 16.0
    n = int(SR * total_dur)
    buf = [0.0] * n

    # 8 bars x 2.0s per bar = 16.0s
    bars = [
        (43, 50, 55, 58),  # Gm
        (51, 55, 58, 62),  # Ebmaj7
        (48, 55, 60, 63),  # Cm7
        (50, 54, 57, 62),  # D7
        (43, 50, 55, 58),  # Gm
        (46, 53, 58, 62),  # Bbmaj7
        (48, 55, 60, 63),  # Cm7
        (50, 57, 60, 66),  # D7 -> Gm
    ]

    melody = [
        (0, 0.0, 74, 1.5), (0, 1.5, 79, 1.0), (0, 2.5, 77, 1.5),
        (1, 0.0, 75, 2.0), (1, 2.0, 74, 1.0), (1, 3.0, 70, 1.0),
        (2, 0.0, 72, 2.0), (2, 2.0, 75, 1.0), (2, 3.0, 74, 1.0),
        (3, 0.0, 74, 3.0), (3, 3.0, 70, 1.0),
        (4, 0.0, 79, 1.5), (4, 1.5, 81, 1.0), (4, 2.5, 82, 1.5),
        (5, 0.0, 77, 2.0), (5, 2.0, 74, 1.0), (5, 3.0, 75, 1.0),
        (6, 0.0, 72, 1.5), (6, 1.5, 74, 1.0), (6, 2.5, 75, 1.5),
        (7, 0.0, 74, 2.0), (7, 2.0, 78, 2.0),
    ]

    def add_note(start_s: float, dur_s: float, fn) -> None:
        i0 = int(start_s * SR)
        count = int(dur_s * SR)
        for k in range(count):
            idx = (i0 + k) % n
            buf[idx] += fn(k / SR)

    # Flowing 8th-note music-box harp arpeggios
    for b_idx, chord in enumerate(bars):
        t0 = b_idx * 2.0
        pattern = [chord[0], chord[1], chord[2], chord[3], chord[2], chord[1], chord[2], chord[3]]
        for step, midi in enumerate(pattern):
            add_note(t0 + step * 0.25, 1.1, lambda t, hz=midi_to_hz(midi): warm_harp(t, hz, 1.1, 0.11))

    # Dreamy celesta/music-box bell melody
    for b_idx, beat_off, midi, d_beats in melody:
        t0 = b_idx * 2.0 + beat_off * 0.5
        dur_s = max(0.7, d_beats * 0.5 * 1.25)
        add_note(t0, dur_s, lambda t, hz=midi_to_hz(midi), ds=dur_s: musicbox_tone(t, hz, ds, 0.20))

    # Warm lush bass pad underneath
    for i in range(n):
        t = i / SR
        bi = int(t / 2.0) % len(bars)
        root_hz = midi_to_hz(bars[bi][0] - 12)
        fifth_hz = midi_to_hz(bars[bi][0] - 5)
        swell = 0.72 + 0.28 * math.sin(2.0 * math.pi * t / 4.0)
        buf[i] += (0.048 * math.sin(2.0 * math.pi * root_hz * t) + 0.022 * math.sin(2.0 * math.pi * fifth_hz * t)) * swell

    mx = max(abs(x) for x in buf) or 1.0
    scale = 0.68 / mx
    buf = [x * scale for x in buf]
    save_wav(OUT_DIR / "bgm_starlight_nocturne.wav", buf)
    print("Saved bgm_starlight_nocturne.wav")


def gen_sfx_pet() -> None:
    # Cute warm companion chirp/purr chime
    dur = 0.42
    n = int(SR * dur)
    buf = [0.0] * n
    for i in range(n):
        t = i / SR
        # Gentle rising chirp
        f = 520.0 + 360.0 * min(1.0, t / 0.14)
        env = math.exp(-t * 11.0) * (1.0 - math.exp(-t * 160.0))
        chirp = 0.35 * env * math.sin(2.0 * math.pi * f * t)
        # Sparkle bell twin notes
        b1 = musicbox_tone(max(0.0, t - 0.06), midi_to_hz(81), 0.34, 0.24) if t >= 0.06 else 0.0
        b2 = musicbox_tone(max(0.0, t - 0.13), midi_to_hz(86), 0.28, 0.22) if t >= 0.13 else 0.0
        buf[i] = chirp + b1 + b2
    mx = max(abs(x) for x in buf) or 1.0
    buf = [x * (0.76 / mx) for x in buf]
    save_wav(OUT_DIR / "sfx_pet.wav", buf)
    print("Saved sfx_pet.wav")


def gen_sfx_tea() -> None:
    # Warm kettle pour shimmer + cozy ceramic cup bell chime
    dur = 0.68
    n = int(SR * dur)
    rng = random.Random(505)
    buf = [0.0] * n
    prev = 0.0
    for i in range(n):
        t = i / SR
        # Soft filtered steam/pour hiss
        env = math.sin(min(1.0, t / 0.35) * math.pi) * math.exp(-t * 3.5)
        raw = rng.uniform(-1.0, 1.0)
        filt = 0.84 * prev + 0.16 * raw
        prev = filt
        pour = 0.26 * env * filt
        # Cozy warm ceramic chime
        c1 = musicbox_tone(max(0.0, t - 0.10), midi_to_hz(74), 0.50, 0.20) if t >= 0.10 else 0.0
        c2 = musicbox_tone(max(0.0, t - 0.20), midi_to_hz(79), 0.45, 0.22) if t >= 0.20 else 0.0
        buf[i] = pour + c1 + c2
    mx = max(abs(x) for x in buf) or 1.0
    buf = [x * (0.75 / mx) for x in buf]
    save_wav(OUT_DIR / "sfx_tea.wav", buf)
    print("Saved sfx_tea.wav")


if __name__ == "__main__":
    gen_bgm_starlight_nocturne()
    gen_sfx_pet()
    gen_sfx_tea()
    print("ALL v0.5 AUDIO GENERATED!")
