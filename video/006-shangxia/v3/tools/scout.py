"""Try twelve alternate views on the first set. The original project remains unchanged."""

from pathlib import Path
import os
import bpy as b

os.chdir(Path(__file__).resolve().parents[1])
Path("work/scouts").mkdir(parents=True, exist_ok=True)
from mathutils import Vector as V

b.ops.wm.open_mainfile(
    filepath=str(Path("lake.blend").resolve()), load_ui=False, use_scripts=False
)
s = b.context.scene
c = s.camera
c.animation_data_clear()
c.data.animation_data_clear()
s.render.threads_mode = "FIXED"
s.render.threads = 2
s.render.use_motion_blur = False
s.render.resolution_x = 826
s.render.resolution_y = 352
s.cycles.samples = 5
s.cycles.adaptive_min_samples = 2
shots = {
    "east-a": ((30, -19, 2.2), (18, -6, 3.6), 27),
    "east-b": ((23, -17, 2.35), (13, -5, 3.6), 26),
    "east-c": ((16, -14.5, 2.9), (6, -3, 3.65), 24),
    "west-a": ((-29.6, -6.7, 2.9), (-6, -4, 4.5), 31),
    "west-b": ((-26, -6.62, 2.87), (-5, -3, 4.37), 32),
    "west-c": ((-23, -6.59, 2.8), (-4, -2, 4.36), 32),
    "stairs-a": ((-9, -24, 2.45), (0, -2, 4.76), 25),
    "stairs-b": ((0, -18.34, 2.1), (0, -2.8, 4.52), 24),
    "willow-a": ((26, -6.91, 3.5), (36, 4, 3.9), 22),
    "bridge-a": ((19.3, -10.11, 2.81), (1, -2, 4.25), 24),
    "bridge-b": ((22.22, -10.1, 2.92), (1, -3.5, 4.21), 28),
    "bridge-c": ((24.31, -10.1, 2.92), (1, -3.74, 4.25), 28),
}
for j, (label, (p, q, f)) in enumerate(shots.items()):
    s.frame_set(j * 20 + 1)
    c.location = p
    c.rotation_euler = (V(q) - V(p)).to_track_quat("-Z", "Y").to_euler()
    c.data.lens = f
    s.render.filepath = str(Path("work/scouts", label + ".png").resolve())
    b.ops.render.render(write_still=True)
