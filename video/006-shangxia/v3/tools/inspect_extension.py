"""Validate portable relative links, all camera samples, the cuts, and physical clearance.
Measure headroom with a geometric projection of the actual upper hall roof vertices.
"""

import bpy
import mathutils as mu
from mathutils.bvhtree import BVHTree
from pathlib import Path
import csv, sys, json, math
import numpy as np
from scipy.spatial import ConvexHull

base = Path(__file__).resolve().parents[1]
project = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else base / "close.blend"
bpy.ops.wm.open_mainfile(filepath=str(project), load_ui=False, use_scripts=False)
s = bpy.context.scene
assert len(bpy.data.libraries) == 1
lib = bpy.data.libraries[0]
assert lib.filepath == "//lake.blend" and not lib.is_missing
images = [i for i in bpy.data.images if i.source == "FILE"]
assert len(images) == 23 and all(i.packed_files and i.size[0] > 0 for i in images)
assert s.frame_start == 1 and s.frame_end == 288 and s.render.fps == 24
assert (s.render.resolution_x, s.render.resolution_y) == (1920, 816)
assert s.world and any(o.type == "LIGHT" and o.data.type == "SUN" for o in s.objects)
assert len([o for o in s.objects if o.type == "LIGHT" and o.data.type == "AREA"]) > 0
with (base / "release/close-camera.csv").open() as fp:
    rows = list(csv.DictReader(fp))
assert len(rows) == 288
markers = sorted(s.timeline_markers, key=lambda m: m.frame)
assert [m.frame for m in markers] == [1, 97, 193]


def values(obj, prop, width, frame):
    curves = obj.animation_data.action.fcurves
    return [curves.find(prop, index=i).evaluate(frame) for i in range(width)]


def hull(prefix):
    arrays = []
    for obj in s.objects:
        if obj.type != "MESH" or not obj.name.startswith(prefix):
            continue
        p = np.empty(len(obj.data.vertices) * 3, dtype="f")
        obj.data.vertices.foreach_get("co", p)
        v = p.reshape(-1, 3)
        arrays.append(
            v @ np.array(obj.matrix_world.to_3x3()).T
            + np.array(obj.matrix_world.translation)
        )
    a = np.concatenate(arrays)
    return a[ConvexHull(a).vertices]


# Static architecture meshes, without modifiers. This is not a vegetation clearance test.
deps = bpy.context.evaluated_depsgraph_get()
parts = []
for c in s.collection.children:
    if c.name.startswith(("01", "02", "03")):
        for o in c.objects:
            if o.type == "MESH":
                parts.append(
                    (o.name, o.matrix_world.inverted(), BVHTree.FromObject(o, deps))
                )
assert parts
roof = hull("Upper hall")
stairs = hull("Seven assumed steps")
pavilion = hull("East pavilion")
stats = []
for index, mark in enumerate(markers):
    cam = mark.camera
    clearance = []
    bounds = []
    length = 0
    for k in range(96):
        f = mark.frame + k
        r = rows[f - 1]
        assert (int(r["frame"]), int(r["take"]), int(r["within"])) == (
            f,
            index + 1,
            k + 1,
        )
        pos = mu.Vector(values(cam, "location", 3, f))
        aim = mu.Vector([float(r["target_" + i]) for i in "xyz"])
        rot = mu.Euler(values(cam, "rotation_euler", 3, f)).to_matrix()
        lens = values(cam.data, "lens", 1, f)[0]
        assert abs(lens - float(r["lens_mm"])) < 1e-5
        assert (pos - mu.Vector([float(r[i]) for i in "xyz"])).length < 1e-5
        assert (rot @ mu.Vector((0, 0, -1)) - (aim - pos).normalized()).length < 1e-5
        if k:
            length += (prev - pos).length
        prev = pos
        if k in (0, 47, 95):
            s.frame_set(f)
            assert s.camera == cam and abs(s.camera.data.lens - lens) < 1e-5
        for name, inverse, tree in parts:
            p = tree.find_nearest(inverse @ pos)
            if p[-1] is None:
                continue
            clearance.append((p[-1], name, f))

        def screen(mesh):
            local = (mesh - np.array(pos)) @ np.array(rot)
            return 0.5 - local[:, 1] * lens / (
                -local[:, 2] * cam.data.sensor_width * 816 / 1920
            )

        bounds.append(
            [screen(roof).min(), screen(stairs).max(), screen(pavilion).min()]
        )
    safe, name, frame = min(clearance)
    assert safe > 0.32, (safe, name, frame)
    probe = {
        "take": cam.name,
        "path_length_units": round(length, 3),
        "nearest_structure": name,
        "nearest_frame": frame,
        "min_clearance_units": round(safe, 4),
    }
    probe["min_roof_headroom_pct"] = round(100 * min(row[0] for row in bounds), 2)
    probe["min_stair_footroom_pct"] = round(
        100 * (1 - max(row[1] for row in bounds)), 2
    )
    if index == 0:
        probe["pavilion_start_headroom_pct"] = round(100 * bounds[0][2], 2)
    print(
        "Margins (roof and stairs):",
        np.array(bounds)[[0, 24, 48, 72, 95], :2].round(4).tolist(),
    )
    stats.append(probe)
    print(probe)
willow = next(
    o
    for o in s.objects
    if o.type == "MESH"
    and o.data.shape_keys
    and o.data.shape_keys.key_blocks.get("Wind 1")
)
assert willow.data.shape_keys.library is None
wind = []
for f in (1, 96, 97, 192, 193, 240, 270, 288):
    s.frame_set(f)
    wind.append(
        [f, *[round(k.value, 6) for k in list(willow.data.shape_keys.key_blocks)[1:]]]
    )
assert len(set(pair[1] for pair in wind)) == len(wind)
report = dict(
    blender=bpy.app.version_string,
    linked=lib.filepath,
    file_images=len(images),
    samples=s.cycles.samples,
    objects=len(s.objects),
    checked_camera_poses=len(rows),
    architecture_meshes_tested=len(parts),
    cuts=stats,
    wind=wind,
)
(base / "release/close-scene.json").write_text(
    json.dumps(report, indent=2, ensure_ascii=False) + "\n"
)
