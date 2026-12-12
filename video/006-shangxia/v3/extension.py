"""Camera studies for the extended edition. Link to the original V3 scene on disk."""

from pathlib import Path
import os, sys, csv, math, random
import bpy as b
from mathutils import Vector as V, noise
from math import sin, cos, exp, pi

root = Path(__file__).resolve().parent
os.chdir(root)
sys.path.insert(0, str(root))
b.ops.wm.read_factory_settings(use_empty=True)
import stage
from stage import Batch, group, materials, scene as s


# Original geography is truncated outside the first camera's frustum.
# Close the horizon seen from the pavilions with a *conjectural* distant grove.
def distant_shore():
    R = random.Random(128).uniform
    bank = group("10 • Distant shore study")
    for key, color in [
        ("bank", "44583e"),
        ("farRock", "5e5949"),
        ("ridgeFar", "596c63"),
        ("farleaf", "455f38"),
        ("farMeadow", "536531"),
        ("farPine", "2d5542"),
    ]:
        m = stage.surface(key, color, 0.9)
        sh = stage.Nodes(m)
        n = sh.node
        l = sh.link
        diffuse = n("BsdfDiffuse", -370, 400)
        diffuse.inputs[0].default_value = stage.rgb(color)
        fog = n("Emission", -360, 150)
        fog.inputs[0].default_value = (0.45, 0.537, 0.60, 1)
        mix = n("MixShader", 0, 340)
        mix.inputs[0].default_value = {"ridgeFar": 0.61, "bank": 0.23}.get(key, 0.19)
        l(diffuse.outputs[0], mix.inputs[1])
        l(fog.outputs[0], mix.inputs[2])
        l(mix.outputs[0], n("OutputMaterial", 285, 300).inputs[0])
    # A low horizontal peninsula with a second, higher ridge behind.
    for sign in (-1, 1):
        for layer in (0, 1):
            B = Batch(False)
            for u in range(54):
                for i in range(191):
                    y = -143 + i * 1.02
                    offset = 88 + 7 * sin(y * 0.085) + 3 * cos(y * 0.194) + 41 * layer
                    x = sign * (offset + u * 0.987 - 2)
                    k = noise.fractal(V((x * 0.106, y * 0.07, 0.46)), 1, 2, 4)
                    z = -1.02 + min(1, u / 6) * (2.94 + 1.4 * k)
                    relief = (
                        8 * (1 + 0.36 * cos(y * 0.132) + 0.44 * sin(y * 0.075))
                        + k * 3.29
                    )
                    if layer:
                        cut = noise.fractal(
                            V((x * 0.064, y * 0.037, 7.61)), 0.93, 2.3, 5
                        )
                        relief = (
                            20
                            + 2.9 * cos(y * 0.083)
                            + 3.3 * sin(y * 0.053)
                            + 6.6 * cut
                            + k * 3.75
                        )
                    z += exp(-(((u - 27) / 12.54) ** 2)) * relief
                    idx = B.point((x, y, z))
                    if i * u:
                        face = [idx - 192, idx - 191, idx, idx - 1]
                        B.face(
                            face if sign == 1 else face[::-1],
                            "bank" if layer == 0 else "ridgeFar",
                            smooth=True,
                        )
            B.object("Distant land " + str(sign) + "/" + str(layer), bank.name)
        # Reuse actual tree meshes, with lower contrast at this distance.
        far = {}
        for k in ("canopy", "pine"):
            for piece in ("leaves", "bark"):
                data = next(
                    m
                    for m in b.data.meshes
                    if m.name.startswith(k + " •") and m.name.endswith("/ " + piece)
                )
                g = data.copy()
                g.name = "Distant " + k + " " + piece
                for j in range(len(g.materials)):
                    g.materials[j] = materials[
                        (
                            "farPine"
                            if k == "pine"
                            else ("farleaf" if j % 2 == 0 else "farMeadow")
                        )
                    ]
                far[k, piece] = g
        for j in range(141):
            y = R(-108, 24)
            u = R(5, 29)
            x = sign * (88 + 7 * sin(y * 0.085) + 3 * cos(y * 0.194) + u - 2)
            k = noise.fractal(V((x * 0.106, y * 0.07, 0.46)), 1, 2, 4)
            z = (
                -1.19
                + min(1, u / 6) * (2.94 + 1.4 * k)
                + exp(-(((u - 27) / 12.54) ** 2))
                * (8 * (1 + 0.36 * cos(y * 0.132) + 0.44 * sin(y * 0.075)) + k * 3.29)
            )
            r = R(0.3, 1.11)
            ang = R(0, 2 * pi)
            family = "pine" if j % 3 else "canopy"
            for piece in ("leaves", "bark"):
                o = b.data.objects.new("Hazy shore", far[family, piece])
                bank.objects.link(o)
                o.location = (x, y, z)
                o.scale = (r, r, r)
                o.rotation_euler[2] = ang

        # Break the empty bank with two scales of trees and broken boulders.
        # The west view looks through the opposite water pavilion in the +X direction.
        if sign == 1:
            S = random.Random(381)
            stones = sorted(
                {obj.data for obj in s.objects if obj.name.startswith("Lake margin")},
                key=lambda m: m.name,
            )
            assert stones
            faceted = []
            for mesh in stones:
                mesh = mesh.copy()
                for j in range(len(mesh.materials)):
                    mesh.materials[j] = materials["farRock"]
                faceted.append(mesh)
            for j in range(283):
                y = S.uniform(-96, 10)
                shore = 88 + 7 * sin(y * 0.085) + 3 * cos(y * 0.194) - 2
                if j < 196:
                    x = shore + S.uniform(1.3, 4.8)
                    rock = b.data.objects.new("Far landing stone", S.choice(faceted))
                    bank.objects.link(rock)
                    rock.rotation_euler[2] = S.random() * 2 * pi
                    size = S.uniform(0.57, 2.4)
                    heights = [p[2] for p in rock.bound_box]
                    rock.dimensions = (
                        size * S.uniform(0.62, 1.2),
                        size,
                        S.uniform(0.56, 1.56),
                    )
                    rock.location = (x, y, -0.38 - min(heights) * rock.scale.z)
                else:
                    x = shore + S.uniform(3.4, 7.6)
                    r = S.uniform(0.16, 0.47)
                    rot = S.uniform(0, 2 * pi)
                    for piece in ("leaves", "bark"):
                        ob = b.data.objects.new("Far sapling", far["canopy", piece])
                        bank.objects.link(ob)
                        ob.location = (x, y, 0.071)
                        ob.scale = (r * 1.76, r * 1.76, r)
                        ob.rotation_euler[2] = rot


def shot(take, f):
    # Each take is four seconds. An ease-in/ease-out component softens the track.
    t = f / 95
    u = 0.54 * t + 0.46 * t * t * (3 - 2 * t)
    q = sin(pi * u)
    if take == 0:
        # Track left with the water pavilion in the foreground.
        return (
            (29.68 - 13.11 * u, -23.68 + 5.24 * u - 0.72 * q, 2.34 + 0.59 * u),
            (16.78 - 13.14 * u, -4.72 + 2.42 * u, 4.30 + 0.846 * u),
            26.8 - 4.62 * u,
        )
    if take == 1:
        # Walk along the open axis of the west gallery.
        return (
            (-29.56 + 5.61 * u, -6.77 - 0.24 * u, 2.862 + 0.042 * q),
            (-4.8 + 0.6 * u, -3.69 + 1.15 * u, 5.721 + 0.428 * u),
            26.1 - 3.8 * u,
        )
    # Approach the landing from an oblique angle.
    return (
        (-11.2 + 11.2 * u, -27.8 + 2.7 * u, 2.79 + 0.51 * u),
        (-2.1 + 2.1 * u, -2.42 + u * 0.92, 5.02 + 0.16 * u),
        27.2 - 3.2 * u,
    )


def link_or_extend(coll):
    """Keep the main set linked, but let willow tips move to the end of the longer take."""
    if not coll.name.startswith("06"):
        s.collection.children.link(coll)
        return
    trees = group("06 • 岸树 / Extended wind")
    moving = {}
    for obj in coll.objects:
        data = obj.data
        if not (
            obj.type == "MESH"
            and data.shape_keys
            and data.shape_keys.key_blocks.get("Wind 1")
        ):
            trees.objects.link(obj)
            continue
        if data not in moving:
            mesh = moving[data] = data.copy()
            shape = mesh.shape_keys
            shape.animation_data_clear()
            for k in range(2):
                key = shape.key_blocks[f"Wind {k + 1}"]
                for f in range(-15, 309, 6):
                    key.value = 0.67 * sin(f * 0.055 + k * pi / 2) + 0.23 * sin(
                        f * 0.094 + k
                    )
                    key.keyframe_insert(data_path="value", frame=f)
        obj = obj.copy()
        obj.data = moving[data]
        trees.objects.link(obj)
    assert len(moving) == 1


def make():
    stage.settings()
    s.cycles.samples = 28
    s.cycles.adaptive_threshold = 0.064
    s.cycles.adaptive_min_samples = 12
    s.frame_start = 1
    s.frame_end = 288
    s.render.filepath = "//work/close/"
    with b.data.libraries.load(str(root / "lake.blend"), link=True) as (src, dst):
        dst.collections = [c for c in src.collections if not c.startswith("00")]
        dst.objects = [o for o in src.objects if o.startswith("Sun •")]
        dst.worlds = src.worlds
    for coll in dst.collections:
        link_or_extend(coll)
    for obj in dst.objects:
        group("00 • Alternate cameras").objects.link(obj)
    s.world = dst.worlds[0]
    distant_shore()
    rows = []
    cams = []
    for i, label in enumerate(
        ["01 • 水亭 / Glide", "02 • 长廊 / Through", "03 • 石阶 / Return"]
    ):
        cam = b.data.objects.new(label, b.data.cameras.new(label))
        cams.append(cam)
        cam.data.clip_end = 600
        group("00 • Alternate cameras").objects.link(cam)
        start = 1 + i * 96
        mark = s.timeline_markers.new(label, frame=start)
        mark.camera = cam
        for f in range(96):
            p, q, lens = shot(i, f)
            cam.location = p
            cam.rotation_euler = (V(q) - V(p)).to_track_quat("-Z", "Y").to_euler()
            cam.data.lens = lens
            for prop in ("location", "rotation_euler"):
                cam.keyframe_insert(prop, frame=start + f)
            cam.data.keyframe_insert("lens", frame=start + f)
            rows.append(
                [start + f, i + 1, f + 1, *[round(v, 6) for v in (*p, *q, lens)]]
            )
    with open("release/close-camera.csv", "w") as fp:
        w = csv.writer(fp, lineterminator="\n")
        w.writerow(
            [
                "frame",
                "take",
                "within",
                "x",
                "y",
                "z",
                "target_x",
                "target_y",
                "target_z",
                "lens_mm",
            ]
        )
        w.writerows(rows)
    s.camera = cams[0]
    s.frame_set(1)
    for screen in b.data.screens:
        for area in screen.areas:
            if area.type == "VIEW_3D":
                v = area.spaces.active
                v.region_3d.view_perspective = "CAMERA"
                v.region_3d.view_camera_zoom = 9
                v.overlay.show_overlays = False
                v.shading.color_type = "MATERIAL"
                v.clip_end = 750
    s["description"] = (
        "Three camera studies. Keep the linked lake.blend in the same folder."
    )
    b.context.preferences.filepaths.save_version = 0
    b.ops.wm.save_as_mainfile(
        filepath=str(root / "close.blend"), compress=True, relative_remap=True
    )
    b.ops.file.make_paths_relative()
    b.ops.wm.save_as_mainfile(filepath=str(root / "close.blend"), compress=True)
    for i in [1, 96, 97, 192, 193, 288]:
        s.frame_set(i)
        print(i, s.camera.name)
        assert s.camera == cams[(i - 1) // 96]
    print("Libraries:", [l.filepath for l in b.data.libraries])


if __name__ == "__main__":
    make()
