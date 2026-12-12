"""Original 10-second synthesized score; no recordings or sample packs."""

import wave
import numpy as np
from scipy.signal import butter, sosfilt

sr = 48000
time = np.arange(10 * sr) / sr
rng = np.random.default_rng(1744)
out = np.zeros((len(time), 2))


def place(start, sound, pan):
    k = round(start * sr)
    n = min(len(sound), len(out) - k)
    out[k : k + n] += sound[:n, None] * np.sqrt([1 - pan, pan])


def wash(low, high):
    band = butter(2, [low, high], fs=sr, btype="bandpass", output="sos")
    x = sosfilt(band, rng.standard_normal(len(time)))
    return x / np.std(x)


for side in [0, 1]:
    place(
        0,
        0.006 * wash(95, 450)
        + 0.0025 * wash(600, 1650) * (1 + 0.4 * np.sin(4 * time + side)),
        side,
    )
for start, key, amp, pan in [
    (0.21, 50, 0.27, 0.4),
    (0.5, 57, 0.105, 0.59),
    (1.45, 62, 0.16, 0.56),
    (2.14, 64, 0.103, 0.48),
    (2.58, 69, 0.13, 0.58),
    (4.12, 55, 0.21, 0.32),
    (4.72, 62, 0.12, 0.6),
    (5.1, 67, 0.13, 0.54),
    (5.52, 64, 0.14, 0.45),
    (6.33, 59, 0.1, 0.53),
    (7.12, 50, 0.235, 0.48),
    (7.2, 57, 0.105, 0.58),
    (7.38, 62, 0.092, 0.39),
]:
    f = 440 * 2 ** ((key - 69) / 12)
    t = time[: sr * 4]
    phase = (
        2
        * np.pi
        * f
        * (t + 0.00015 * (1 - np.exp(-70 * t)) + 0.000035 * np.sin(26 * t))
    )
    chord = sum(
        np.sin(phase * i * (1 + i * i * 0.00007)) * np.exp(-t * (0.86 + 0.35 * i)) / i
        for i in range(1, 9)
    )
    chord *= amp * (1 - np.exp(-180 * t))
    for delay, gain in [
        (0, 1),
        (0.089, 0.2),
        (0.163, 0.115),
        (0.293, 0.09),
        (0.398, 0.05),
    ]:
        place(start + delay, chord * gain, pan if not delay else 1 - pan)
for start, pitch, duration in [
    (1.03, 2320, 0.18),
    (1.27, 2840, 0.105),
    (6.76, 2210, 0.19),
    (7.02, 2490, 0.15),
]:
    t = time[: round(sr * duration)] / duration
    bird = (
        np.sin(2 * np.pi * duration * (pitch * t + 720 * t**2 - 680 * t**3))
        * np.sin(np.pi * t) ** 2
    )
    place(start, bird * 0.016, 0.18 if start < 2 else 0.82)
out *= np.minimum(1, np.minimum(time / 0.21, (10 - time) / 1.14))[:, None]
with wave.open("score.wav", "wb") as w:
    w.setparams((2, 2, sr, 0, "NONE", ""))
    w.writeframes((out / np.max(abs(out)) * 24000).astype("<i2").tobytes())
