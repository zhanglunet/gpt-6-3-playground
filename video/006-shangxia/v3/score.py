"""Original electronic score for the ten-second and twenty-two-second films.
48 kHz. All sound is synthesized locally. No presets, samples, or network requests.
"""

import argparse, wave
from pathlib import Path
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

root = Path(__file__).resolve().parent
sr = 48000
options = argparse.ArgumentParser()
options.add_argument(
    "--director", action="store_true", help="Score the four-shot edit."
)
long_cut = options.parse_args().director
length = 22 if long_cut else 10
prefix = "director-" if long_cut else ""
n = length * sr
rng = np.random.default_rng(1744)
t = np.arange(n) / sr
tau = 2 * np.pi
strings = np.zeros((n, 2))
water = np.zeros_like(strings)
air = np.zeros_like(strings)


def pan(target, start, x, p):
    a = int(start * sr)
    ln = min(n - a, len(x))
    target[a : a + ln, :] += x[:ln, None] * np.sqrt([1 - p, p])


def noise(length, lo, hi):
    x = rng.standard_normal(length)
    x = sosfilt(butter(3, [lo, hi], fs=sr, btype="bandpass", output="sos"), x)
    return x / x.std()


def string(freq, amount, port=0, plucking=0.204):
    # Two slightly detuned strings excite the air and lose their upper partials first.
    u = t[: int(sr * 4.83)]
    bend = (
        1
        + port * np.exp(-u * 9)
        + 0.0029 * np.sin(tau * 4.92 * u) * (1 - np.exp(-6 * u))
        + 0.004 * np.exp(-51 * u)
    )
    angle = tau * freq * np.cumsum(bend) / sr
    v = np.zeros_like(u)
    for k in range(1, 24):
        a = np.sin(k * plucking * np.pi) / (k**1.12)
        wo = angle * k * (1 + k * k * 0.000019)
        decay = (1.12 + 0.11 * k + 0.025 * k * k) * (freq / 380) ** 0.25
        v += (
            a
            * (np.sin(wo) + 0.361 * np.sin(wo * 1.0023 + 0.02 * k))
            * np.exp(-u * decay)
        )
    v *= 1 - np.exp(-128 * u)
    brush = noise(len(v), 710, 3900) * np.exp(-79 * u) * (1 - np.exp(-370 * u))
    return amount * (v + 0.042 * brush)


# Same thirteen attacks as the first and second cuts.
attacks = [
    (0.21, 50, 0.192, 0.4, 0),
    (0.5, 57, 0.088, 0.59, 0),
    (1.45, 62, 0.139, 0.56, -0.012),
    (2.14, 64, 0.092, 0.48, 0),
    (2.58, 69, 0.121, 0.58, -0.031),
    (4.12, 55, 0.162, 0.32, 0),
    (4.72, 62, 0.106, 0.6, 0),
    (5.1, 67, 0.128, 0.54, -0.014),
    (5.52, 64, 0.112, 0.45, 0),
    (6.33, 59, 0.093, 0.53, 0),
    (7.12, 50, 0.183, 0.48, 0),
    (7.2, 57, 0.093, 0.58, 0),
    (7.38, 62, 0.086, 0.39, 0),
]
if long_cut:
    attacks += [
        # A short pickup leads into the right pavilion. The register rises as the eaves pass.
        (9.68, 57, 0.118, 0.58, 0),
        (10.1, 62, 0.152, 0.64, -0.014),
        (10.47, 64, 0.098, 0.61, 0),
        (10.91, 67, 0.104, 0.58, -0.017),
        (11.54, 69, 0.116, 0.54, -0.024),
        (12.44, 64, 0.082, 0.52, 0),
        (13.19, 62, 0.132, 0.46, -0.008),
        # The roof shades the camera. The music leaves a little space for a bird call.
        (14.27, 55, 0.125, 0.34, 0),
        (14.49, 59, 0.09, 0.39, 0),
        (14.7, 62, 0.117, 0.45, 0),
        (15.11, 67, 0.107, 0.49, 0.013),
        (15.64, 69, 0.085, 0.52, -0.032),
        (16.31, 57, 0.124, 0.48, 0),
        (17.24, 64, 0.082, 0.38, 0),
        # Return to the stair. Allow the last octave to decay through the end.
        (17.71, 62, 0.105, 0.44, -0.013),
        (18.32, 55, 0.136, 0.46, 0),
        (18.53, 59, 0.079, 0.39, 0),
        (18.79, 62, 0.111, 0.51, 0.007),
        (19.16, 57, 0.088, 0.47, 0),
        (19.78, 50, 0.163, 0.45, 0),
        (19.99, 57, 0.089, 0.54, 0),
        (20.17, 62, 0.101, 0.55, -0.013),
    ]
for start, key, gain, p, slide in attacks:
    f = 440 * 2 ** ((key - 69) / 12)
    pan(strings, start, string(f, gain, slide, rng.uniform(0.159, 0.257)), p)
    # A sympathetically ringing octave, heard from the opposite bank.
    pan(strings, start + 0.052, string(f * 2, 0.077 * gain, 0, 0.31), 1 - p)

# A few low, airy flute tones supported by the plucked notes.
flute = [
    (1.23, 62, 1.02, 0.019, 0.37),
    (2.21, 64, 0.48, 0.018, 0.41),
    (2.64, 69, 1.35, 0.018, 0.46),
    (4.48, 62, 0.69, 0.016, 0.55),
    (5.12, 67, 0.48, 0.019, 0.6),
    (5.58, 64, 1.14, 0.016, 0.54),
    (7.37, 62, 1.92, 0.013, 0.47),
]
if long_cut:
    flute += [
        (9.88, 62, 1.05, 0.016, 0.61),
        (10.94, 67, 0.56, 0.015, 0.54),
        (11.43, 69, 1.18, 0.016, 0.49),
        (12.55, 64, 0.62, 0.013, 0.45),
        (13.21, 62, 0.71, 0.013, 0.43),
        (14.55, 59, 0.58, 0.015, 0.31),
        (15.07, 67, 0.52, 0.014, 0.37),
        (15.59, 69, 0.55, 0.012, 0.43),
        (17.16, 64, 0.61, 0.014, 0.45),
        (17.74, 62, 0.66, 0.013, 0.51),
        (18.39, 59, 0.96, 0.015, 0.54),
        (19.35, 57, 0.65, 0.012, 0.52),
        (20.05, 62, 1.58, 0.014, 0.49),
    ]
for start, key, duration, amp, side in flute:
    u = t[: round(sr * duration)]
    f = 440 * 2 ** ((key - 69) / 12)
    wobble = 1 + 0.0044 * np.sin(tau * 4.986 * u + 0.27) - 0.018 * np.exp(-u * 10)
    phi = tau * f * np.cumsum(wobble) / sr
    tone = (
        np.sin(phi)
        + 0.188 * np.sin(2 * phi + 0.67)
        + 0.112 * np.sin(3 * phi + 0.265)
        + 0.046 * noise(len(u), 820, 2850)
    )
    env = (1 - np.exp(-11 * u)) * (1 - np.exp(-6.1 * (duration - u)))
    pan(strings, start, tone * amp * env, side)

for ch in (0, 1):
    u = t[: int(sr * 2.13)]
    # Short early reflections, then a diffuse tail, instead of a dry oscillator.
    ir = 0.0024 * noise(len(u), 150, 4410) * np.exp(-3.29 * u) * (1 - np.exp(-48 * u))
    for at, v in [(0.046, 0.142), (0.081, 0.131), (0.128, 0.084), (0.242, 0.062)]:
        ir[int((at + rng.uniform(-0.011, 0.011)) * sr)] += v
    strings[:, ch] += fftconvolve(strings[:, ch], ir)[:n]
    # Breeze through the willow crowns. Left and right waves are deliberately uncorrelated.
    gust = (
        0.61 + 0.19 * np.sin(2.056 * t + ch * 0.6) + 0.11 * np.cos(0.902 * t + ch * 0.4)
    )
    air[:, ch] += (0.0038 * noise(n, 127, 740) + 0.0016 * noise(n, 1470, 3810)) * gust
    water[:, ch] += 0.0027 * noise(n, 103, 378) + 0.00126 * noise(n, 344, 1066)
for i in range(24 if long_cut else 11):
    start = i * 0.94 + 0.08 + rng.uniform(-0.064, 0.154)
    side = 0.5 + 0.43 * np.sin(i * 3.65)
    u = t[:sr]
    env = (1 - np.exp(-5.9 * u)) * np.exp(-3.51 * u)
    pan(
        water,
        start,
        env * (0.013 * noise(sr, 505, 2650) + 0.021 * noise(sr, 233, 504)),
        side,
    )
    for j in range(35):
        pitch = rng.lognormal(6.55, 0.446)
        u = t[: int(sr * 0.081)]
        y = (
            np.sin(tau * pitch * u * (1 + 0.527 * u))
            * np.exp(-u * rng.uniform(39, 153))
            * (1 - np.exp(-390 * u))
        )
        pan(
            water,
            min(length - 0.03, start + rng.uniform(0.09, 0.61)),
            y * rng.uniform(0.00094, 0.0078),
            side,
        )
calls = [
    (0.86, 0.21, 2050, 811, 0.18),
    (1.19, 0.107, 2320, 435, 0.16),
    (1.37, 0.098, 2212, 328, 0.2),
    (6.613, 0.18, 1864, 658, 0.81),
    (6.9, 0.23, 1975, 540, 0.87),
    (7.209, 0.139, 2240, 400, 0.83),
]
if long_cut:
    calls += [
        (11.96, 0.17, 1940, 561, 0.72),
        (12.25, 0.129, 2112, 493, 0.73),
        (16.42, 0.16, 1861, 851, 0.13),
        (16.72, 0.14, 2051, 622, 0.16),
        (16.96, 0.103, 2250, 408, 0.19),
    ]
for start, dur, low, delta, p in calls:
    u = t[: round(sr * dur)]
    r = u / dur
    hz = low + delta * np.sin(np.pi * r - 0.177) + 36 * np.sin(21 * r)
    phase = tau * np.cumsum(hz) / sr
    sound = (np.sin(phase) + 0.114 * np.sin(2 * phase)) * np.sin(np.pi * r) ** 2
    pan(air, start, sound * 0.0102, p)
    pan(air, start + 0.118, sound * 0.00185, 1 - p)


def write(name, x):
    with wave.open(str(root / "work" / name), "wb") as f:
        f.setparams((2, 2, sr, 0, "NONE", ""))
        f.writeframes(np.round(x * 32767).astype("<i2").tobytes())


(root / "work").mkdir(exist_ok=True)
if long_cut:
    # A little early reflection under the gallery and closer water near the landing.
    shade = 0.5 * (np.tanh((t - 14) / 0.37) - np.tanh((t - 17.4) / 0.5))
    for ch, dt in enumerate([0.025, 0.038]):
        delay = int(sr * dt)
        strings[delay:, ch] += 0.14 * shade[delay:] * strings[:-delay, 1 - ch]
    air *= 1 - 0.22 * shade[:, None]
    water *= (1 + 0.24 * shade + 0.12 * (1 + np.tanh(t - 18)))[:, None]
fade = np.minimum(1, np.minimum(t / 0.18, (length - t) / 0.882))[:, None]
music = fade * strings
ambience = fade * (air + water)
mix = music + ambience
# Soft compression leaves headroom for AAC.
mix = np.tanh(mix * 2.85)
mix *= 0.545 / np.max(np.abs(mix))
write(prefix + "score.wav", mix)
write(prefix + "ambience.wav", ambience * 0.72 / np.max(np.abs(ambience)))
print(
    "RMS dBFS",
    20 * np.log10(np.sqrt(np.mean(mix**2))),
    "peak dBFS",
    20 * np.log10(np.max(np.abs(mix))),
)
