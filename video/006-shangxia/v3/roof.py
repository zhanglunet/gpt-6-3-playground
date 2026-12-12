"""Swept eaves, gable and hip roof geometry. Dimensions are pictorial estimates."""

from math import ceil, cos, sin, pi
from mathutils import Vector as V
from stage import Batch
from random import Random


def roof(name, collection, x, y, z, a, b, height, peak=False, detail=2):
    """a,b are half extents. z locates the base of the tile course."""
    rng = Random("roof" + name)
    r = 0 if peak else a - 0.31 * b
    cut = 1 if peak else 0.36
    sweep = min(0.78, b * 0.192)
    tile = Batch(False)
    wood = Batch()
    trim = Batch(False)

    def slope(u):
        return height * (0.385 * u + 0.615 * u**2.25)

    def ridge(x0, x1, y0, y1, h):
        return [
            (x0 + (x1 - x0) * i / 10, y0 + (y1 - y0) * i / 10, h) for i in range(11)
        ]

    def surface(side, t, u):
        # The break at 'cut' separates the short hip from the raised gable wall.
        v = min(1, u / cut)
        if side % 2 == 0:
            i = (a - (a - r) * v) * t
            j = -b * (1 - u)
            up = (max(0, (abs(t) - 0.48) / 0.52)) ** 2.6
        else:
            i = a - (a - r) * v
            j = b * (1 - u) * t
            up = (max(0, (abs(t) - 0.42) / 0.58)) ** 2.4
        if side >= 2:
            i, j = -i, -j
        return V((x + i, y + j, z + slope(u) + sweep * up * (1 - min(1, u / cut)) ** 2))

    for side in range(4):
        length = b if side % 2 else a
        stop = cut if side % 2 else 1
        count = max(10, 2 * round(length / (0.224 if detail > 0 else 0.29)))
        outward = V([(0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0)][side])
        along = V((-outward.y, outward.x, 0))
        rows = ceil((b if side % 2 == 0 else max(0.6, a - r)) * stop / 0.325) + 2
        if side % 2:
            rows = max(5, round((a - r) / 0.29))
        if detail == 0:
            rows = max(4, rows // 2)
        us = [stop * j / rows for j in range(rows + 1)]
        if side % 2 == 0 and cut < 1 and all(abs(u - cut) > 0.01 for u in us):
            us = sorted(us + [cut])

        def at(t, u):
            return surface(side, t, u)

        for k in range(count):
            t = 2 * k / count - 1
            dt = 2 / count
            start = at(t, 0)
            end = at(t + dt, 0)
            # Deep fascia board, gilded lip, painted rafter tails.
            vec = V((0, 0, 1))
            wood.beam(start - vec * 0.18, end - vec * 0.18, 0.148, "ink", 0.31)
            wood.beam(
                start - vec * 0.263 + outward * 0.084,
                end - vec * 0.263 + outward * 0.084,
                0.022,
                "gold",
                0.031,
            )
            wood.beam(
                start - vec * 0.073 + outward * 0.07,
                end - vec * 0.073 + outward * 0.07,
                0.035,
                "rust",
                0.067,
            )
            if k % 2 == 0 or detail == 2:
                c = at(t + 0.5 * dt, 0)
                wood.beam(
                    c - vec * 0.306 - outward * 0.085,
                    at(t + 0.5 * dt, min(stop * 0.92, 0.45)) - vec * 0.16,
                    0.119,
                    "red",
                    0.149,
                )
                wood.beam(
                    c - vec * 0.31 - outward * 0.078,
                    c - vec * 0.31 - outward * 0.05,
                    0.106,
                    "gold",
                    0.101,
                )
            # Board under the tiles and repetitive scooped channels.
            for j, (u, v) in enumerate(zip(us, us[1:])):
                p0, p1, p2, p3 = at(t, u), at(t + dt, u), at(t + dt, v), at(t, v)
                sh = rng.choice(["tile1", "tile2", "tile3", "tile4", "tile5"])
                if detail:
                    middle0 = (p0 + p1) * 0.5 - vec * 0.026
                    middle1 = (p3 + p2) * 0.5 - vec * 0.026
                    for a1, b1, c1, d1 in [
                        (p0, middle0, middle1, p3),
                        (middle0, p1, p2, middle1),
                    ]:
                        tile.quad([a1, b1, c1 - vec * 0.016, d1 - vec * 0.016], sh)
                        tile.quad(
                            [a1 - vec * 0.019, b1 - vec * 0.019, b1, a1], "tileunder"
                        )
                else:
                    tile.quad([p0, p1, p2, p3], sh)
                tile.quad(
                    [
                        p0 - vec * 0.09,
                        p3 - vec * 0.09,
                        p2 - vec * 0.09,
                        p1 - vec * 0.09,
                    ],
                    "wood",
                )
            # Each convex cap follows the roof. The flared circular cap projects past the eave.
            if k != 0:
                centers = [at(t, u) for u in us]
                centers[0] += outward * 0.087
                loops = []
                for j, c in enumerate(centers):
                    radius = min(
                        0.064, (at(t + dt, us[j]) - at(t, us[j])).length * 0.365
                    )
                    if not detail:
                        radius *= 0.84
                    if j == 0:
                        radius *= 1.10
                    loops.append(
                        [
                            c
                            + along * (cos(w * pi / 5) * radius)
                            + vec * (sin(w * pi / 5) * radius * 1.05 - 0.01)
                            for w in range(6)
                        ]
                    )
                # Normal order: high center, ending at negative along.
                tile.rings(
                    loops,
                    rng.choice(["tile0", "tile1", "tile2", "tile4"]),
                    False,
                    False,
                    True,
                )
                c = centers[0]
                trim.tube(
                    [c - outward * 0.027, c + outward * 0.032], 0.077, "tile1", 10
                )
                if detail == 2:
                    trim.tube(
                        [c + outward * 0.032, c + outward * 0.043], 0.053, "rim", 10
                    )
                    trim.tube(
                        [c + outward * 0.044, c + outward * 0.054], 0.033, "tile2", 8
                    )
        # ridge tiles on hip joints
        pts = [at(-1, cut * i / 13) for i in range(14)]
        trim.tube([c + V((0, 0, 0.11)) for c in pts], 0.147, "ridge", 10)
        trim.tube([c + V((0, 0, 0.228)) for c in pts], 0.061, "tile2", 8)
        if detail:
            for i in range(1, 4 if detail == 2 else 2):
                c = pts[i * 2]
                trim.lathe(
                    *c,
                    [
                        (0.18, 0.075),
                        (0.26, 0.077),
                        (0.31, 0.036),
                        (0.38, 0.064),
                        (0.42, 0.021),
                    ],
                    "tile2",
                    7
                )
        # Outer corner beam
        p = pts[0]
        j = pts[2]
        wood.beam(p - V((0, 0, 0.155)), j - V((0, 0, 0.12)), 0.22, "rust", 0.25)
        trim.tube(
            [
                j + V((0, 0, 0.15)),
                p + V((0, 0, 0.14)),
                p + (p - j).normalized() * 0.112 + V((0, 0, 0.306)),
            ],
            [0.125, 0.156, 0.04],
            "ridge",
        )
    if peak:
        trim.lathe(
            x,
            y,
            z + height,
            [
                (0, 0.245),
                (0.13, 0.25),
                (0.18, 0.154),
                (0.32, 0.11),
                (0.41, 0.071),
                (0.47, 0.105),
                (0.55, 0.015),
            ],
            "ridge",
            16,
        )
        trim.lathe(
            x,
            y,
            z + height + 0.44,
            [(0, 0.06), (0.06, 0.128), (0.167, 0.16), (0.25, 0.131), (0.36, 0.02)],
            "gold",
            16,
        )
    else:
        # The end gable has an inset plaster field and layered verge boards.
        for s in (-1, 1):
            X = x + r * s
            for side in (0, 2):
                w = s * (1 if side == 0 else -1)
                pts = [surface(side, w, cut + (1 - cut) * j / 13) for j in range(14)]
                for p, q in zip(pts, pts[1:]):
                    trim.quad(
                        [
                            (X - 0.075 * s, p.y, z + slope(cut) - 0.05),
                            (X - 0.075 * s, q.y, z + slope(cut) - 0.05),
                            (X - 0.075 * s, q.y, q.z),
                            (X - 0.075 * s, p.y, p.z),
                        ],
                        "plaster",
                    )
                    wood.beam(
                        p + V((0.026 * s, 0, -0.149)),
                        q + V((0.026 * s, 0, -0.149)),
                        0.142,
                        "rust",
                        0.22,
                    )
                trim.tube([p + V((s * 0.038, 0, 0.063)) for p in pts], 0.128, "tile2")
                trim.tube(
                    [p + V((s * 0.077, 0, 0.178)) for p in pts], 0.041, "ridge", 6
                )
            span = b * (1 - cut)
            wood.beam((X, y, z + slope(cut)), (X, y, z + height - 0.036), 0.144, "rust")
            wood.box(X, y, z + slope(cut) + 0.17, 0.146, span * 2, 0.176, "ink")
            if detail:
                for f in (0.28, 0.53):
                    for j in [-1, 1]:
                        Y = y + span * j * f
                        wood.beam(
                            (X, Y, z + slope(cut) + 0.1),
                            (X, Y, z + slope(1 - f * (1 - cut)) - 0.12),
                            0.072,
                            "green",
                        )
            # Ridge ends, raised and curled back toward the roof.
            h = z + height
            trim.tube(
                [
                    (X - 0.28 * s, y, h + 0.17),
                    (X + 0.065 * s, y, h + 0.23),
                    (X + 0.186 * s, y, h + 0.478),
                    (X + 0.175 * s, y, h + 0.613),
                    (X + 0.08 * s, y, h + 0.682),
                ],
                [0.134, 0.208, 0.133, 0.084, 0.023],
                "ridge",
                10,
            )
            trim.tube(
                [
                    (X - 0.196 * s, y, h + 0.16),
                    (X - 0.25 * s, y, h + 0.361),
                    (X - 0.166 * s, y, h + 0.417),
                    (X - 0.069 * s, y, h + 0.316),
                ],
                [0.088, 0.056, 0.055, 0.035],
                "tile2",
                7,
            )
        wood.box(x, y, z + height + 0.061, 2 * r + 0.12, 0.295, 0.224, "ridge")
        trim.tube(
            [(x - r, y, z + height + 0.183), (x + r, y, z + height + 0.183)],
            0.083,
            "tile3",
        )
    tile.object(name + " · pan & cover tiles", collection)
    wood.object(name + " · eave and gable", collection)
    trim.object(name + " · ridge and discs", collection)
