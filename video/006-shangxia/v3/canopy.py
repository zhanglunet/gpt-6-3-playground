"""Procedural, instanced crowns. Local reference height is about ten metres."""

import bpy as b
from math import sin, cos, pi
from random import Random
from mathutils import Vector as V
from stage import Batch, Nodes, group, matname, rgb

U = V((0, 0, 1))


def xy(t):
    return V((cos(t), sin(t), 0))


def foliage():
    for family, palette in {
        "canopy": ["43552b", "587330", "78823b", "939d3b"],
        "willow": ["576524", "76842e", "8e9a39", "a8b54b"],
        "pine": ["304423", "3d5a2b", "536831", "6a7538"],
        "blossom": ["85504c", "d99292", "f1beba", "fff1da"],
        "brush": ["435527", "566a21", "7a7d26", "999749"],
        "field": ["697130", "9d9547", "a09856", "b4a468"],
        "copperleaf": ["675327", "964022", "b46428", "c29840"],
    }.items():
        for i, color in enumerate(palette):
            m = matname(family + str(i))
            m.diffuse_color = rgb(color)
            sh = Nodes(m)
            n = sh.node
            l = sh.link
            # Thin leaves transfer a fraction of incident light to the reverse side.
            diffuse = n("BsdfDiffuse", -370, 470)
            diffuse.inputs[0].default_value = rgb(color)
            trans = n("BsdfTranslucent", -370, 290)
            trans.inputs[0].default_value = rgb(color)
            mix = n("MixShader", -115, 390)
            mix.inputs[0].default_value = 0.29 if family != "pine" else 0.18
            l(diffuse.outputs[0], mix.inputs[1])
            l(trans.outputs[0], mix.inputs[2])
            out = sh.haze(
                mix.outputs[0], 710, -130, (4, 212), 0.59, (0.39, 0.48, 0.56, 1)
            )
            l(out, n("OutputMaterial", 1080, 110).inputs[0])


def template(kind, seed, far=False):
    """Build connected limbs, branchlets and leaf blades without billboard textures."""
    random = Random(875 + seed)
    R = random.uniform
    trunk = Batch()
    sprays = Batch(False)
    is_willow = kind == "willow"
    swings = []
    is_pine = kind == "pine"

    def jitter(r, h):
        return V((R(-r, r), R(-r, r), R(-h, h)))

    def leaf(p, along, across, mat):
        k = len(sprays.verts)
        tip = p + along
        center = p + along * 0.47
        sprays.verts.extend([p, center + across, tip, center - across])
        sprays.face((k, k + 1, k + 2, k + 3), mat)

    def tuft(p, r, branch, up, shade):
        N = 22 if far else 36
        if is_pine:
            N += 10
        tone = kind + str(shade)
        for j in range(N):
            angle = R(0, 2 * pi)
            forward = xy(angle)
            d = R(0, 1) ** 0.51
            tip = (
                p
                + forward * (r * d)
                + U * r * (R(-0.53, 0.51) + (0.41 - d * 0.5 if is_pine else 0))
            )
            mat = tone if j % 3 != 1 else kind + str(random.randint(0, 3))
            if is_pine:
                # Small overlapping sprays of pine needles
                out = forward * R(0.095, 0.27) + U * R(0.081, 0.25)
                width = xy(angle + 1.58) * R(0.042, 0.115)
            else:
                out = forward * R(0.115, 0.30) + U * R(-0.156, 0.132)
                width = xy(angle + 1.58) * R(0.055, 0.11) + U * R(-0.05, 0.05)
            if far:
                out *= 1.64
                width *= 1.54
            leaf(tip, out, width, mat)

    def stem(origin, end, r0, r1, n, bow, mat="bark", segs=7):
        pts = [origin]
        for i in range(1, n):
            q = i / n
            pts.append(
                origin.lerp(end, q)
                + sin(pi * q) * bow
                + jitter((end - origin).length * 0.024, (end - origin).length * 0.013)
            )
        pts.append(end)
        trunk.tube(
            pts,
            [r0 + (r1 - r0) * (j / n) ** 0.89 for j in range(n + 1)],
            mat,
            segs,
            smooth=True,
            ends=False,
        )
        return pts

    def curtain(p, heading):
        # Uneven, wind-swept willow whips with paired lanceolate leaves.
        for k in range(5):
            direction = xy(heading + R(-1.8, 1.8))
            length = R(1.15, 4.56)
            drift = direction * R(0.24, 0.71)

            def arc(t):
                return (
                    p
                    + drift * (t**0.44)
                    + V((0.21 * sin(3 * t), 0.20 * t, -length * t**1.31))
                )

            pts = [arc(i / 7) for i in range(8)]
            start = len(sprays.verts)
            sprays.tube(pts, 0.0095, "twig", 3, False, False)
            phase = R(0, 2 * pi)
            tone = random.choice(["willow1", "willow2", "willow3"])
            for j in range(int(18 * length)):
                u = (j + R(0, 0.75)) / (18 * length)
                a = phase + 2.39 * j
                p0 = arc(u)
                leaf(
                    p0,
                    xy(a) * R(0.078, 0.194) - U * R(0.073, 0.266),
                    xy(a + 1.57) * R(0.019, 0.049),
                    tone if j % 3 else "willow0",
                )
            swings.append((start, len(sprays.verts), tuple(p), length, phase))

    # Flared root base and leaning heartwood.
    lean = xy(R(0, 6.28)) * R(0.36, 1.36)
    base = V((0, 0, -0.21))
    spine_end = lean + U * (8.68 if is_pine else 7.82)
    spine = stem(
        base,
        spine_end,
        0.295 if not is_willow else 0.42,
        0.053,
        11,
        xy(R(0, 6.28)) * 0.83,
        "bark",
        11,
    )
    for j in range(6):
        A = xy(2 * pi * j / 6)
        stem(
            spine[1], A * R(0.81, 1.32) - U * 0.16, 0.18, 0.038, 3, A * 0.103, "bark", 6
        )
    count = 13 if is_pine else 10
    phase = R(0, 6.28)
    for i in range(count):
        q = i / (count - 1)
        a = phase + 2.39996 * i + R(-0.28, 0.28)
        origin = spine[int(3 + q * 8)]
        horizontal = (3.69 - q * 1.6) if not is_pine else (3.56 - q * 2.11)
        dz = 1.05 if is_pine else 2.8 - 0.99 * q
        if is_willow:
            dz += 0.39
        end = origin + xy(a) * R(0.68, 1.24) * horizontal + U * (dz + R(-0.44, 0.6))
        curve = jitter(0.65, 0.21) - U * (0.47 if is_pine else 0.14)
        branch = stem(origin, end, 0.149 * (1 - q * 0.54), 0.028, 6, curve)
        for g in range(6):
            c = branch[2 + round(g / 5 * 4)]
            phi = a + (-1 if g % 2 == 0 else 1) * R(0.29, 1.72)
            d = (
                c
                + xy(phi) * (R(0.61, 1.62) * (0.72 if is_pine else 1.0))
                + U * R(0.32, 0.71 if is_pine else 1.44)
            )
            shoots = stem(c, d, 0.041, 0.011, 3, jitter(0.16, 0.213), "twig", 5)
            for v in range(5):
                f = shoots[1 + v // 2]
                theta = phi + 2.39 * v + R(-0.46, 0.37)
                tip = (
                    f
                    + xy(theta) * R(0.39, 0.87)
                    + U * R(0.19, 0.46 if is_pine else 0.76)
                )
                stem(f, tip, 0.014, 0.006, 2, jitter(0.065, 0.068), "twig", 4)
                tint = random.randint(0, 3)
                if is_willow:
                    if (tip - spine_end).xy.length > 1.75 and random.random() < 0.49:
                        curtain(tip, theta)
                    tuft(tip, 0.384, None, None, tint)
                else:
                    for count2 in range(2 if far else 3):
                        tuft(
                            tip + jitter(0.31, 0.10 if is_pine else 0.27),
                            R(0.262, 0.543),
                            None,
                            None,
                            tint,
                        )
    name = kind + " • " + str(seed)
    crown = sprays.object(name + " / leaves", None)
    if is_willow:
        # Only the flexible ends move. The same field is applied to whips and their blades.
        import numpy as np

        crown.shape_key_add(name="Rest")
        base = np.array(sprays.verts, dtype="f")
        for k in range(2):
            key = crown.shape_key_add(name="Wind " + str(k + 1), from_mix=False)
            key.slider_min = -1
            new = base.copy()
            for lo, hi, root, length, phase in swings:
                u = np.clip((root[2] - base[lo:hi, 2]) / length, 0, 1)
                angle = (
                    root[0] * 0.54
                    + root[1] * 0.25
                    + phase * 0.23
                    + k * pi / 2
                    - u * 0.82
                )
                amount = length * 0.049 * u**1.65 * np.sin(angle)
                new[lo:hi, 0] += amount
                new[lo:hi, 1] += 0.316 * amount
                new[lo:hi, 2] += 0.061 * amount
            key.data.foreach_set("co", new.ravel())
            for f in range(-15, 261, 6):
                key.value = 0.67 * sin(f * 0.055 + k * pi / 2) + 0.23 * sin(
                    f * 0.094 + k
                )
                key.keyframe_insert(data_path="value", frame=f)
    return [trunk.object(name + " / bark", None), crown]


def place(objs, name, collection, x, y, z, scale, rot):
    for j, obj in enumerate(objs):
        o = b.data.objects.new(name + " / " + str(j), obj.data)
        o.location = (x, y, z)
        o.rotation_euler[2] = rot
        o.scale = scale
        group(collection).objects.link(o)


def grove(ground):
    foliage()
    rand = Random(712641)
    R = rand.uniform
    trees = {}

    def tree(x, y, h, kind="canopy", variant=0, far=False, aspect=1):
        key = (kind, variant, far)
        if key not in trees:
            trees[key] = template(kind, len(trees) * 39 + 12, far)
        size = h / 10.5
        width = size * aspect * R(0.81, 1.055)
        place(
            trees[key],
            kind,
            "06 • 岸树 / Trees" if not far else "07 • 林坡 / Grove",
            x,
            y,
            ground(x, y) - 0.04,
            (width, width * R(0.84, 1.09), size),
            R(-pi, pi),
        )

    # Frame the main hall, leave a sight line to the rear garden.
    for x, y, h, kind in [
        (-18, 2.85, 13, "willow"),
        (29.38, 4.11, 11.2, "willow"),
        (-37, 2.9, 10.2, "canopy"),
        (-11.73, 2.41, 6.28, "blossom"),
        (15.1, 2.67, 5.48, "blossom"),
        (-31, 5.42, 3.94, "blossom"),
        (12.66, 7.68, 13.24, "pine"),
        (-17.3, 12.71, 14.4, "pine"),
        (-21.74, 7.46, 18, "canopy"),
        (21.5, 7.92, 16.06, "canopy"),
        (-36, 11, 14, "canopy"),
        (41.77, 6.7, 19, "canopy"),
        (-28, 10, 9, "pine"),
        (24.6, 11.6, 11.5, "pine"),
        (32.7, 8.9, 7, "blossom"),
        (-7.4, 12.2, 4.2, "blossom"),
    ]:
        tree(
            x,
            y,
            h,
            kind,
            aspect=(1.11 if x > 0 else 0.88) if kind == "willow" else 0.96,
        )
    # Cover the left cove as the lens opens out at the start.
    plant_state = rand.getstate()
    for X, Y, height in [
        (-46, 1, 10),
        (-51, -7, 13),
        (-55, -8, 14),
        (-57, 4, 13),
        (-47, 7, 9),
        (-53, 13, 17),
    ]:
        tree(X, Y, height, "canopy" if Y < 8 else "pine")
    rand.setstate(plant_state)
    for i in range(72):
        x = R(-65, 53)
        y = R(13, 60)
        if -4 < x < 13 and y < 35:
            continue
        tree(
            x,
            y,
            R(6, 14.5),
            rand.choice(["pine", "canopy", "canopy"]),
            far=True,
            aspect=0.85,
        )
    # Undulating ribbons of scrub keep the earth mounds from reading as bare planes.
    for i in range(197):
        x = R(-56, 54)
        y = R(9, 38)
        if abs(x) < 8 and y < 20:
            continue
        tree(x, y, R(1.27, 4.85), "brush", far=True, aspect=1.4)
    for i in range(120):
        x = R(-82, 67)
        y = R(31, 63)
        tree(x, y, R(3, 11), "canopy" if i % 2 else "pine", far=True, aspect=1.51)
    for i in range(98):
        x = R(-55, 52)
        y = R(1.62, 20.74)
        if abs(x) < 8:
            continue
        if ground(x, y) < 0.37:
            continue
        tree(x, y, R(0.78, 3.76), "brush", far=True, aspect=1.5)
    for x in [
        -46,
        -43,
        -40,
        -37,
        -35,
        -31,
        -28,
        -25,
        -20,
        -15,
        12,
        18,
        19,
        25,
        27,
        39,
        41,
    ]:
        for j in range(3):
            X = x + R(-2, 2)
            y = R(1.7, 4.03)
            if ground(X, y) > 0.26:
                tree(X, y, R(0.81, 1.59), "brush", far=True, aspect=1.64)
