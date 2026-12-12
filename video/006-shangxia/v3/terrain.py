"""Model the lake margin and the layered, mostly hidden garden behind it."""

from math import sin, cos, pi, exp
from random import Random
from mathutils import Vector as V, noise
import bpy as b
from stage import Batch, ROOT, group, surface, materials
from garden_hall import lintel, column
from roof import roof
import canopy


def coast(x):
    return (
        1.28
        + 0.53 * sin(x * 0.34)
        + 0.32 * cos(0.71 * x)
        + 0.11 * sin(1.618 * x)
        - 17 * exp(-(((x + 51) / 6.01) ** 2))
        - 7 * exp(-(((x - 49) / 6.89) ** 2))
    )


def ground(x, y):
    shore = y - coast(x)
    if shore < -0.86:
        return -1.4
    if shore < 0:
        return shore * 1.63
    h = (
        0.96
        - 0.955 * exp(-shore * 2.96)
        + 0.102 * cos(x * 0.9)
        + 0.156 * sin(0.72 * y + x * 0.51)
    )
    fade = min(1, max(0, (shore - 0.6) / 4.3))
    t = noise.fractal(V((x * 0.086, y * 0.068, 0.921)), 1, 2, 4)
    h += fade * (
        0.38 * t
        + max(0, min(1, (y - 6) / 9))
        * (0.62 * t + noise.fractal(V((x * 0.047, y * 0.056, 1.26)), 1, 2, 3) * 1.57)
    )
    for cx, cy, height, dx, dy in [
        (-23, 22, 9.4, 10.6, 10.1),
        (23, 20, 8.6, 10, 9.4),
        (1, 32, 4.5, 17, 7),
        (-49, 23, 13, 11.1, 14.5),
        (47, 22, 12, 10, 12),
        (-37, 57, 15, 20, 22),
        (28, 51, 13, 22, 13),
    ]:
        h += fade * height * exp(-(((x - cx) / dx) ** 2) - ((y - cy) / dy) ** 2)
    return h


def hills():
    B = Batch()
    nx = 386
    ny = 154
    for j in range(ny):
        y = -19 + j * 0.616
        for i in range(nx):
            x = (i - nx / 2) * 0.467
            k = B.point((x, y, ground(x, y)))
            if i * j:
                B.face(
                    (k - nx - 1, k - nx, k, k - 1),
                    "earth",
                    [(x - 0.467, y - 0.616), (x, y - 0.616), (x, y), (x - 0.467, y)],
                    True,
                )
    B.object("Soft earth • local height field", "05 • 湖岸 / Shore")
    for index, (dist, h, c) in enumerate(
        [(82, 19, "46583b"), (120, 30, "4f6055"), (162, 38, "788477")]
    ):
        m = "distant" + str(index)
        surface(m, c, 0.91, atmosphere=True)
        B = Batch(False)
        for j in range(43):
            y = dist + (j - 22) * 1.76
            for i in range(255):
                x = (i - 127) * 2.1
                t = noise.fractal(
                    V((x * 0.039, y * 0.054, index * 1.92)), 1.04, 2.13, 5
                )
                H = (
                    h
                    + 7.02 * cos(x * 0.036 + index)
                    + 6 * sin(x * 0.092 + index * 3.31)
                    + t * 6.9
                    + 1.8 * noise.fractal(V((x * 0.13, y * 0.14, index + 0.8)), 1, 2, 3)
                ) * exp(-(((j - 24) / 13) ** 2))
                k = B.point((x, y, H - 2.8 - 6 * exp(-(((j - 1) / 3.2) ** 2))))
                if i * j:
                    B.face((k - 256, k - 255, k, k - 1), m, smooth=True)
        B.object("Ridges • " + str(index), "08 • 山峦 / Horizon")


def load(key):
    with b.data.libraries.load(str(ROOT / (key + ".blend")), link=False) as (src, dst):
        dst.objects = sorted(
            [s for s in src.objects if "LOD" not in s or s.endswith("LOD0")]
        )
    return dst.objects


def stones():
    r = Random(1221)
    R = r.uniform
    rocks = load("rock_moss_set_01") + load("rock_moss_set_02")
    shrubs = load("shrub_03")

    def scatter(pool, name, x, y, z, w, d, h):
        obj = r.choice(pool)
        v = obj.bound_box
        dims = [max(p[i] for p in v) - min(p[i] for p in v) for i in range(3)]
        scale = (w / dims[0], d / dims[1], h / dims[2])
        canopy.place(
            [obj],
            name,
            "05 • 湖岸 / Shore",
            x,
            y,
            z - min(p[2] for p in v) * scale[2],
            scale,
            R(0, 2 * pi),
        )

    for i in range(247):
        x = R(-55, 49)
        y = coast(x) + R(-0.32, 0.66)
        if abs(x) < 8 or abs(x - 36) < 2.7:
            continue
        w = R(0.46, 2.29)
        scatter(rocks, "Lake margin", x, y, -0.38, w, w * R(0.73, 1.12), R(0.71, 1.53))
    for i in range(76):
        x = R(-51, 49)
        y = R(2.78, 18.96)
        if abs(x) < 9:
            continue
        w = R(0.62, 2.31)
        scatter(
            rocks,
            "Small outcrop",
            x,
            y,
            ground(x, y) - 0.32,
            w,
            w * R(0.68, 1.2),
            R(0.43, 1.26),
        )
    state = r.getstate()
    for i in range(49):
        X = R(-58, -43)
        Y = coast(X) + R(-0.15, 3.55)
        scatter(
            rocks,
            "West bank",
            X,
            Y,
            ground(X, Y) - 0.37,
            R(0.8, 2.18),
            R(0.97, 1.64),
            R(0.71, 1.42),
        )
    r.setstate(state)
    for X, Y in [(-13, 5), (12, 6), (25, 5), (-30, 9), (-25, 13), (32, 7)]:
        for i in range(6):
            x = X + R(-2, 2)
            y = Y + R(-1.4, 1.49)
            h = R(1.2, 3.5)
            scatter(
                rocks,
                "Garden stones",
                x,
                y,
                ground(x, y) - 0.53,
                R(0.75, 1.81),
                R(0.74, 2.18),
                h,
            )
    for i in range(415):
        x = R(-51, 46)
        y = coast(x) + R(0.44, 5.38)
        if abs(x) < 8:
            continue
        size = R(0.18, 0.83)
        scatter(
            shrubs,
            "Shore undergrowth",
            x,
            y,
            ground(x, y) - 0.074,
            size,
            size * R(0.8, 1.2),
            size * R(0.65, 1.61),
        )


def court(x, y, w, d, floor, id):
    c = "09 • Rear courtyards"
    B = Batch()
    B.box(x, y, floor - 1.24, w + 0.64, d + 0.61, 2.6, "base")
    B.box(x, y + 0.61, floor + 1.57, w - 0.43, d - 1.08, 3.13, "plaster")
    for i in range(6):
        X = x - w / 2 + i * w / 5
        column(B, X, y - d / 2, floor, 3.26, 0.15, "red")
        if i < 5:
            X += w / 10
            B.box(
                X, y - d / 2 + 1.097, floor + 1.413, w / 5 - 0.24, 0.11, 2.769, "rust"
            )
            B.box(X, y - d / 2 + 1.034, floor + 1.66, w / 5 - 0.47, 0.11, 1.69, "paper")
            for k in range(-2, 3):
                B.box(
                    X + k * w * 0.023,
                    y - d / 2 + 0.97,
                    floor + 1.65,
                    0.047,
                    0.043,
                    1.684,
                    "green",
                )
    lintel(B, x, y, floor + 3.332, w, d, 5)
    B.box(x, y, floor + 3.518, w + 0.71, d + 0.81, 0.32, "wood")
    B.object(id + " / plaster walls", c)
    roof(id, c, x, y, floor + 3.95, w / 2 + 1.1, d / 2 + 0.99, 2.21, False, 0)


def grass():
    r = Random(103)
    R = r.uniform
    B = Batch(False)
    for i in range(1263):
        x = R(-51, 51)
        y = coast(x) + R(0.32, 7.1)
        if abs(x) < 8:
            continue
        h = R(0.10, 0.51)
        m = r.choice(["field0", "field1", "field2", "field3"])
        for j in range(15):
            a = R(0, 2 * pi)
            u = R(0, 0.32)
            p = V((x + cos(a) * u, y + sin(a) * u, 0))
            p.z = ground(p.x, p.y) - 0.046
            w = V((-sin(a), cos(a), 0)) * R(0.017, 0.036)
            tip = p + V((cos(a) * h * 0.51, sin(a) * h * 0.51, h * R(0.61, 1.29)))
            B.face([B.point(p - w), B.point(p + w), B.point(tip)], m)
    B.object("Lakeside grass", "05 • 湖岸 / Shore")


def landscape():
    hills()
    court(-6, 23, 12.56, 6.39, 3.01, "Back court")
    court(10.8, 28.83, 11, 5.24, 5.56, "Garden gate")
    court(-39, 19, 10, 5.28, 6.04, "West lodge")
    # An extra partial facade peeking through the east slope.
    court(19.1, 17.5, 8.41, 4.5, 7.69, "East court")
    stones()
    canopy.grove(ground)
    grass()
