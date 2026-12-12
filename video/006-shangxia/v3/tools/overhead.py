"""Export an orthographic plate of the actual set for the camera diagram."""

import bpy as b
from pathlib import Path
import json, time, hashlib, os

base = Path(__file__).resolve().parents[1]
work = base / "work"
work.mkdir(exist_ok=True)
b.ops.wm.open_mainfile(
    filepath=str(base / "lake.blend"), load_ui=False, use_scripts=False
)
s = b.context.scene
s.frame_set(1)
cam = s.camera
cam.animation_data_clear()
cam.data.animation_data_clear()
cam.location = (-2.0, -22.3, 80)
cam.rotation_euler = (0, 0, 0)
cam.data.type = "ORTHO"
cam.data.ortho_scale = 101
s.render.use_motion_blur = False
s.render.resolution_x, s.render.resolution_y = 2048, 1536
s.render.threads_mode = "FIXED"
s.render.threads = int(os.environ.get("PLAN_THREADS", "4"))
s.cycles.samples = 12
s.cycles.adaptive_min_samples = 5
out = work / "top.png"
s.render.filepath = str(out)
start = time.monotonic()
b.ops.render.render(write_still=True)
info = dict(
    x=cam.location.x,
    y=cam.location.y,
    width=cam.data.ortho_scale,
    pixels=[s.render.resolution_x, s.render.resolution_y],
    samples=s.cycles.samples,
    render_s=round(time.monotonic() - start, 3),
    sha256=hashlib.sha256(out.read_bytes()).hexdigest(),
)
(work / "top.json").write_text(json.dumps(info, indent=2) + "\n")
print(info)
