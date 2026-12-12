"""GPU-independent renderer. Frame selections include individual frames and ranges."""

from pathlib import Path
import argparse, os, time, hashlib, csv, datetime as dt
import bpy as b

root = Path(__file__).resolve().parent
os.chdir(root)
p = argparse.ArgumentParser()
p.add_argument("frames", nargs="?", default="1")
p.add_argument("--project", default="lake.blend")
p.add_argument("--out", default="work/frames")
p.add_argument("--samples", type=int)
p.add_argument("--size", type=int, nargs=2)
p.add_argument("--threads", type=int, default=4)
p.add_argument(
    "--still",
    action="store_true",
    help="Disable shutter integration for single photographs.",
)
p.add_argument(
    "--match",
    action="store_true",
    help="Use the first version’s 27mm lens for the comparison.",
)
p.add_argument("--resume", action="store_true")
p.add_argument("--ev", type=float)
p.add_argument("--view", nargs=7, type=float, help="x y z tx ty tz lens")
args = p.parse_args()
b.ops.wm.open_mainfile(
    filepath=str(root / args.project), load_ui=False, use_scripts=False
)
s = b.context.scene
s.render.threads_mode = "FIXED"
s.render.threads = args.threads
if args.still:
    s.render.use_motion_blur = False
if args.match:
    s.camera.data.animation_data_clear()
    s.camera.data.lens = 27
if args.samples:
    s.cycles.samples = args.samples
    s.cycles.adaptive_min_samples = max(1, int(args.samples * 0.5))
if args.size:
    s.render.resolution_x, s.render.resolution_y = args.size
if args.ev is not None:
    s.view_settings.exposure = args.ev
frames = []
for block in args.frames.split(","):
    limits = list(map(int, block.split("-")))
    frames.extend(range(limits[0], limits[-1] + 1))
if args.view:
    from mathutils import Vector

    cam = s.camera
    cam.animation_data_clear()
    cam.data.animation_data_clear()
    cam.location = args.view[:3]
    cam.rotation_euler = (
        (Vector(args.view[3:6]) - cam.location).to_track_quat("-Z", "Y").to_euler()
    )
    cam.data.lens = args.view[6]
dest = root / args.out
dest.mkdir(exist_ok=True, parents=True)
for f in frames:
    out = dest / f"{f:04d}.png"
    if args.resume and out.exists():
        continue
    t = time.monotonic()
    stamp = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    s.frame_set(f)
    s.render.filepath = str(dest / f"tmp{f:04d}.png")
    b.ops.render.render(write_still=True)
    Path(s.render.filepath).replace(out)
    elapsed = round(time.monotonic() - t, 3)
    record = dest / "times.csv"
    new = not record.exists()
    with record.open("a") as fp:
        writer = csv.writer(fp, lineterminator="\n")
        if new:
            writer.writerow(
                [
                    "frame",
                    "start_utc",
                    "seconds",
                    "width",
                    "height",
                    "sample_limit",
                    "sha256",
                ]
            )
        writer.writerow(
            [
                f,
                stamp,
                elapsed,
                s.render.resolution_x,
                s.render.resolution_y,
                s.cycles.samples,
                hashlib.sha256(out.read_bytes()).hexdigest(),
            ]
        )
    print("FRAME", f, "SECONDS", elapsed, flush=True)
