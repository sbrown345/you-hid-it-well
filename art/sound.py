# /// script
# dependencies = ["numpy", "scipy"]
# ///
"""Synthesises every sound as a 16 kHz WAV, and the lullaby as Ogg Opus with ffmpeg.

uv run art/sound.py
"""
import subprocess
import zlib
from pathlib import Path

import numpy as np
from scipy import signal
from scipy.io import wavfile

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "resources" / "audio"
RATE = 16000
TAU = 2 * np.pi
# The song's three notes: a chord, so that no order of them sounds wrong.
LOW, MIDDLE, HIGH = 392.0, 523.25, 659.26
SONG = [[1, 2, 1, 0], [0, 1, 1, 2, 1], [2, 2, 1, 0, 1]]


def clock(seconds, rate=RATE):
    return np.arange(int(seconds * rate)) / rate


def noise(name, n):
    return np.random.default_rng(zlib.crc32(name.encode())).standard_normal(n)


def band(x, low, high, rate=RATE):
    return signal.sosfiltfilt(signal.butter(2, [low, high], "band", fs=rate, output="sos"), x)


def fade(x, release=0.03, rate=RATE):
    n = min(int(release * rate), len(x))
    x = x.copy()
    x[-n:] *= np.linspace(1, 0, n)
    return x


def bell(hz, seconds, rate=RATE, soft=1.0):
    """A small bell: partials that aren't quite in tune with each other, the high ones gone first."""
    t = clock(seconds, rate)
    parts = ((0.5, 0.35, 1.6), (1, 1.0, 1.0), (2.0, 0.55, 0.7), (2.76, 0.28 * soft, 0.4), (4.07, 0.16 * soft, 0.24), (5.4, 0.1 * soft, 0.14))
    out = sum(g * np.sin(TAU * hz * m * t) * np.exp(-t / (0.62 * life)) for m, g, life in parts if hz * m < rate / 2.2)
    return out * np.minimum(1, t / 0.002)


def box(hz, seconds, rate):
    """A music box's tine."""
    t = clock(seconds, rate)
    out = np.sin(TAU * hz * 2 * t) * np.exp(-t / 0.9) + 0.4 * np.sin(TAU * hz * 4.02 * t) * np.exp(-t / 0.28) + 0.18 * np.sin(TAU * hz * 11.2 * t) * np.exp(-t / 0.05)
    return out * np.minimum(1, t / 0.001)


def voice(t, hz, formants):
    phase = TAU * np.cumsum(hz) / RATE
    out = np.zeros(len(t))
    for k in range(1, int(7000 / hz.min())):
        f = k * hz
        level = sum(g * np.exp(-((f - np.interp(t, *centre)) / width) ** 2) for centre, width, g in formants)
        out += (level + 0.02 / k) * np.sin(k * phase) * (f < 7400)
    return out


def cat():
    t = clock(0.62)
    hz = np.interp(t, (0, 0.12, 0.3, 0.62), (480, 720, 690, 410))
    x = voice(t, hz, [(((0, 0.2, 0.62), (700, 1500, 800)), 380, 1.0), (((0, 0.2, 0.62), (2300, 2700, 1700)), 420, 0.5)])
    return x * np.interp(t, (0, 0.05, 0.35, 0.62), (0, 1, 0.8, 0))


def sheep():
    t = clock(0.7)
    hz = 210 + 14 * np.sign(np.sin(TAU * 9 * t))
    x = voice(t, hz, [(((0, 0.7), (650, 700)), 260, 1.0), (((0, 0.7), (1750, 1500)), 330, 0.6)])
    return x * (0.7 + 0.3 * np.sin(TAU * 9 * t)) * np.interp(t, (0, 0.04, 0.5, 0.7), (0, 1, 0.8, 0))


def goose():
    t = clock(0.42)
    hz = np.where(t < 0.2, 390, 520) * (1 + 0.02 * np.sin(TAU * 40 * t))
    x = voice(t, hz, [(((0, 0.42), (1150, 1300)), 420, 1.0), (((0, 0.42), (2600, 2600)), 500, 0.6)]) + 0.15 * band(noise("goose", len(t)), 900, 3000)
    return np.tanh(1.6 * x) * np.where(t < 0.2, np.interp(t, (0, 0.02, 0.15, 0.2), (0, 1, 0.8, 0)), np.interp(t, (0.2, 0.22, 0.34, 0.42), (0, 1, 0.8, 0)))


def fire():
    t = clock(0.85)
    roar = band(noise("roar", len(t)), 90, 900) * np.interp(t, (0, 0.12, 0.85), (0, 1, 0)) * 3
    spits = np.zeros(len(t))
    rng = np.random.default_rng(5)
    for at in rng.uniform(0.02, 0.7, 16):
        i = int(at * RATE)
        n = min(260, len(t) - i)
        spits[i:i + n] += rng.uniform(0.3, 1) * noise(f"spit{i}", n) * np.exp(-np.arange(n) / 40)
    return roar + 0.7 * band(spits, 1200, 6500)


def hour():
    """A breath, and the world turning over."""
    t = clock(1.0)
    n = noise("hour", len(t))
    out = np.zeros(len(t))
    for centre in np.geomspace(200, 3000, 9):
        way = np.interp(t, (0, 0.5, 1), (250, 1900, 260))
        out += band(n, centre / 1.2, centre * 1.2) * np.exp(-(np.log2(way / centre) / 0.6) ** 2)
    chord = sum(np.sin(TAU * f * t) for f in (LOW / 2, MIDDLE / 2, HIGH / 2)) * 0.16
    return (out * 1.8 + chord) * np.sin(np.pi * t) ** 1.2


def together(parts, seconds, rate=RATE):
    out = np.zeros(int(seconds * rate))
    for at, x in parts:
        i = int(at * rate)
        n = min(len(x), len(out) - i)
        out[i:i + n] += x[:n]
    return out


def lullaby():
    """The whole song on a music box, twice, over a slow bass. The second time an answer plays under it."""
    rate, beat = 48000, 0.62
    notes, bass = (LOW, MIDDLE, HIGH), (130.81, 98.0, 110.0, 87.31)
    parts, at = [], 0.4
    for turn in range(2):
        for k, line in enumerate(SONG):
            for i, n in enumerate(line):
                last = i == len(line) - 1
                parts.append((at, 0.5 * box(notes[n], 2.4, rate)))
                if turn:
                    parts.append((at + beat / 2, 0.13 * box(notes[(n + 1) % 3] / 2, 1.6, rate)))
                at += beat * (2 if last else 1)
            at += beat * 0.5
        at += beat * 1.5
    long = at + 1.4
    t = 0.4
    k = 0
    while t < long - 2:
        parts.append((t, 0.24 * box(bass[k % 4] / 2, 3.0, rate) + 0.07 * box(bass[k % 4] * 1.5 / 2, 3.0, rate)))
        t += beat * 3
        k += 1
    dry = together(parts, long, rate)
    wet = signal.fftconvolve(dry, noise("room", int(1.3 * rate)) * np.exp(-clock(1.3, rate) / 0.32) * 0.012)[: len(dry)]
    return fade(dry + wet, 1.2, rate), rate


def save(name, x, level=0.72, rate=RATE, folder=OUT):
    folder.mkdir(parents=True, exist_ok=True)
    x = np.clip(x / max(np.abs(x).max(), 1e-6) * level, -1, 1)
    wavfile.write(folder / f"{name}.wav", rate, (x * 32767).astype(np.int16))
    return folder / f"{name}.wav"


def main():
    for name, hz in (("low", LOW), ("middle", MIDDLE), ("high", HIGH)):
        x = fade(bell(hz, 1.1), 0.3)
        save(name, x)
        save(f"{name}-b", x)
    save("tick", fade(bell(196, 0.4, soft=2) + 0.5 * band(noise("tick", int(0.4 * RATE)), 1500, 5000) * np.exp(-clock(0.4) / 0.008)), 0.6)
    save("hour", hour(), 0.55)
    save("learn", fade(together([(0, bell(MIDDLE, 0.9)), (0.09, bell(HIGH, 0.9)), (0.18, bell(HIGH * 1.5, 0.8))], 1.0), 0.3), 0.55)
    save("echo", fade(together([(0.07 * k, 0.7 ** k * bell(HIGH * m, 0.9)) for k, m in enumerate((1, 1.189, 1.498, 2, 2.378))], 1.2), 0.4), 0.5)
    save("cat", cat(), 0.6)
    save("sheep", sheep(), 0.6)
    save("goose", goose(), 0.6)
    save("fire", fade(fire(), 0.1), 0.6)
    save("silence", np.zeros(RATE // 5))
    tune, rate = lullaby()
    wav = save("lullaby", tune, 0.7, rate, ROOT / "out")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, "-map_metadata", "-1", "-fflags", "+bitexact", "-flags:a", "+bitexact", "-ac", "1", "-c:a", "libopus", "-b:a", "32k", OUT / "lullaby.ogg"], check=True)
    ids = [(p.stem.replace("-b", "B"), p.name) for p in sorted(OUT.glob("*.wav")) + [OUT / "lullaby.ogg"]]
    (OUT / "audio.xml").write_text("<resources>\n    <audios>\n" + "\n".join(f'        <audio id="{i[0].upper() + i[1:]}" filename="{f}"/>' for i, f in ids) + "\n    </audios>\n</resources>\n")
    print(", ".join(i for i, _ in ids), round(len(tune) / rate, 1), "s of lullaby")


main()
