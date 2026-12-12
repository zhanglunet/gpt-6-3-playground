"""Use the first edition's camera intrinsics for a controlled comparison."""

from pathlib import Path
import bpy
import csv

s = bpy.context.scene
s.frame_set(1)
root = Path(__file__).parent
track = list(csv.DictReader(open(root.parent / "release" / "camera.csv")))
f = track[0]
cam = s.camera
for src, key in (
    (cam.location, ["x", "y", "z"]),
    (cam.rotation_euler, ["rot_x_rad", "rot_y_rad", "rot_z_rad"]),
):
    assert all(abs(v - float(f[k])) < 0.00001 for k, v in zip(key, src))
cam.data.animation_data_clear()
cam.data.lens = float(f["lens_mm"])
s.render.resolution_x = 1920
s.render.resolution_y = 1080
s.cycles.samples = 9
s.render.filepath = str(root / "release" / "matched.png")
bpy.ops.render.render(write_still=True)
