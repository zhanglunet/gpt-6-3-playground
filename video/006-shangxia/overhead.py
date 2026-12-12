"""Export a plan view from the actual animation, never changing lake.blend."""

import bpy as b
import csv
from pathlib import Path

root = Path(__file__).parent
s = b.context.scene
with (root / "release/camera.csv").open("w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(
        [
            "frame",
            "time_s",
            "x",
            "y",
            "z",
            "lens_mm",
            "rot_x_rad",
            "rot_y_rad",
            "rot_z_rad",
        ]
    )
    for frame in range(1, 241):
        s.frame_set(frame)
        cam = s.camera
        w.writerow(
            [frame]
            + [
                round(i, 6)
                for i in [
                    (frame - 1) / 24,
                    *cam.location,
                    cam.data.lens,
                    *cam.rotation_euler,
                ]
            ]
        )
cam.animation_data_clear()
cam.data.animation_data_clear()
cam.location = (0, -22, 99)
cam.rotation_euler = (0, 0, 0)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 108
cam.data.clip_end = 300
s.render.resolution_x = 1620
s.render.resolution_y = 1140
s.cycles.samples = 4
s.render.filepath = str(root / "top.png")
b.ops.render.render(write_still=True)
