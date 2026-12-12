"""Helpers for metric Blender geometry, materials, lighting and animation."""

import bpy as b
import math
from math import sin, cos, pi, exp
from mathutils import Vector as V
import numpy as np
from pathlib import Path

BASE = Path(__file__).resolve().parent
ROOT = BASE / "assets"
scene = b.context.scene
materials = {}
collections = {}


def group(name):
    if name not in collections:
        coll = b.data.collections.new(name)
        scene.collection.children.link(coll)
        collections[name] = coll
    return collections[name]


def rgb(h):
    def dec(v):
        v /= 255
        return v / 12.92 if v < 0.04045 else ((v + 0.055) / 1.055) ** 2.4

    return (*[dec(a) for a in bytes.fromhex(h)], 1.0)


class Nodes:
    def __init__(self, owner):
        owner.use_nodes = True
        self.tree = owner.node_tree
        self.tree.nodes.clear()
        self.link = self.tree.links.new

    def node(self, kind, x, y, **props):
        n = self.tree.nodes.new("ShaderNode" + kind)
        n.location = (x, y)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def tex(self, path, x, y, vector, noncolor=False, projection="FLAT"):
        i = b.data.images.load(str(ROOT / path), check_existing=True)
        if noncolor:
            i.colorspace_settings.name = "Non-Color"
        n = self.node("TexImage", x, y, image=i, projection=projection)
        if projection == "BOX":
            n.projection_blend = 0.12
        self.link(vector, n.inputs[0])
        return n.outputs[0]

    def scale(self, v, factors, x, y):
        n = self.node("VectorMath", x, y, operation="MULTIPLY")
        self.link(v, n.inputs[0])
        n.inputs[1].default_value = factors
        return n.outputs[0]

    def tint(self, tex, color, weight, x, y, mode="MIX"):
        n = self.node("MixRGB", x, y, blend_type=mode)
        n.inputs[0].default_value = weight
        self.link(tex, n.inputs[1])
        if isinstance(color, str):
            n.inputs[2].default_value = rgb(color)
        elif isinstance(color, (list, tuple)):
            n.inputs[2].default_value = color
        else:
            self.link(color, n.inputs[2])
        return n.outputs[0]

    def haze(
        self, shader, x, y, dist=(5, 122), density=0.67, color=(0.47, 0.594, 0.684, 1)
    ):
        """Light, stable aerial perspective measured inland also on reflected rays."""
        pos = self.node("NewGeometry", x - 710, y)
        sep = self.node("SeparateXYZ", x - 500, y)
        rang = self.node("MapRange", x - 300, y)
        rang.inputs[1].default_value = dist[0]
        rang.inputs[2].default_value = dist[1]
        rang.inputs[4].default_value = density
        self.link(pos.outputs["Position"], sep.inputs[0])
        self.link(sep.outputs[1], rang.inputs[0])
        air = self.node("Emission", x - 75, y - 80)
        air.inputs[0].default_value = color
        mix = self.node("MixShader", x + 140, y + 140)
        self.link(rang.outputs[0], mix.inputs[0])
        self.link(shader, mix.inputs[1])
        self.link(air.outputs[0], mix.inputs[2])
        return mix.outputs[0]


def matname(key):
    m = b.data.materials.new(key)
    materials[key] = m
    return m


def surface(
    key,
    color,
    rough=0.58,
    metal=0.0,
    texture=None,
    strength=0.7,
    tiling=(1, 1, 1),
    box=False,
    normal=0.24,
    emit=0,
    atmosphere=False,
):
    m = matname(key)
    m.diffuse_color = rgb(color)
    sh = Nodes(m)
    n = sh.node
    l = sh.link
    bs = n("BsdfPrincipled", 0, 100)
    bs.inputs["Base Color"].default_value = rgb(color)
    bs.inputs["Roughness"].default_value = rough
    bs.inputs["Metallic"].default_value = metal
    if emit:
        bs.inputs["Emission Color"].default_value = rgb(color)
        bs.inputs["Emission Strength"].default_value = emit
    if texture:
        uv = n("TexCoord", -1320, 0)
        scale = sh.scale(uv.outputs["Object" if box else "UV"], tiling, -1090, 0)
        proj = "BOX" if box else "FLAT"
        base = sh.tex(texture + "_Diffuse.jpg", -870, 450, scale, False, proj)
        light = sh.tint(base, color, strength, -440, 390)
        l(light, bs.inputs[0])
        r = sh.tex(texture + "_Rough.jpg", -870, 100, scale, True, proj)
        r = sh.tint(r, (rough, rough, rough, 1), 0.72, -440, 80)
        l(r, bs.inputs["Roughness"])
        nor = sh.tex(texture + "_nor_gl.jpg", -870, -230, scale, True, proj)
        if box:
            # Use luminance variations in the projection as relief on irregular solids.
            bump = n("Bump", -380, -240)
            bump.inputs["Strength"].default_value = normal
            bump.inputs["Distance"].default_value = 0.025
            l(nor, bump.inputs["Height"])
        else:
            bump = n("NormalMap", -380, -240)
            bump.inputs["Strength"].default_value = normal
            l(nor, bump.inputs["Color"])
        l(bump.outputs[0], bs.inputs["Normal"])
    out = bs.outputs[0]
    if atmosphere:
        out = sh.haze(out, 700, -380)
    l(out, n("OutputMaterial", 1120, 10).inputs[0])
    return m


def palette():
    for k, c in {
        "green": "215645",
        "ink": "163b39",
        "blue": "204958",
        "teal": "26716b",
        "red": "932d19",
        "rust": "733324",
        "wood": "68452c",
        "lightwood": "a36d3a",
        "black": "2e241e",
        "lattice": "204a3d",
        "deck": "b29062",
    }.items():
        surface(
            k,
            c,
            0.42 if k not in ["deck", "wood"] else 0.68,
            texture="fine_grained_wood",
            strength=0.8 if k != "deck" else 0.66,
            tiling=(0.78, 1.4, 1),
            normal=0.28,
        )
    for k, c in {
        "base": "a09887",
        "step": "bcad92",
        "white": "e3dec9",
        "pier": "827660",
        "floor": "b9a88f",
        "shadowstone": "67675f",
    }.items():
        surface(
            k,
            c,
            0.71,
            texture="granite_tile",
            strength=0.82,
            tiling=(0.34, 0.34, 1),
            normal=0.22,
        )
    surface(
        "earth",
        "6e7135",
        0.86,
        texture="grass_ground",
        tiling=(0.19, 0.19, 1),
        strength=0.54,
        normal=0.78,
        atmosphere=True,
    )
    surface(
        "bark",
        "403528",
        0.91,
        texture="bark_willow_02",
        tiling=(0.66, 0.69, 0.7),
        strength=0.48,
        normal=0.74,
        atmosphere=True,
    )
    surface("twig", "3c3320", 0.85, atmosphere=True)
    surface("gold", "d69d3f", 0.35, 0.55)
    surface("copper", "775334", 0.41, 0.38)
    surface("paper", "d9bd88", 0.8, emit=0.13)
    surface("plaster", "e9deb8", 0.88)
    surface("shoji", "625443", 0.32)
    surface("paint", "bed2a4", 0.54)
    surface("shadow", "181810", 0.91)
    surface("porcelain", "76918c", 0.22, 0.079)
    surface("silk", "b6a16b", 0.71, emit=0.185)
    surface("garden", "52652d", 0.68)
    surface("garden2", "778a32", 0.68)
    for i, h in enumerate(["404245", "525353", "484949", "585957", "4b4e52", "5d5e5c"]):
        surface("tile" + str(i), h, 0.43 + i * 0.025)
    surface("ridge", "79796f", 0.61)
    surface("rim", "87877d", 0.55)
    surface("tileunder", "3b3b37", 0.62)


# Batches group logical components into editable, named mesh objects.
class Batch:
    def __init__(self, uv=True):
        self.verts = []
        self.faces = []
        self.material = []
        self.slots = {}
        self.uv = [] if uv else None
        self.smooth = []

    def point(self, p):
        self.verts.append(tuple(p))
        return len(self.verts) - 1

    def face(self, ids, mat, uv=None, smooth=False):
        self.faces.append(ids)
        self.material.append(self.slots.setdefault(mat, len(self.slots)))
        self.smooth.append(smooth)
        if self.uv is not None:
            if uv is not None:
                self.uv.extend(uv)
            else:
                self.uv.extend([(0, 0)] * len(ids))

    def quad(self, pts, m, uv=None, smooth=False):
        ids = [self.point(p) for p in pts]
        if self.uv is not None and uv is None:
            w = (V(pts[1]) - V(pts[0])).length
            d = (V(pts[-1]) - V(pts[0])).length
            uv = [(0, 0), (w, 0), (w, d), (0, d)]
        self.face(ids, m, uv, smooth)

    def object(self, name, collection, bevel=0):
        d = b.data.meshes.new(name)
        d.from_pydata(self.verts, [], self.faces)
        for mat in self.slots:
            d.materials.append(materials[mat])
        d.polygons.foreach_set("material_index", np.array(self.material, dtype="i"))
        d.polygons.foreach_set("use_smooth", np.array(self.smooth, dtype="?"))
        if self.uv is not None:
            layer = d.uv_layers.new(name="Metric")
            layer.data.foreach_set("uv", np.array(self.uv, dtype="f").ravel())
        d.update()
        o = b.data.objects.new(name, d)
        if collection:
            group(collection).objects.link(o)
        if bevel:
            mod = o.modifiers.new("Rounded arrises", "BEVEL")
            mod.width = bevel
            mod.segments = 2
            mod.limit_method = "ANGLE"
            mod.angle_limit = 0.65
            mod.harden_normals = True
        return o

    def rings(self, loops, m, closed=True, ends=True, smooth=False, uvscale=1.0):
        width = len(loops[0])
        k = len(self.verts)
        distance = 0
        for j, loop in enumerate(loops):
            self.verts.extend([tuple(p) for p in loop])
            if not j:
                continue
            step = (
                (V(loops[j][0]) - V(loops[j - 1][0])).length * uvscale
                if self.uv is not None
                else 0
            )
            prev = k + (j - 1) * width
            edge = 0
            for i in range(width if closed else width - 1):
                a = prev + i
                c = prev + (i + 1) % width
                uv = None
                if self.uv is not None:
                    across = (V(self.verts[a]) - V(self.verts[c])).length * uvscale
                    uv = [
                        (edge, distance),
                        (edge + across, distance),
                        (edge + across, distance + step),
                        (edge, distance + step),
                    ]
                    edge += across
                self.face((a, c, c + width, a + width), m, uv, smooth)
            distance += step
        if ends:
            self.face(list(range(k, k + width))[::-1], m)
            self.face(list(range(len(self.verts) - width, len(self.verts))), m)

    def beam(self, p, q, w, m, h=None):
        p = V(p)
        q = V(q)
        dir = (q - p).normalized()
        if dir.length < 0.5:
            return
        x = (
            (V((0, 0, 1)) if abs(dir.z) < 0.98 else V((0, 1, 0)))
            .cross(dir)
            .normalized()
        )
        y = dir.cross(x) * (h or w) * 0.5
        x *= w * 0.5
        self.rings([[v - x - y, v + x - y, v + x + y, v - x + y] for v in (p, q)], m)

    def box(self, x, y, z, w, d, h, m):
        self.beam((x - w / 2, y, z), (x + w / 2, y, z), d, m, h)

    def tube(self, points, radius, m, n=10, smooth=True, ends=True):
        pts = [V(p) for p in points]
        loops = []
        up = None
        rs = radius if isinstance(radius, (list, tuple)) else [radius] * len(pts)
        for j, p in enumerate(pts):
            d = (pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]).normalized()
            if up is None or abs(up.dot(d)) > 0.97:
                up = V((0, 0, 1)) if abs(d.z) < 0.94 else V((0, 1, 0))
            x = up.cross(d).normalized()
            up = d.cross(x)
            loops.append(
                [
                    p + (x * cos(i * 2 * pi / n) + up * sin(i * 2 * pi / n)) * rs[j]
                    for i in range(n)
                ]
            )
        self.rings(loops, m, True, ends, smooth)

    def lathe(self, x, y, z, profile, m, n=12, smooth=True):
        self.rings(
            [
                [
                    (x + r * cos(2 * pi * i / n), y + r * sin(2 * pi * i / n), z + h)
                    for i in range(n)
                ]
                for h, r in profile
            ],
            m,
            True,
            True,
            smooth,
        )


def light():
    s = scene
    world = b.data.worlds.new("Late afternoon • sky radiance")
    s.world = world
    sh = Nodes(world)
    n = sh.node
    l = sh.link
    t = n("TexCoord", -930, 0)
    mapping = n("Mapping", -680, 0)
    l(t.outputs["Generated"], mapping.inputs["Vector"])
    mapping.inputs["Rotation"].default_value[2] = math.radians(107)
    env = n("TexEnvironment", -400, 0)
    env.image = b.data.images.load(
        str(ROOT / "autumn_field_puresky.hdr"), check_existing=True
    )
    l(mapping.outputs[0], env.inputs[0])
    # Cap the HDR solar disk; a separate finite sun supplies direct light at its azimuth.
    cap = n("VectorMath", -100, 0, operation="MINIMUM")
    cap.inputs[1].default_value = (3.5, 3.3, 3.05)
    l(env.outputs[0], cap.inputs[0])
    bg = n("Background", 100, 0)
    bg.inputs[1].default_value = 1.91
    l(cap.outputs[0], bg.inputs[0])
    l(bg.outputs[0], n("OutputWorld", 380, 0).inputs["Surface"])
    world.cycles.sampling_method = "MANUAL"
    world.cycles.sample_map_resolution = 512
    sun = b.data.lights.new("Sun • 29°", "SUN")
    sun.energy = 7.9
    sun.angle = math.radians(1.20)
    sun.color = (1, 0.79, 0.581)
    ob = b.data.objects.new("Sun • late afternoon", sun)
    group("00 • Camera and sun").objects.link(ob)
    ob.location = (-30, -22, 27)
    ob.rotation_euler = (-V((-0.7, -0.526, 0.485))).to_track_quat("-Z", "Y").to_euler()


def camera():
    import csv

    s = scene
    cam = b.data.objects.new("After the bend", b.data.cameras.new("Lake tracking lens"))
    group("00 • Camera and sun").objects.link(cam)
    s.camera = cam
    s.frame_start = 1
    s.frame_end = 240
    s.render.fps = 24
    with (BASE.parent / "v2/release/camera.csv").open() as f:
        for row in csv.DictReader(f):
            num = int(row["frame"])
            cam.location = tuple(float(row[k]) for k in ["x", "y", "z"])
            cam.rotation_euler = tuple(
                float(row["rot_" + k + "_rad"]) for k in ["x", "y", "z"]
            )
            cam.data.lens = float(row["lens_mm"])
            for attr in ["location", "rotation_euler"]:
                cam.keyframe_insert(attr, frame=num)
            cam.data.keyframe_insert("lens", frame=num)
    cam.data.clip_end = 650
    cam.data.clip_start = 0.1
    cam.data.dof.use_dof = False
    s.frame_set(1)


def settings():
    s = scene
    s.render.engine = "CYCLES"
    c = s.cycles
    c.device = "CPU"
    c.samples = 32
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.058
    c.adaptive_min_samples = 14
    c.use_denoising = True
    c.denoiser = "OPENIMAGEDENOISE"
    c.denoising_input_passes = "RGB_ALBEDO_NORMAL"
    c.max_bounces = 4
    c.diffuse_bounces = 1
    c.glossy_bounces = 2
    c.transparent_max_bounces = 6
    c.transmission_bounces = 1
    c.sample_clamp_indirect = 4
    c.sample_clamp_direct = 12
    c.caustics_reflective = False
    c.caustics_refractive = False
    s.render.resolution_x = 1920
    s.render.resolution_y = 816
    s.render.resolution_percentage = 100
    s.view_settings.view_transform = "AgX"
    s.view_settings.look = "AgX - Medium High Contrast"
    s.view_settings.exposure = -0.046
    s.render.image_settings.file_format = "PNG"
    s.render.image_settings.compression = 10
    s.render.image_settings.color_mode = "RGB"
    s.render.filepath = "//work/frames/"
    s.render.use_persistent_data = True
    s.render.threads_mode = "AUTO"
    s.render.use_motion_blur = True
    s.render.motion_blur_shutter = 0.32
