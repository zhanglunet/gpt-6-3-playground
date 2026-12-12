"""Open the saved .blend with all auto-execution off; audit packed materials and keyframes."""

from pathlib import Path
import sys, csv, json, math
import bpy

base = Path(__file__).resolve().parents[1]
project = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else base / "lake.blend"
bpy.ops.wm.open_mainfile(filepath=str(project), load_ui=False, use_scripts=False)
s = bpy.context.scene
assert all(not o.library for o in s.objects)
images = []
for i in bpy.data.images:
    if i.source != "FILE":
        continue
    assert len(i.packed_files) > 0 and i.size[0] > 0, i.name
    images.append([i.name, i.size[0], i.size[1]])
assert s.camera
assert s.frame_end == 240 and s.render.fps == 24
assert s.render.resolution_x == 1920 and s.render.resolution_y == 816
assert s.cycles.samples == 32
reference = list(csv.DictReader((base.parent / "v2/release/camera.csv").open()))
assert len(reference) == 240
cam = s.camera
swing = next(i for i in bpy.data.shape_keys if i.key_blocks.get("Wind 1"))
water = bpy.data.materials["Water • 后湖"].node_tree
animated = sorted(
    [n for n in water.nodes if n.type == "VECT_MATH" and n.operation == "ADD"],
    key=lambda n: n.location.y,
)
assert len(animated) == 2
rows = []


# Evaluate the camera F-curves directly to avoid rebuilding forest geometry 240 times.
def values(group, path, n, f):
    curves = group.animation_data.action.fcurves
    return [curves.find(path, index=i).evaluate(f) for i in range(n)]


for frame, original in enumerate(reference, 1):
    pose = (
        values(cam, "location", 3, frame)
        + values(cam.data, "lens", 1, frame)
        + values(cam, "rotation_euler", 3, frame)
    )
    for a, b in zip(pose, list(original.values())[2:], strict=True):
        assert abs(a - float(b)) < 0.00001, (frame, a, b)
    rows.append([frame, round((frame - 1) / 24, 6), *[round(v, 6) for v in pose]])
data = []
for f in (1, 60, 120, 180, 240):
    s.frame_set(f)
    actual = [*cam.location, cam.data.lens, *cam.rotation_euler]
    assert max(abs(a - z) for a, z in zip(actual, rows[f - 1][2:])) < 0.00001
    data.append(
        dict(
            frame=f,
            willow=[round(swing.key_blocks[i].value, 6) for i in [1, 2]],
            water=[[round(x, 6) for x in n.inputs[1].default_value] for n in animated],
        )
    )
assert len(set(x["willow"][0] for x in data)) == 5
assert len(set(x["water"][0][1] for x in data)) == 5
out = base / "release"
with (out / "camera.csv").open("w") as fp:
    w = csv.writer(fp, lineterminator="\n")
    w.writerow(reference[0])
    w.writerows(rows)
used = {obj.data for obj in s.objects if obj.type == "MESH"}
report = dict(
    blender=bpy.app.version_string,
    objects=len(s.objects),
    meshes=len(used),
    unique_faces=sum(len(m.polygons) for m in used),
    instances_including_duplicates=sum(
        len(o.data.polygons) for o in s.objects if o.type == "MESH"
    ),
    materials=len(bpy.data.materials),
    file_images=len(images),
    packed=sorted(images),
    engine=s.render.engine,
    denoise=s.cycles.denoiser,
    motion_blur=s.render.use_motion_blur,
    shutter=s.render.motion_blur_shutter,
    camera_positions_rotations_and_lenses_checked=240,
    motion=data,
)
(out / "scene.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
print({k: v for k, v in report.items() if k not in ["packed", "motion"]})
