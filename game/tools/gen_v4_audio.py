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


def celesta_tone(t: float, hz: float, dur: float, amp: float = 0.25) -> float:
    if t < 0 or t > dur:
        return 0.0
    env = math.exp(-t * 3.4) * (1.0 - math.exp(-t * 95.0))
    # Bell-like celesta harmonics (fundamental + gentle 2nd + glassy 4th)
    s = (
        math.sin(2.0 * math.pi * hz * t)
        + 0.28 * math.sin(2.0 * math.pi * hz * 2.0 * t) * math.exp(-t * 2.0)
        + 0.12 * math.sin(2.0 * math.pi * hz * 4.0 * t) * math.exp(-t * 5.0)
    )
    return amp * env * s


def harp_tone(t: float, hz: float, dur: float, amp: float = 0.20) -> float:
    if t < 0 or t > dur:
        return 0.0
    env = math.exp(-t * 2.6) * (1.0 - math.exp(-t * 120.0))
    s = (
        math.sin(2.0 * math.pi * hz * t)
        + 0.35 * math.sin(2.0 * math.pi * hz * 2.0 * t) * math.exp(-t * 3.2)
        + 0.14 * math.sin(2.0 * math.pi * hz * 3.0 * t) * math.exp(-t * 5.5)
    )
    return amp * env * s


def gen_bgm_velvet_tent() -> None:
    # 8-bar cozy 3/4 waltz in D minor / F major (complementary to twilight waltz)
    # Tempo: 90 BPM -> 1 beat = 0.6667s, 1 bar (3 beats) = 2.0s, 8 bars = 16.0s exact loop
    beat = 2.0 / 3.0
    total_dur = 16.0
    n = int(SR * total_dur)
    buf = [0.0] * n

    # Chords per bar (root, third, fifth in bass/mid register)
    bars = [
        (50, 57, 62),  # Dm
        (53, 60, 65),  # F
        (46, 53, 58),  # Bb
        (45, 52, 57),  # A (open 5th)
        (50, 57, 62),  # Dm
        (48, 55, 60),  # C
        (46, 53, 62),  # Bbmaj7 feel
        (45, 52, 61),  # A7 -> resolves to Dm
    ]

    # Gentle celesta melody (bar_idx, beat_offset, midi, dur_beats)
    melody = [
        (0, 0.0, 74, 1.5), (0, 1.5, 77, 1.0), (0, 2.5, 76, 0.8),
        (1, 0.0, 72, 2.0), (1, 2.0, 77, 1.2),
        (2, 0.0, 74, 1.5), (2, 1.5, 70, 1.5),
        (3, 0.0, 69, 2.5),
        (4, 0.0, 74, 1.0), (4, 1.0, 76, 1.0), (4, 2.0, 77, 1.2),
        (5, 0.0, 79, 1.5), (5, 1.5, 76, 1.5),
        (6, 0.0, 74, 1.5), (6, 1.5, 72, 1.0), (6, 2.5, 70, 0.8),
        (7, 0.0, 69, 1.5), (7, 1.5, 73, 1.5),
    ]

    def add_note(start_s: float, dur_s: float, fn) -> None:
        i0 = int(start_s * SR)
        count = int(dur_s * SR)
        for k in range(count):
            idx = (i0 + k) % n  # wrap tail cleanly for seamless loop
            buf[idx] += fn(k / SR)

    # Plucked harp waltz accompaniment: Oom-pah-pah
    for b_idx, (r, m3, m5) in enumerate(bars):
        t0 = b_idx * 2.0
        add_note(t0, 1.4, lambda t, hz=midi_to_hz(r): harp_tone(t, hz, 1.4, 0.16))
        add_note(t0 + beat, 0.9, lambda t, hz=midi_to_hz(m3): harp_tone(t, hz, 0.9, 0.10))
        add_note(t0 + beat, 0.9, lambda t, hz=midi_to_hz(m5): harp_tone(t, hz, 0.9, 0.09))
        add_note(t0 + 2 * beat, 0.85, lambda t, hz=midi_to_hz(m3): harp_tone(t, hz, 0.85, 0.08))
        add_note(t0 + 2 * beat, 0.85, lambda t, hz=midi_to_hz(m5): harp_tone(t, hz, 0.85, 0.08))

    # Celesta music-box melody
    for b_idx, b_off, midi, d_beats in melody:
        t0 = b_idx * 2.0 + b_off * beat
        dur_s = max(0.6, d_beats * beat * 1.15)
        add_note(t0, dur_s, lambda t, hz=midi_to_hz(midi), ds=dur_s: celesta_tone(t, hz, ds, 0.18))

    # Soft warm pad shimmer underneath
    for i in range(n):
        t = i / SR
        bar_i = int(t / 2.0) % len(bars)
        root_hz = midi_to_hz(bars[bar_i][0] - 12)
        pad = 0.04 * math.sin(2.0 * math.pi * root_hz * t) * (0.7 + 0.3 * math.sin(2.0 * math.pi * t / 4.0))
        buf[i] += pad

    # Normalize gently to -3 dB peak
    mx = max(abs(x) for x in buf) or 1.0
    scale = 0.68 / mx
    buf = [x * scale for x in buf]
    save_wav(OUT_DIR / "bgm_velvet_tent.wav", buf)
    print("Saved bgm_velvet_tent.wav")


def gen_sfx_applause() -> None:
    # Warm soft Big Top applause + triumphant gilded chord chime
    dur = 1.35
    n = int(SR * dur)
    rng = random.Random(404)
    buf = [0.0] * n
    # Soft filtered claps (multiple staggered short noise envelopes)
    for _ in range(42):
        t0 = rng.uniform(0.02, 0.85)
        i0 = int(t0 * SR)
        cdur = int(rng.uniform(0.035, 0.075) * SR)
        amp = rng.uniform(0.035, 0.075)
        prev = 0.0
        for k in range(cdur):
            if i0 + k >= n:
                break
            t = k / SR
            env = math.exp(-t * 48.0) * (1.0 - math.exp(-t * 400.0))
            raw = rng.uniform(-1.0, 1.0)
            # Gentle low-pass so applause sounds cozy/warm, not harsh static
            filt = 0.65 * prev + 0.35 * raw
            prev = filt
            buf[i0 + k] += amp * env * filt
    # Warm major chord bell chime over the applause
    for idx, midi in enumerate([69, 73, 76, 81]):
        t0 = 0.05 + idx * 0.07
        i0 = int(t0 * SR)
        hz = midi_to_hz(midi)
        for k in range(int(0.95 * SR)):
            if i0 + k >= n:
                break
            buf[i0 + k] += celesta_tone(k / SR, hz, 0.95, 0.17)
    mx = max(abs(x) for x in buf) or 1.0
    buf = [x * (0.78 / mx) for x in buf]
    save_wav(OUT_DIR / "sfx_applause.wav", buf)
    print("Saved sfx_applause.wav")


def gen_sfx_gift() -> None:
    # Delicate ascending music-box sparkle
    dur = 0.75
    n = int(SR * dur)
    buf = [0.0] * n
    notes = [74, 78, 81, 86]
    for idx, midi in enumerate(notes):
        i0 = int(idx * 0.075 * SR)
        hz = midi_to_hz(midi)
        for k in range(int(0.50 * SR)):
            if i0 + k >= n:
                break
            buf[i0 + k] += celesta_tone(k / SR, hz, 0.50, 0.24)
    mx = max(abs(x) for x in buf) or 1.0
    buf = [x * (0.75 / mx) for x in buf]
    save_wav(OUT_DIR / "sfx_gift.wav", buf)
    print("Saved sfx_gift.wav")


def gen_sfx_tarot() -> None:
    # Soft velvet card flip swish + subtle mystic harmonic
    dur = 0.38
    n = int(SR * dur)
    rng = random.Random(77)
    buf = [0.0] * n
    prev = 0.0
    for i in range(n):
        t = i / SR
        # Velvet whoosh
        env = math.sin(min(1.0, t / 0.18) * math.pi) * math.exp(-t * 8.0)
        raw = rng.uniform(-1.0, 1.0)
        filt = 0.78 * prev + 0.22 * raw
        prev = filt
        swish = 0.35 * env * filt
        # Delicate mystic shimmer note
        shimmer = celesta_tone(max(0.0, t - 0.06), midi_to_hz(79), 0.32, 0.18) if t >= 0.06 else 0.0
        buf[i] = swish + shimmer
    mx = max(abs(x) for x in buf) or 1.0
    buf = [x * (0.72 / mx) for x in buf]
    save_wav(OUT_DIR / "sfx_tarot.wav", buf)
    print("Saved sfx_tarot.wav")


def gen_sfx_lullaby() -> None:
    # Gentle bedtime music-box cadence (descending cozy resolution)
    dur = 1.45
    n = int(SR * dur)
    buf = [0.0] * n
    notes = [(0.0, 76), (0.24, 74), (0.48, 72), (0.76, 69)]
    for t0, midi in notes:
        i0 = int(t0 * SR)
        hz = midi_to_hz(midi)
        for k in range(int(0.75 * SR)):
            if i0 + k >= n:
                break
            buf[i0 + k] += celesta_tone(k / SR, hz, 0.75, 0.22)
    mx = max(abs(x) for x in buf) or 1.0
    buf = [x * (0.72 / mx) for x in buf]
    save_wav(OUT_DIR / "sfx_lullaby.wav", buf)
    print("Saved sfx_lullaby.wav")


if __name__ == "__main__":
    gen_bgm_velvet_tent()
    gen_sfx_applause()
    gen_sfx_gift()
    gen_sfx_tarot()
    gen_sfx_lullaby()
