import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io.wavfile import write

rng = np.random.default_rng(85)
sr = 44100
N = 52 * sr
s = np.zeros((N, 2))


def add(t, w, p=0.5):
    i = int(t * sr)
    w = w[: N - i]
    s[i : i + len(w)] += w[:, None] * np.sqrt([1 - p, p])


def clock(d):
    return np.arange(int(sr * d)) / sr


def band(t, l, h):
    return sosfilt(
        butter(3, [l, h], fs=sr, btype="bandpass", output="sos"),
        rng.normal(size=len(t)),
    )


tau = np.pi * 2


def key(t, m, v):
    x = clock(6)
    f = 440 * 2 ** ((m - 69) / 12)
    y = 0
    for k, a in enumerate([1, 0.37, 0.18, 0.073, 0.035, 0.018], 1):
        ph = tau * k * f * (1 + 0.00009 * k * k) * x
        y += (
            a
            * (np.sin(ph) + 0.52 * np.sin(ph * 1.0013))
            * np.exp(-x * (0.54 + 0.18 * k + 0.004 * (m - 55)))
        )
    add(t, y * v * (1 - np.exp(-x * 95)), 0.29 + (m - 36) * 0.011)


seq = [
    [38, 45, 54, 62, 69],
    [33, 45, 52, 59, 64],
    [35, 42, 50, 57, 62],
    [31, 43, 50, 57, 59],
    [38, 45, 54, 64, 69],
    [33, 40, 52, 57, 62],
    [35, 47, 54, 62, 66],
    [31, 43, 50, 59, 64],
    [40, 47, 55, 62, 66],
    [33, 45, 52, 59, 64],
    [31, 43, 50, 57, 62],
    [38, 45, 54, 62, 64],
]
mel = [
    [74, 76, 78],
    [76, 73],
    [71, 69, 66],
    [69, 71],
    [74, 78, 81],
    [76, 74],
    [71, 74, 78],
    [76, 71],
    [67, 69, 74],
    [73, 71, 69],
    [66, 69, 71],
    [74],
]
for j, ch in enumerate(seq):
    t = 1 + j * 4
    for m, dt, v in zip(
        ch, [0, 0.38, 0.81, 1.94, 2.51], [0.053, 0.03, 0.04, 0.029, 0.023]
    ):
        key(t + dt, m, v)
    for m, dt in zip(mel[j], [0.1, 1.55, 2.96]):
        key(t + dt, m, 0.056 * rng.uniform(0.8, 1.1))
for c in range(2):
    x = clock(2.4)
    ir = band(x, 200, 5100) * np.exp(-3 * x)
    ir /= np.linalg.norm(ir)
    s[:, c] += 0.17 * fftconvolve(s[:, c], ir)[:N]
x = clock(52)
for p in [0.13, 0.87]:
    add(0, band(x, 120, 1500) * 0.019, p)
    for a in np.arange(0, 50, 5):
        z = clock(5)
        add(
            a,
            band(z, 4100, 5600)
            * 0.011
            * np.sin(z * np.pi / 5) ** 2
            * (1 + 0.25 * np.sin(150 * z)),
            p,
        )
for t in [2.1, 2.39, 11, 11.31, 11.63, 35, 35.34, 44, 44.28]:
    z = clock(0.21)
    add(
        t,
        0.023
        * np.sin(tau * (2450 * z + 700 * z * z + 25 * np.sin(z * 18)))
        * np.sin(z * np.pi / 0.21) ** 2,
        0.23,
    )
for t in [4.52, 4.67, 18.3, 18.47]:
    z = clock(2)
    add(
        t,
        0.038
        * (
            np.sin(tau * 1750 * z)
            + 0.5 * np.sin(tau * 1790 * z)
            + 0.39 * np.sin(tau * 3770 * z)
        )
        * np.exp(-4.3 * z)
        * np.minimum(1, z * 500),
        0.72,
    )
for t in np.arange(15, 21.8, 0.54):
    z = clock(0.33)
    add(
        t,
        (band(z, 70, 240) * 1.2 + band(z, 680, 3000) * 0.12)
        * np.exp(-23 * z)
        * np.minimum(1, z * 400),
        0.45,
    )
for t in [29.42, 30.12, 30.86, 31.59]:
    z = clock(0.18)
    add(
        t,
        0.049
        * (np.sin(990 * z) + 0.7 * np.sin(2320 * z) + 0.3 * band(z, 700, 2400))
        * np.exp(-31 * z),
        0.68,
    )
s *= np.clip(np.minimum(x / 0.9, (52 - x) / 2.6), 0, 1)[:, None]
from pathlib import Path

out = Path(__file__).resolve().parent / "build"
out.mkdir(exist_ok=True)
write(out / "track.wav", sr, (s * 28000 / np.max(abs(s))).astype("int16"))
