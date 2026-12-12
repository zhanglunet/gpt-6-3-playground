"""Timber framing, stairs and balustrades based on the painting's visible layout."""

from math import ceil, pi, cos, sin
from mathutils import Vector as V
from stage import Batch
from roof import roof


def rail(B, start, end, z, kind="bridge", cap=True, skip_first=False, skip_last=False):
    a = V((*start, z))
    c = V((*end, z))
    up = V((0, 0, 1))
    length = (c - a).length
    if length < 0.16:
        return
    pale = kind == "pale"
    m = "white" if pale else ("red" if kind == "bridge" else "green")
    m2 = "white" if pale else ("green" if kind == "bridge" else "red")
    n = max(1, round(length / (1.68 if pale else 1.58)))
    d = (c - a).normalized()
    for h, w, depth, k in [
        (0.115, 0.117, 0.129, m),
        (0.603, 0.087, 0.068, m2),
        (0.813, 0.133, 0.113, m),
    ]:
        B.beam(a + up * h, c + up * h, w, k, depth)
    if not pale:
        B.beam(a + up * 0.548, c + up * 0.548, 0.071, "lightwood", 0.031)
    for i in range(n + 1):
        p = a.lerp(c, i / n)
        w = 0.17 if pale else 0.129
        if skip_last and i == n:
            break
        skip = i == 0 and skip_first
        if not skip:
            B.beam(p, p + up * 0.937, w, m)
        if pale and not skip:
            B.box(*p + up * 0.91, w + 0.036, w + 0.036, 0.08, m)
            B.lathe(
                *p + up * 0.95,
                [
                    (0, 0.071),
                    (0.035, 0.065),
                    (0.094, 0.091),
                    (0.152, 0.079),
                    (0.218, 0.031),
                ],
                "white",
                8
            )
        elif cap and not skip:
            B.box(*p + up * 0.901, w + 0.038, w + 0.038, 0.044, "copper")
            B.lathe(
                *p + up * 0.923, [(0, 0.048), (0.041, 0.054), (0.092, 0.022)], "gold", 8
            )
        if i == n:
            continue
        width = length / n
        # Low repeated fret panel, open above its crossbeam.
        for r in (0.24, 0.76):
            u = p + r * width * d
            B.beam(u + 0.17 * up, u + 0.59 * up, 0.054 if not pale else 0.081, m2)
        if width > 0.88:
            center = p + 0.5 * width * d
            W = width * 0.166
            for side in (-1, 1):
                u = center + side * d * W
                B.beam(u + 0.28 * up, u + 0.491 * up, 0.044 if not pale else 0.058, m)
                B.beam(
                    u + 0.39 * up,
                    center + side * d * 0.26 * width + 0.39 * up,
                    0.044,
                    m2,
                )
            for h in (0.28, 0.49):
                B.beam(
                    center - W * d + h * up,
                    center + W * d + h * up,
                    0.047 if not pale else 0.06,
                    m,
                )
        for f in (0.25, 0.75):
            u = p + d * width * f
            B.beam(u + 0.627 * up, u + 0.771 * up, 0.081, m)


def column(B, x, y, base, h, r, paint):
    B.lathe(
        x,
        y,
        base,
        [
            (0, 1.52 * r),
            (0.061, 1.47 * r),
            (0.134, 1.22 * r),
            (0.188, 1.39 * r),
            (0.228, 1.23 * r),
        ],
        "base",
        16,
    )
    B.lathe(
        x,
        y,
        base,
        [(0.225, r), (0.53, r * 1.008), (h - 0.134, 0.886 * r), (h, r * 0.91)],
        paint,
        20,
    )
    for zz in [h - 0.364, h - 0.204]:
        B.lathe(x, y, base + zz, [(0, r * 0.951), (0.049, r * 0.96)], "gold", 16)
    B.box(x, y, base + h - 0.047, r * 2.35, r * 2.35, 0.19, "rust")


def bracket(B, x, y, z, span, depth, upscale=1):
    # a compact set of interlocking cross-beams
    for i in range(3):
        t = z + i * 0.106
        for dx in [-1, 1]:
            B.box(x + dx * (0.126 + i * 0.083), y, t, 0.194, 0.315, 0.175, "blue")
            B.box(
                x + dx * (0.126 + i * 0.083), y, t + 0.029, 0.20, 0.325, 0.026, "gold"
            )
        B.box(x, y, t - 0.076, 0.53 + i * 0.22, 0.337, 0.068, "teal")
        B.box(x, y, t, 0.154, 0.54 + i * 0.204, 0.105, "green")
    for side in [-1, 1]:
        B.beam(
            (x, y, z - 0.425), (x + side * 0.422, y, z - 0.026), 0.126, "rust", 0.137
        )
        B.beam(
            (x + side * 0.108, y - 0.066, z - 0.338),
            (x + side * 0.384, y - 0.066, z - 0.061),
            0.023,
            "gold",
        )


def lintel(B, x, y, z, W, D, bays):
    for sign in (-1, 1):
        for zz, r, sz, m in [
            (0, 0.25, 0.19, "ink"),
            (-0.124, 0.244, 0.046, "gold"),
            (-0.205, 0.23, 0.125, "rust"),
            (-0.3, 0.23, 0.063, "green"),
        ]:
            B.box(x, y + sign * D / 2, z + zz, W + 0.35, r, sz, m)
            B.box(x + sign * W / 2, y, z + zz, r, D + 0.35, sz, m)
        for j in range(bays):
            X = x + ((j + 0.5) / bays - 0.5) * W
            Y = y + sign * (D / 2 + 0.135)
            for k in [-1, 1]:
                B.box(X + k * 0.31, Y, z, 0.36, 0.019, 0.036, "paint")
            B.box(X, Y, z, 0.195, 0.018, 0.112, "teal")
            B.tube([(X, Y, z), (X, Y + sign * 0.017, z)], 0.046, "gold", 8)


def windows(B, x, y, z, w, h, count, side=0, open_center=False):
    """Sliding lattice panels, with relief on the outer side."""
    forward = V((0, -1, 0)) if side == 0 else V((side, 0, 0))
    d = V((1, 0, 0)) if side == 0 else V((0, 1, 0))
    H = V((0, 0, 1))
    width = w / count

    def panel(p, t, Z, W, D, h0, m):
        a = p + Z * H + t * forward
        B.beam(a - W * d / 2, a + W * d / 2, D, m, h0)

    for j in range(count):
        p = V((x, y, z)) + ((j + 0.5) * width - w * 0.5) * d
        if open_center and abs((j + 0.5) - count / 2) < 1:
            continue
        panel(p, 0, 0.5 * h, width - 0.008, 0.071, h, "green")
        panel(p, 0.047, 0.462, width - 0.12, 0.04, 0.688, "rust")
        panel(p, 0.072, 0.47, width - 0.204, 0.034, 0.522, "lattice")
        panel(
            p,
            0.049,
            (0.872 + h - 0.154) * 0.5,
            width - 0.106,
            0.036,
            h - 1.026,
            "paper" if j % 6 != 0 else "shoji",
        )
        for t in [-1, 1]:
            panel(
                p + d * t * (width * 0.5 - 0.03),
                0.077,
                h * 0.5,
                0.052,
                0.088,
                h,
                "green",
            )
            panel(
                p + d * t * (width * 0.5 - 0.073),
                0.096,
                h * 0.5,
                0.013,
                0.018,
                h,
                "lightwood",
            )
        for Z in [0.112, 0.851, h - 0.123, h - 0.536]:
            panel(p, 0.076, Z, width, 0.072, 0.081, "green")
        n = round((h - 1.42) / 0.225)
        for k in range(1, n):
            panel(
                p,
                0.094,
                0.878 + k * (h - 1.417) / n,
                width - 0.07,
                0.04,
                0.026,
                "lattice",
            )
        for s in [-1, 0, 1]:
            panel(
                p + d * (s * (width - 0.09) / 4),
                0.096,
                (0.872 + h - 0.154) * 0.5,
                0.034,
                0.037,
                h - 1.026,
                "lattice",
            )
        panel(p, 0.098, h - 0.319, width - 0.084, 0.037, 0.036, "lattice")
        if j % 2 == 0 and side == 0:
            handle = p + forward * 0.136 + d * (width * 0.5 - 0.07) + 1.13 * H
            B.tube([handle, handle + forward * 0.059], 0.047, "gold", 10)
    panel(V((x, y, z)), 0, 0.077, w + 0.17, 0.202, 0.152, "wood")


def storey(coll, x, y, base, w, d, h, bays, letter, open_center):
    B = Batch()
    # The narrower upper room leaves an open gallery behind the pale parapet.
    for i in range(bays + 1):
        X = x + w * (i / bays - 0.5)
        for j in [-1, 1]:
            Y = y + j * d / 2
            column(B, X, Y, base, h - 0.22, 0.144, "green")
            bracket(B, X, Y, base + h - 0.30, w, d)
    for j in [-1, 1]:
        for i in range(1, 4):
            column(
                B, x + j * w / 2, y + (i / 4 - 0.5) * d, base, h - 0.22, 0.14, "green"
            )
    lintel(B, x, y, base + h - 0.03, w, d, bays)
    B.box(x, y, base + h + 0.145, w + 0.62, d + 0.64, 0.205, "wood")
    for i in range(bays * 2 + 1):
        X = x + (i / (bays * 2) - 0.5) * w
        B.box(X, y, base + h - 0.079, 0.16, d + 0.69, 0.177, "red")
    # Enclosed rooms sit further inland than the columns.
    WW = w - 2.6
    DD = d - 2.45
    windows(
        B,
        x,
        y - DD * 0.5,
        base,
        WW,
        h - 0.19,
        14 if bays == 5 else 10,
        open_center=open_center,
    )
    windows(B, x, y + DD * 0.5, base, WW, h - 0.19, 14 if bays == 5 else 10)
    for k in [-1, 1]:
        windows(B, x + k * WW / 2, y, base, DD, h - 0.2, 8 if bays == 5 else 6, k)
        B.box(x + k * WW / 2, y + DD / 2, base + h / 2, 0.18, 0.19, h, "green")
        B.box(x + k * WW / 2, y - DD / 2, base + h / 2, 0.18, 0.19, h, "green")
        if open_center:
            rail(
                B,
                (x + k * 1.63, y - d / 2),
                (x + k * w / 2, y - d / 2),
                base,
                "gallery",
            )
            rail(
                B,
                (x + k * w / 2, y - d / 2),
                (x + k * w / 2, y + d / 2),
                base,
                "gallery",
            )
    if open_center:
        B.box(x, y + 1.94, base + 0.841, 2.48, 0.598, 0.134, "wood")
        B.box(x, y + 1.94, base + 0.903, 2.55, 0.613, 0.044, "lightwood")
        # Silhouettes of a stand with a pair of simple ceramic vessels.
        for pos in (-0.76, 0.76):
            B.lathe(
                x + pos,
                y + 1.97,
                base + 0.92,
                [
                    (0, 0.11),
                    (0.075, 0.14),
                    (0.27, 0.185),
                    (0.4, 0.074),
                    (0.49, 0.069),
                    (0.52, 0.091),
                ],
                "porcelain",
                14,
            )
        B.box(x, y + 2.761, base + 2.02, 1.31, 0.05, 2.84, "rust")
        B.box(x, y + 2.693, base + 2.02, 1.137, 0.04, 2.612, "silk")
        for jj in range(-5, 6):
            B.box(
                x + jj * 0.098, y + 2.654, base + 2.028, 0.009, 0.027, 2.40, "lightwood"
            )
        for k in [-1, 1]:
            for m in [-1, 1]:
                B.box(
                    x + k * 1.08,
                    y + 1.94 + m * 0.19,
                    base + 0.395,
                    0.117,
                    0.107,
                    0.79,
                    "wood",
                )
        # Diffuse spill through the side screens, with no visible luminaire.
        import bpy
        from stage import group

        lamp = bpy.data.lights.new("Screen bounce", "AREA")
        lamp.shape = "RECTANGLE"
        lamp.size = 3.28
        lamp.size_y = 2.55
        lamp.energy = 114
        lamp.color = (1, 0.851, 0.65)
        ob = bpy.data.objects.new("Reflected window light", lamp)
        group(coll).objects.link(ob)
        ob.location = (1.35, 0.9, 4.05)
        ob.rotation_euler = (
            (V((0, 4.0, 2.4)) - ob.location).to_track_quat("-Z", "Y").to_euler()
        )
    B.object(letter + " • columns and lattices", coll)


def main():
    coll = "01 • 上下天光 / Hall"
    B = Batch()
    # The outer terrace and platform turn back to the shore.
    B.box(0, 1.65, 0.61, 15.64, 10.48, 1.08, "pier")
    B.box(0, 1.65, 1.123, 15.86, 10.58, 0.156, "step")
    for i in range(17):
        for j in range(10):
            B.box(
                (i - 8) * 0.92,
                1.65 + (j - 4.5) * 1.04,
                1.217,
                0.914,
                1.037,
                0.053,
                "floor",
            )
    B.box(0, 1.94, 5.48, 15.97, 10.55, 0.266, "white")
    B.box(0, 1.94, 5.665, 16.16, 10.77, 0.123, "base")
    B.box(0, 1.94, 5.802, 16.15, 10.78, 0.15, "white")
    B.box(0, 1.94, 5.901, 15.94, 10.57, 0.061, "floor")
    for k in [-1, 1]:
        rail(B, (-7.892, 1.94 + k * 5.205), (7.892, 1.94 + k * 5.205), 5.932, "pale")
        rail(
            B,
            (k * 7.892, -3.265),
            (k * 7.892, 7.145),
            5.932,
            "pale",
            skip_first=True,
            skip_last=True,
        )
    B.object("Limewashed terrace and quay", coll, 0.007)
    storey(coll, 0, 1.94, 1.247, 14.14, 9.17, 3.84, 5, "01", True)
    storey(coll, 0, 1.94, 5.933, 9.92, 6.22, 3.21, 3, "02", False)
    roof("Upper hall", coll, 0, 1.94, 9.702, 6.24, 4.263, 2.674, False, 2)
    B = Batch()
    # Floating boardwalk and a low water landing with side rails.
    B.box(0, -4.287, 0.998, 16.23, 2.052, 0.345, "base")
    for i in range(74):
        B.box((i - 36.5) * 0.219, -4.289, 1.184, 0.214, 2.046, 0.101, "deck")
    for i in range(-4, 5):
        B.box(i * 1.955, -5.026, 0.376, 0.236, 0.297, 1.124, "pier")
        B.box(i * 1.955, -5.026, 0.755, 0.411, 0.42, 0.162, "step")
    for k in [-1, 1]:
        rail(B, (k * 1.71, -5.178), (k * 8.01, -5.178), 1.238)
        rail(B, (k * 8.01, -3.355), (k * 8.01, -2.013), 1.238)
    for j in range(7):
        h = 1.24 - j * 0.149
        B.box(0, -5.48 - 0.39 * j, h - 0.128, 3.23, 0.416, 0.25, "step")
        B.box(0, -5.472 - 0.39 * j, h + 0.015, 2.51, 0.392, 0.03, "rust")
        B.box(0, -5.674 - 0.39 * j, h - 0.059, 2.51, 0.018, 0.151, "rust")
        for k in [-1, 1]:
            B.box(k * 1.49, -5.48 - 0.39 * j, h - 0.266, 0.255, 0.445, 0.698, "step")
    for k in [-1, 1]:
        B.beam(
            (k * 1.49, -5.25, 1.396), (k * 1.49, -8.086, 0.382), 0.277, "step", 0.117
        )
        B.box(k * 1.49, -8.058, 0.281, 0.318, 0.318, 0.618, "base")
        B.lathe(
            k * 1.49,
            -8.058,
            0.583,
            [(0, 0.124), (0.104, 0.145), (0.204, 0.085), (0.255, 0.03)],
            "step",
        )
    B.box(0, -8.459, 0.13, 3.672, 1.21, 0.313, "base")
    B.box(0, -8.459, 0.292, 3.775, 1.256, 0.09, "step")
    for k in (-1, 1):
        B.lathe(
            k * 1.688,
            -8.883,
            0.337,
            [
                (0, 0.118),
                (0.09, 0.131),
                (0.12, 0.088),
                (0.415, 0.088),
                (0.435, 0.101),
                (0.516, 0.075),
                (0.583, 0.028),
            ],
            "step",
            10,
        )
        B.beam(
            (k * 1.679, -8.959, 0.716),
            (k * 1.679, -8.01, 0.716),
            0.115,
            "lightwood",
            0.109,
        )
        B.beam(
            (k * 1.659, -8.06, 0.733), (k * 1.619, -5.15, 1.712), 0.109, "red", 0.119
        )
        for j in range(5):
            yy = -8.057 + j * 0.693
            zz = 0.458 + j * 0.229
            B.beam((k * 1.659, yy, zz - 0.09), (k * 1.659, yy, zz + 0.34), 0.088, "red")
        for j in range(7):
            B.box(
                k * 1.218,
                -5.473 - 0.39 * j,
                1.264 - j * 0.149,
                0.036,
                0.403,
                0.01,
                "lightwood",
            )
    B.object("Seven assumed steps • landing", coll, 0.008)
    shrubs = Batch(False)
    from random import Random

    r = Random(24)
    for col in [-5.67, -3.51, 3.51, 5.67]:
        y = -4.31
        z = 1.238
        B = Batch()
        B.lathe(
            col,
            y,
            z,
            [
                (0, 0.354),
                (0.098, 0.416),
                (0.17, 0.34),
                (0.419, 0.31),
                (0.53, 0.405),
                (0.591, 0.441),
            ],
            "base",
        )
        B.lathe(
            col,
            y,
            z + 0.588,
            [
                (0, 0.26),
                (0.38, 0.492),
                (0.426, 0.485),
                (0.44, 0.514),
                (0.48, 0.514),
                (0.485, 0.439),
            ],
            "porcelain",
            24,
        )
        B.lathe(col, y, z + 0.99, [(0, 0.481), (0.022, 0.494)], "gold", 24)

        def planter(x0, y0, base):
            for i in range(19):
                t = 2.399 * i
                sx = x0 + cos(t) * r.uniform(0.08, 0.44)
                sy = y0 + sin(t) * r.uniform(0.08, 0.45)
                h = base + r.uniform(0.16, 0.59)
                shrubs.tube(
                    [(x0, y0, base), (sx, sy, h)], 0.009, "green", 4, False, False
                )
                for u in range(24):
                    a = 2.4 * u
                    c = V(
                        (
                            sx + r.uniform(-0.128, 0.128),
                            sy + r.uniform(-0.128, 0.128),
                            h + r.uniform(-0.16, 0.06),
                        )
                    )
                    v = V((cos(a), sin(a), 0.48)) * r.uniform(0.057, 0.183)
                    d = V((-sin(a), cos(a), -0.16)) * 0.053
                    shrubs.quad(
                        [c, c + v * 0.49 + d, c + v, c + v * 0.49 - d],
                        r.choice(["green", "garden", "garden", "garden2"]),
                    )

        planter(col, y, z + 1.07)
        B.object("Potted plant • " + str(col), coll)
    shrubs.object("Potted evergreens", coll)


def pavilion(x, y, w, d, span, peak, name, paint="red", z=1.239):
    coll = "03 • 水亭 / Pavilions"
    B = Batch()
    B.box(x, y, z - 0.329, w + 0.98, d + 1.04, 0.301, "base")
    B.box(x, y, z - 0.114, w + 1.064, d + 1.114, 0.131, "step")
    for j in range(21):
        B.box(
            x + (j - 10) * (w + 1.01) / 21,
            y,
            z - 0.029,
            (w + 1.01) / 21 - 0.008,
            d + 1.04,
            0.064,
            "deck",
        )
    H = 3.14 if peak else 3.29
    for k in [-1, 1]:
        Y = y + k * d / 2
        for j in range(span + 1):
            X = x + w * (j / span - 0.5)
            column(B, X, Y, z, H - 0.18, 0.119, paint)
            bracket(B, X, Y, z + H - 0.28, w, d)
            B.box(X, Y, (z - 0.63) * 0.5, 0.238, 0.248, z - 0.314, "pier")
            B.box(X, Y, z - 0.501, 0.372, 0.368, 0.169, "base")
        rail(B, (x - w / 2, Y), (x + w / 2, Y), z, "gallery")
        B.box(x, Y, z + 0.424, w - 0.109, 0.342, 0.103, "wood")
        B.box(x + k * w / 2, y, z + H - 0.17, 0.229, d + 0.268, 0.185, "green")
    lintel(B, x, y, z + H, w, d, span)
    B.box(x, y, z + H + 0.186, w + 0.62, d + 0.61, 0.195, "wood")
    B.object(name + " • open frame", coll, 0.004)
    roof(
        name,
        coll,
        x,
        y,
        z + H + 0.501,
        w / 2 + 0.918,
        d / 2 + 0.896,
        2.19 if peak else 1.36,
        peak,
        1,
    )


def bridge(B, path):
    # Mitered boards and rails share vertices at each bend.
    path = [V(p) for p in path]
    directions = [(q - p).normalized() for p, q in zip(path, path[1:])]
    left = [V((-v.y, v.x)) for v in directions]
    offs = (
        [left[0]]
        + [(a + c) / (1 + a.dot(c)) for a, c in zip(left, left[1:])]
        + [left[-1]]
    )

    def pt(v, z):
        return V((v.x, v.y, z))

    for j, (p, q) in enumerate(zip(path, path[1:])):
        u = offs[j]
        v = offs[j + 1]
        num = ceil((q - p).length / 0.26)
        for i in range(num):
            a = (p - u).lerp(q - v, i / num)
            b = (p + u).lerp(q + v, i / num)
            c = (p + u).lerp(q + v, (i + 0.975) / num)
            d = (p - u).lerp(q - v, (i + 0.975) / num)
            B.quad(
                [pt(a, 1.235), pt(d, 1.235), pt(c, 1.235), pt(b, 1.235)],
                "deck" if i % 5 else "lightwood",
            )
        B.quad(
            [pt(p - u, 1.217), pt(p + u, 1.217), pt(q + v, 1.217), pt(q - v, 1.217)],
            "wood",
        )
        for k in (-1, 1):
            A = p + u * 0.914 * k
            C = q + v * 0.914 * k
            for z, w, h, m in [
                (0.986, 0.193, 0.281, "base"),
                (1.156, 0.201, 0.114, "white"),
                (0.813, 0.156, 0.088, "pier"),
            ]:
                B.beam(pt(A, z), pt(C, z), w, m, h)
            rail(
                B,
                A,
                C,
                1.235,
                skip_first=j > 0 or abs(p.x) == 8.01,
                skip_last=abs(q.x) == 8.01,
            )
            n = ceil((C - A).length / 2.93)
            for i in range(n):
                t = i / n
                pos = (p + u * 0.742 * k).lerp(q + v * 0.742 * k, t)
                B.beam(pt(pos, -0.3), pt(pos, 0.904), 0.216, "pier")
                B.box(pos.x, pos.y, 0.762, 0.312, 0.312, 0.163, "base")
                B.box(pos.x, pos.y, 0.032, 0.243, 0.243, 0.177, "shadowstone")


def walk():
    B = Batch()
    # Break at pavilion thresholds to keep the interior open.
    bridge(
        B,
        [
            (-8.01, -4.266),
            (-11.915, -4.266),
            (-15.51, -6.74),
            (-19.8, -4.49),
            (-22.33, -6.63),
            (-23.75, -6.63),
        ],
    )
    bridge(
        B,
        [
            (-30.25, -6.63),
            (-34.61, -6.63),
            (-39.68, -11.1),
            (-44.48, -11.1),
            (-49.4, -14.88),
        ],
    )
    bridge(
        B,
        [
            (8.01, -4.266),
            (11.72, -4.266),
            (13.48, -7.8),
            (16.37, -10.13),
            (19.42, -10.13),
        ],
    )
    bridge(
        B,
        [
            (22.58, -10.13),
            (26.41, -10.13),
            (29.7, -6.94),
            (33.28, -6.94),
            (36, -3.88),
            (36, 1.38),
        ],
    )
    B.object("Boardwalk • four reaches", "02 • 曲桥 / Walkways", 0.003)
    pavilion(-27, -6.63, 6.09, 3.28, 3, False, "West gallery")
    pavilion(21, -10.13, 3.11, 3.11, 1, True, "East pavilion")
    pavilion(36, 3.53, 5.21, 3.4, 3, False, "Shore veranda", "green")
