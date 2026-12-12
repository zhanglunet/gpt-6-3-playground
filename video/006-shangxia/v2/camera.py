"""Export the second camera track from Blender."""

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
