"""Shangxia Tianguang. Local axes X along shoreline, +Y inland, Z up."""

import bpy as b, math, random, os
from math import sin, cos, pi, exp
from mathutils import Vector
from pathlib import Path

root = Path(__file__).resolve().parent
b.ops.wm.read_factory_settings(use_empty=True)
s = b.context.scene
random.seed(1744)
R = random.uniform


def rgb(h):
    return tuple((n / 255) ** 2.2 for n in bytes.fromhex(h))


def shader(name):
    m = b.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()

    def node(k, x, y):
        n = t.nodes.new("ShaderNode" + k)
        n.location = (x, y)
        return n

    return m, node, t.links.new, node("OutputMaterial", 650, 0)


# Use painted face lighting, atmospheric perspective, actual reflected rays on water.
m, n, l, o = shader("Mineral colours")
a = n("VertexColor", -480, 40)
a.layer_name = "wash"
e = n("Emission", 250, 0)
# Luminous hazy horizon, use distance inland, including for secondary rays.
geo = n("NewGeometry", -1150, -260)
depth = n("SeparateXYZ", -890, -260)
l(geo.outputs["Position"], depth.inputs[0])
mist = n("MapRange", -620, -240)
mist.inputs[1].default_value = -4
mist.inputs[2].default_value = 66
mist.inputs[4].default_value = 0.87
l(depth.outputs["Y"], mist.inputs[0])
fade = n("MixRGB", -110, 0)
fade.inputs[2].default_value = (*rgb("e1dbbf"), 1)
l(mist.outputs[0], fade.inputs[0])
l(a.outputs[0], fade.inputs[1])
l(fade.outputs[0], e.inputs[0])
l(e.outputs[0], o.inputs[0])
V = []
F = []
C = []


def face(ids, h, f=1):
    F.append(ids)
    C.append((*[i * f for i in rgb(h)], 1))


def mesh(name, material):
    d = b.data.meshes.new(name)
    d.from_pydata(V, [], F)
    d.materials.append(material)
    if C:
        import numpy as np

        t = d.color_attributes.new(name="wash", type="FLOAT_COLOR", domain="CORNER")
        t.data.foreach_set(
            "color",
            np.repeat(np.array(C, dtype="f"), [len(k) for k in F], axis=0).ravel(),
        )
    obj = b.data.objects.new(name, d)
    s.collection.objects.link(obj)
    V.clear()
    F.clear()
    C.clear()
    return obj


def beam(p, q, w, h, d=None, N=4):
    p, q = Vector(p), Vector(q)
    u = (q - p).normalized()
    x = u.cross(
        Vector((0, 0, 1)) if abs(u.z) < 0.99 else Vector((1, 0, 0))
    ).normalized()
    y = u.cross(x)
    k = len(V)
    for a in [p, q]:
        for i in range(N):
            t = (2 * i + 1) * pi / N
            V.append(
                a
                + (x * w * cos(t) + y * (d or w) * sin(t)) * (0.7071 if N == 4 else 0.5)
            )
    for i in range(N):
        j = (i + 1) % N
        v = x * cos(2 * pi * j / N) + y * sin(2 * pi * j / N)
        face(
            [k + i, k + j, k + j + N, k + i + N], h, 0.44 + 0.79 * max(0, v.dot(light))
        )
    face(list(range(k, k + N))[::-1], h, 0.6)
    face(list(range(k + N, k + 2 * N)), h, 1.04)


light = Vector((-0.55, -0.36, 0.76))


def slab(x, y, z, w, d, t, h):
    beam((x - w / 2, y, z), (x + w / 2, y, z), d, h, t)


stone = "d8c9aa"
white = "fff2d7"
red = "ad3c20"
jade = "286357"
gold = "efae44"
ink = "28373b"


def roof(x, y, z, A, B, H, peak=False):
    # layered concave slopes with upswept eaves and raised tile seams
    r = 0 if peak else A - B * 0.57
    for side in range(4):

        def point(t, v):
            w = B if side % 2 else A
            u = w * (1 - v) * t + (0 if side % 2 else r * v * t)
            j = (B if side % 2 == 0 else A) * (1 - v) + (r * v if side % 2 else 0)
            return (
                x + [u, j, -u, -j][side],
                y + [-j, u, j, -u][side],
                z + H * (0.49 * v + 0.51 * v * v) + 0.68 * abs(t) ** 5 * (1 - v) ** 2,
            )

        count = round((B if side % 2 else A) * 12)
        for i in range(count):
            t = i * 2 / count - 1
            h = random.choice(["465457", "546162", "45565b", "627070"])
            for j in range(6):
                v = j / 6
                p = point(t, v)
                q = point(t, v + 1 / 6)
                k = len(V)
                V.extend(
                    [p, point(t + 2 / count, v), point(t + 2 / count, v + 1 / 6), q]
                )
                face(range(k, k + 4), h, [1.12, 0.6, 0.85, 1.28][side] * (1 - j * 0.03))
                if i == 0 or i % 2 == 0:
                    beam(
                        p,
                        q,
                        0.135 if i == 0 else 0.041,
                        "abb29c" if i == 0 else "82918b",
                    )
            p = point(t, 0)
            q = point(t + 2 / count, 0)
            beam(p, q, 0.15, ink)
            beam((*p[:2], p[2] - 0.105), (*q[:2], q[2] - 0.105), 0.066, gold)
    if r:
        beam((x - r - 0.15, y, z + H), (x + r + 0.15, y, z + H), 0.24, "a3a693")
        for i in [-1, 1]:
            beam(
                (x + i * r, y, z + H), (x + i * (r + 0.26), y, z + H + 0.32), 0.16, ink
            )
    else:
        beam((x, y, z + H), (x, y, z + H + 0.55), 0.23, gold, N=8)


def rail(a, c, z, h):
    if a == c:
        return
    a = Vector((*a, z))
    c = Vector((*c, z))
    U = Vector((0, 0, 1))
    num = max(1, math.ceil((a - c).length / 1.75))
    for t in [0.12, 0.61, 0.85]:
        beam(a + t * U, c + t * U, 0.092, h)
    for i in range(num + 1):
        p = a.lerp(c, i / num)
        beam(p, p + U, 0.138, h)
        beam(p + U, p + U * 1.09, 0.18, gold if h == red else white)
        if i < num:
            for j in range(1, 6):
                q = a.lerp(c, (i + j / 6) / num)
                beam(q + 0.12 * U, q + 0.61 * U, 0.045, h)


def hall(x, y, z, w, d, high):
    slab(x, y, z, w, d, 0.34, stone)
    for i in [-1, 1]:
        for j in range(7):
            X = x + (j - 3) * (w - 1) / 6
            Y = y + i * (d / 2 - 0.45)
            beam((X, Y, z), (X, Y, z + high), 0.26, jade, N=8)
            for h, t in [(0, stone), (high - 0.5, red), (high - 0.26, gold)]:
                slab(X, Y, z + h + 0.14, 0.41, 0.41, 0.22, t)
        for j in range(1, 4):
            X = x + i * (w / 2 - 0.5)
            Y = y + (j - 2) * (d - 0.9) / 4
            beam((X, Y, z), (X, Y, z + high), 0.24, jade)
        for h, t in [(0, jade), (-0.25, red), (-0.37, gold)]:
            slab(
                x,
                y + i * (d / 2 - 0.45),
                z + high + h,
                w + 0.2,
                0.36,
                0.24 if h == 0 else 0.105,
                t,
            )
            slab(x + i * (w / 2 - 0.5), y, z + high + h, 0.36, d, 0.22, t)
    for j in range(21):
        X = x + (j - 10) * (w - 3) / 21
        Y = y - d / 2 + 1.65
        slab(
            X,
            Y,
            z + high * 0.47,
            (w - 3) / 21,
            0.1,
            high * 0.9,
            "e1b679" if j % 5 else "624034",
        )
        slab(X, Y - 0.1, z + high * 0.47, 0.066, 0.1, high * 0.94, jade)
        slab(X, Y - 0.1, z + 0.54, (w - 3) / 21, 0.1, 0.8, "683928")
    for i in range(9):
        slab(x, Y - 0.16, z + 1 + i * 0.27, w - 3, 0.05, 0.045, jade)
    for i in [-1, 1]:
        slab(x + i * (w - 3) / 2, y, z + high * 0.46, 0.14, d - 3, high * 0.9, "785442")
    if z > 2:
        roof(x, y, z + high + 0.18, w / 2 + 0.69, d / 2 + 0.6, 2.05)


hall(0, 2, 1.22, 15, 10, 4.05)
slab(0, 2, 5.7, 15.9, 10.75, 0.42, white)
for i in [-1, 1]:
    rail((-7.8, 2 + i * 5.2), (7.8, 2 + i * 5.2), 5.87, white)
    rail((7.8 * i, -3.2), (7.8 * i, 7.2), 5.87, white)
hall(0, 2, 5.94, 10.6, 6.6, 3.23)
# Ornamental cross braces and gilded bosses below the top and lower beams.
for z, w, d in [(4.89, 15, 10), (8.8, 10.6, 6.6)]:
    y = 2 - d / 2 + 0.45
    for j in range(6):
        x = (j - 2.5) * (w - 1) / 6
        for side in (-1, 1):
            X = x + side * (w - 1) / 12
            beam((X, y, z - 0.58), (X - side * 0.57, y, z), 0.104, red)
            beam((X, y - 0.08, z - 0.42), (X - side * 0.39, y - 0.08, z), 0.038, gold)
            for k in range(3):
                slab(
                    X,
                    y - 0.13,
                    z + 0.1 + k * 0.1,
                    0.42 + 0.19 * k,
                    0.58,
                    0.078,
                    [jade, gold, jade][k],
                )
        for k in range(-2, 3):
            slab(x + 0.174 * k, y - 0.20, z + 0.16, 0.095, 0.065, 0.094, gold)
mesh("01 • Lakeside hall", m)
for i in range(9):
    slab(0, -4.3 - i * 0.43, 1.05 - i * 0.144, 3.1, 0.48, 0.2, stone)
for i in [-1, 1]:
    beam((i * 1.62, -4, 1.3), (i * 1.62, -8, 0), 0.28, stone)
    rail((i * 1.8, -4), (i * 8, -4), 1.2, red)
slab(0, -3.5, 1.01, 16, 1.3, 0.37, stone)
for x in range(-8, 9, 2):
    beam((x, -3.8, -0.5), (x, -3.8, 1), 0.26, "766455")
for sign, path in [
    (
        -1,
        [
            (8, -3.4),
            (12, -3.4),
            (15, -6),
            (19, -3.5),
            (22, -6),
            (27, -6),
            (31, -6),
            (35, -6),
            (39, -11),
            (45, -11),
            (50, -16),
        ],
    ),
    (
        1,
        [
            (8, -3.4),
            (11, -3.4),
            (15, -10),
            (21, -10),
            (26, -7),
            (31, -7),
            (36, 2),
            (36, 7),
        ],
    ),
]:
    for (x, y), (X, Y) in zip(path, path[1:]):
        x *= sign
        X *= sign
        D = math.hypot(X - x, Y - y)
        a = (Y - y) / D * 0.85
        c = (x - X) / D * 0.85
        beam((x, y, 1.03), (X, Y, 1.03), 1.87, stone, 0.32)
        slab(x, y, 1.03, 1.76, 1.76, 0.32, stone)
        if x != sign * 8:
            for side in [-1, 1]:
                rail(
                    (x + side * prev[0], y + side * prev[1]),
                    (x + side * a, y + side * c),
                    1.2,
                    red,
                )
        prev = (a, c)
        for i in [-1, 1]:
            rail((x + i * a, y + i * c), (X + i * a, Y + i * c), 1.2, red)
            for j in range(math.ceil(D / 2.5)):
                t = j / math.ceil(D / 2.5)
                p = x + (X - x) * t + i * a * 0.82
                q = y + (Y - y) * t + i * c * 0.82
                beam((p, q, -0.3), (p, q, 1), 0.21, "927d66")
    x, y = (-27, -6) if sign < 0 else (21, -10)
    w = 3.55 if sign < 0 else 2.17
    slab(x, y, 1.11, 2 * w, 4.4, 0.27, stone)
    for i in [-1, 1]:
        rail((x - w, y + i * 2), (x + w, y + i * 2), 1.23, red)
        for j in range(4):
            X = x + (j / 1.5 - 1) * (w - 0.28)
            Y = y + 1.76 * i
            beam((X, Y, -0.3), (X, Y, 1.14), 0.23, "74685b")
            beam((X, Y, 1.17), (X, Y, 4.56), 0.19, red, N=8)
            slab(X, Y, 4.13, 0.43, 0.43, 0.25, gold)
        slab(x, Y, 4.4, 2 * w + 0.5, 0.35, 0.28, jade)
    roof(x, y, 4.65, w + 0.57, 2.72, 2.15, sign > 0)
mesh("02 • Galleries and bridges", m)


def rock(x, y, z, w, d, t, h, N=10):
    k = len(V)
    for j in range(6):
        lat = pi * (j / 5 - 0.5)
        for i in range(N):
            a = 2 * pi * i / N
            f = R(0.84, 1.16) * cos(lat)
            V.append(
                (
                    x + w * cos(a) * f,
                    y + d * sin(a) * f,
                    z + t * sin(lat) * (1 if j in (0, 5) else R(0.91, 1.07)),
                )
            )
            if j:
                u = k + (j - 1) * N + i
                v = k + (j - 1) * N + (i + 1) % N
                face(
                    [u, v, v + N, u + N],
                    h,
                    R(0.89, 1.09) * (0.12 + 0.203 * j - 0.28 * cos(a)),
                )


slab(0, 34, 0.22, 142, 62, 1.3, "aaa367")
for i in range(185):
    x = R(-65, 65)
    rock(
        x,
        R(2.3, 3.7),
        0.35,
        R(0.5, 2),
        1.4,
        R(0.49, 1.45),
        random.choice(["737967", "a3a281", "969272"]),
    )
for row in range(3):
    for i in range(18):
        x = i * 15 - 130
        y = 40 + row * 34 + R(-9, 9)
        h = (0.6 + 0.4 * abs(sin(x / 32 + row))) * R(15, 26) + row * 6
        rock(x, y, -3, 22, 24, h, ["84977b", "a3b3a0", "cad0ba"][row], 24)


def tree(x, y, h):
    c = random.choice(["4d714f", "587347", "355e50", "909647", "617746", "b67b43"])
    p = (x, y, 0)
    a = R(-1, 1)
    for j in range(1, 6):
        q = (x + j * a * 0.32, y, h * j * 0.18)
        beam(p, q, h * (0.041 - 0.005 * j), "564638", N=6)
        p = q
        if j < 2:
            continue
        for u in range(3):
            r = R(0.12, 0.32) * h * (1.4 - j * 0.14)
            t = u * 2.094 + j * 1.4
            X = q[0] + r * cos(t)
            Y = y + r * sin(t)
            Z = q[2] + h * 0.1
            beam(q, (X, Y, Z), h * 0.012, "564638")
            # Tufts along each secondary branch. Triangles are clusters of leaves.
            for g in range(7):
                A = R(0, 2 * pi)
                L = R(0.032, 0.145) * h
                tip = Vector((X + cos(A) * L, Y + sin(A) * L, Z + R(-0.07, 0.08) * h))
                beam((X, Y, Z), tip, 0.046, "473124")
                size = R(0.065, 0.115) * h
                for leaf in range(35):
                    offset = Vector((R(-1, 1), R(-1, 1), R(-0.7, 0.7)))
                    p0 = tip + offset * size
                    w = R(0.125, 0.315) * size
                    k = len(V)
                    V.extend(
                        [
                            p0 + Vector((-w, 0, 0)),
                            p0 + Vector((w, R(-w, w), R(-w, w))),
                            p0 + Vector((w * 0.2, w, 1.35 * w)),
                        ]
                    )
                    face([k, k + 1, k + 2], c, R(0.45, 1.37) * (0.79 + offset.z * 0.52))


for x in (-22, -13, 11, 20, 29):
    for j in range(4):
        rock(x + j, 3.2, 1.25, 1.2, 1.1, 1.7, "a88d54")
for i in range(310):
    x = R(-60, 60)
    y = R(4, 19)
    if abs(x) > 8:
        rock(
            x,
            y,
            1,
            R(0.7, 2),
            1,
            R(0.5, 1.6),
            random.choice(["6e8641", "909249", "4e6c47"]),
            7,
        )
for i in range(77):
    x = R(-60, 60)
    y = R(5, 28)
    if abs(x) < 43 and (abs(x) > 9 or y > 14):
        tree(x, y, R(6, 16))
for x, y in [(-11, 4), (12, 5), (-17, 7), (27, 4), (-32, 4)]:
    tree(x, y, 12)
mesh("03 • Autumn grove", m)
# Bake sunlight visibility at polygon centers. This keeps distant foliage stable.
from mathutils.bvhtree import BVHTree
import numpy as np


def bake(obj):
    d = obj.data
    tree = BVHTree.FromPolygons(
        [v.co for v in d.vertices], [p.vertices[:] for p in d.polygons]
    )
    direction = Vector((-0.76, -0.5, 0.48)).normalized()
    colors = d.color_attributes["wash"].data
    data = np.empty(len(colors) * 4, dtype="f")
    colors.foreach_get("color", data)
    gain = []
    for poly in d.polygons:
        hit = tree.ray_cast(poly.center + direction * 0.04, direction, 28)[0]
        gain.append((0.40, 0.49, 0.57) if hit else (1.68, 1.26, 0.82))
    data.reshape(-1, 4)[:, :3] *= np.repeat(
        np.array(gain), [p.loop_total for p in d.polygons], axis=0
    )
    colors.foreach_set("color", data)


for obj in s.objects:
    bake(obj)
s.world = b.data.worlds.new("Ivory sky")
s.world.use_nodes = True
nodes = s.world.node_tree.nodes
link = s.world.node_tree.links.new
world = nodes.get("Background")
coord = nodes.new("ShaderNodeTexCoord")
sep = nodes.new("ShaderNodeSeparateXYZ")
link(coord.outputs["Normal"], sep.inputs[0])
sky = nodes.new("ShaderNodeValToRGB")
sky.color_ramp.elements[0].color = (*rgb("ffe1af"), 1)
sky.color_ramp.elements[1].color = (*rgb("6e9eab"), 1)
sky.color_ramp.elements[1].position = 0.33
link(sep.outputs[2], sky.inputs[0])
link(sky.outputs[0], world.inputs[0])
s.world.cycles_visibility.diffuse = False
s.world.cycles.sampling_method = "NONE"
water, n, l, o = shader("Celadon water")
g = n("BsdfGlossy", 40, 150)
g.inputs["Roughness"].default_value = 0
a = n("Emission", 40, -50)
a.inputs[0].default_value = (*rgb("427070"), 1)
mix = n("MixShader", 320, 0)
mix.inputs[0].default_value = 0.45
l(g.outputs[0], mix.inputs[1])
l(a.outputs[0], mix.inputs[2])
l(mix.outputs[0], o.inputs[0])
geo = n("NewGeometry", -970, 0)
v = n("VectorMath", -790, 0)
v.operation = "MULTIPLY"
v.inputs[1].default_value = (0.38, 1.78, 1)
l(geo.outputs["Position"], v.inputs[0])
noise = n("TexNoise", -590, 0)
noise.inputs["Scale"].default_value = 1.4
noise.inputs["Detail"].default_value = 2
l(v.outputs[0], noise.inputs[0])
bump = n("Bump", -266, 0)
bump.inputs["Strength"].default_value = 0.24
bump.inputs["Distance"].default_value = 0.026
l(noise.outputs[0], bump.inputs["Height"])
l(bump.outputs[0], g.inputs["Normal"])
V.extend([(-200, -200, 0), (200, -200, 0), (200, 6, 0), (-200, 6, 0)])
F.append([0, 1, 2, 3])
mesh("04 • Lake", water)
offset = n("VectorMath", -865, 245)
offset.operation = "ADD"
l(geo.outputs["Position"], offset.inputs[0])
l(offset.outputs[0], v.inputs[0])
for f in (1, 240):
    offset.inputs[1].default_value = (f * 0.0015, f * 0.003, 0)
    offset.inputs[1].keyframe_insert("default_value", frame=f)
cam = b.data.objects.new("Lake crossing", b.data.cameras.new("Lens"))
s.collection.objects.link(cam)
s.camera = cam
s.frame_start = 1
s.frame_end = 240
s.render.fps = 24
for frame in range(1, 241):
    t = (frame - 1) / 239
    t = 0.45 * t + 0.55 * t * t * (3 - 2 * t)
    cam.location = (24 - 28 * t, -54 + 19 * t, 11 - 6.8 * t)
    cam.rotation_euler = (
        (Vector((4 - 4 * t, -2, 4.25)) - cam.location)
        .to_track_quat("-Z", "Y")
        .to_euler()
    )
    cam.data.lens = 26 + 3.3 * t
    for attr in ["location", "rotation_euler"]:
        cam.keyframe_insert(attr, frame=frame)
    cam.data.keyframe_insert("lens", frame=frame)
s.frame_set(1)
s.render.engine = "CYCLES"
s.cycles.device = "CPU"
s.cycles.samples = 3
s.cycles.use_denoising = False
s.cycles.max_bounces = 2
s.cycles.diffuse_bounces = 0
s.view_settings.view_transform = "AgX"
s.view_settings.look = "AgX - Medium High Contrast"
s.view_settings.exposure = 0.48
s.render.resolution_x = 1280
s.render.resolution_y = 544
s.render.resolution_percentage = 100
s.render.image_settings.file_format = "PNG"
s.render.filepath = "//frames/"
s.render.use_persistent_data = True
s.render.image_settings.compression = 12
b.ops.wm.save_as_mainfile(filepath=str(root / "lake.blend"), compress=True)
