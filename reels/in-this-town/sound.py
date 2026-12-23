"""Builds the soundtrack from the film's own footfall and jump times (sound.json).

python sound.py <music.mp3> <impact.wav> <out.wav>     needs numpy, scipy and ffmpeg
Footsteps, wind, jets, flaps and cloth are synthesised here; the landing thud and the music are licensed recordings.
"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt

SR, LEN = 48000, 17.5
rng = np.random.default_rng(4)
T = json.loads((Path(__file__).parent / "sound.json").read_text())
out = np.zeros((int(SR * LEN), 2))
fx = np.zeros_like(out)


def load(path, start=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), *(["-t", str(dur)] if dur else []), "-i", path, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"]
    return np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).astype(float)


def band(x, lo, hi):
    return sosfilt(butter(2, [lo, hi], "band", fs=SR, output="sos"), x, axis=0)


def put(x, t, gain=1.0, pan=0.0):
    i = int(t * SR)
    if x.ndim == 1:
        x = np.stack([x * np.sqrt((1 - pan) / 2), x * np.sqrt((1 + pan) / 2)], 1) * 1.414
    if i < 0:
        x, i = x[-i:], 0
    n = min(len(x), len(fx) - i)
    if n > 0:
        fx[i:i + n] += x[:n] * gain


def env(n, attack, decay):
    t = np.arange(n) / SR
    return np.minimum(1, t / attack) * np.exp(-t / decay)


def step(on, v):
    n = int(0.22 * SR)
    f = rng.uniform(0.9, 1.12)
    t = np.arange(n) / SR
    thud = np.sin(2 * np.pi * (78 * f * t + 26 * (1 - np.exp(-t * 60)) / 60)) * env(n, 0.002, 0.035)
    if on == "stone":  # a rubber sole: heel, then the ball a moment later
        tap = band(rng.normal(size=n), 700 * f, 3200) * env(n, 0.001, 0.014)
        ball = np.roll(band(rng.normal(size=n), 500, 2200) * env(n, 0.003, 0.02), int(0.075 * SR))
        ball[: int(0.075 * SR)] = 0
        return (0.8 * thud + 0.9 * tap + 0.35 * ball) * v
    swish = band(rng.normal(size=n), 1500 * f, 6500) * env(n, 0.012, 0.045)
    return (1.1 * thud + 0.4 * swish) * v


def whoosh(dur, lo, hi, peak=0.5):
    n = int(dur * SR)
    u = np.linspace(0, 1, n)
    e = np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.6)
    x = rng.normal(size=n)
    a, b = band(x, lo, lo * 2.5), band(x, hi * 0.5, hi)
    return (a * (1 - e * 0.5) + b * e) * e


def jet(dur, shape):
    n = int(dur * SR)
    x = rng.normal(size=n)
    flutter = 1 + 0.25 * np.sin(2 * np.pi * 31 * np.arange(n) / SR)
    return (band(x, 90, 420) * 1.3 + band(x, 900, 3200) * 0.22) * flutter * np.interp(np.linspace(0, 1, n), *zip(*shape))


c = T["cuts"]
put(jet(c[1] + 0.25, [(0, 0.5), (0.3, 0.9), (0.55, 0.65), (0.9, 0.6), (1, 0)]), 0, 0.3)
put(whoosh(1.1, 220, 2600, 0.62), 0.75, 0.75, -0.5)  # Kevin past the lens
put(jet(2.3, [(0, 0), (0.42, 1), (0.6, 0.7), (1, 0)]), c[1] + 0.85, 0.3, 0.1)  # and over his head
put(whoosh(0.9, 180, 1800, 0.5), c[1] + 1.35, 0.4, 0.1)
for k, s in enumerate(T["steps"]):
    put(step(s["on"], s["v"]), s["t"], 0.62 * rng.uniform(0.85, 1.1), 0.12 * (-1) ** k)
for t in (c[2] + 0.02, c[2] + 0.22, c[2] + 1.02):  # sleeves
    put(whoosh(0.26, 700, 3500, 0.4), t, 0.1)
for k in range(3):  # training flaps
    put(whoosh(0.3, 260, 1700, 0.55), c[3] + 0.93 + k * T["flap"], 0.36)
put(whoosh(0.4, 900, 4200, 0.3), c[4] + 0.12, 0.2)  # skid on grass
for t in T["jumps"]:
    put(whoosh(0.34, 260, 2000, 0.4), t - 0.06, 0.5)
for k in range(2):  # panic
    put(whoosh(0.24, 300, 1800, 0.5), T["jumps"][0] + 0.08 + k * T["panic"], 0.34)
land = load(sys.argv[2])
put(land, T["land"], 0.75)
n = int(0.4 * SR)
t = np.arange(n) / SR
put(np.sin(2 * np.pi * (52 * t + 45 * (1 - np.exp(-t * 30)) / 30)) * env(n, 0.002, 0.09), T["land"], 0.55)
put(whoosh(0.5, 900, 4000, 0.12), T["land"] + 0.02, 0.2)
t0 = T["jumps"][1]
while t0 < LEN - 0.2:
    late = np.clip((t0 - c[5] - 1.4) / 0.6, 0, 1)
    put(whoosh(0.34, 220, 1500, 0.55), t0, 0.42 - 0.24 * late)
    t0 += T["flap"]
put(jet(LEN - c[5], [(0, 0.35), (0.3, 0.5), (0.95, 0.4), (1, 0)]), c[5], 0.16)
air = band(rng.normal(size=(int(LEN * SR), 2)), 250, 1400)
fx += air * 0.012

music = load(sys.argv[1], 6.66, LEN)[: len(out)]
# the band stops for the flop, comes back when he leaves the ground
tt = np.arange(len(music)) / SR
key = [(0, 0.34), (c[1] + 2.4, 0.34), (c[1] + 2.9, 0.16), (c[3] - 0.1, 0.2), (c[3], 0.36), (T["land"] - 0.02, 0.36), (T["land"] + 0.04, 0.02), (T["jumps"][1] - 0.05, 0.02), (T["jumps"][1], 0.42), (LEN - 0.5, 0.42), (LEN, 0)]
out[: len(music)] += music * np.interp(tt, *zip(*key))[:, None]
out += fx
out = np.tanh(out * 1.1)
out *= 10 ** (-1.5 / 20) / np.abs(out).max()
import wave
with wave.open(sys.argv[3], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((out * 32767).astype("<i2").tobytes())
