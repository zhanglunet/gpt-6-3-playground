import sys, re, csv, json, hashlib, subprocess
from pathlib import Path
import numpy as np
from PIL import Image

log = Path(sys.argv[1]).read_text()
times = [
    float(m) * 60 + float(t)
    for m, t in re.findall(r"Time: (\d+):([0-9.]+) \(Saving:", log)
]
assert len(times) == 240
frames = [Path(f"frames/{i:04d}.png") for i in range(1, 241)]
assert len({hashlib.sha256(f.read_bytes()).digest() for f in frames}) == 240
cam = list(csv.DictReader(open("release/camera.csv")))
assert len(cam) == 240
with open("release/render.csv", "w") as out:
    w = csv.writer(out, lineterminator="\n")
    w.writerow(["frame", "render_s", "png_sha256"])
    for i, (f, t) in enumerate(zip(frames, times), 1):
        assert int(cam[i - 1]["frame"]) == i
        w.writerow([i, t, hashlib.sha256(f.read_bytes()).hexdigest()])
v, a = json.load(open("release/probe.json"))["streams"]
assert (
    v["codec_name"],
    v["nb_read_frames"],
    v["r_frame_rate"],
    v["width"],
    v["height"],
) == ("h264", "240", "24/1", 1280, 544)
assert a["codec_name"] == "aac" and a["channels"] == 2
assert float(a["duration"]) == float(v["duration"]) == 10
assert Image.open("release/plate.png").size == (3840, 1632)


# Inspect every decoded video frame and check audio level after muxing.
def media(*opts):
    return subprocess.check_output(
        ["ffmpeg", "-xerror", "-v", "error", "-i", "release/lake.mp4", *opts, "-"]
    )


x = (
    np.frombuffer(
        media("-vf", "scale=160:90", "-pix_fmt", "gray", "-f", "rawvideo"),
        dtype=np.uint8,
    )
    .reshape(240, -1)
    .astype(float)
)
assert 12 < x.mean(1).min() and x.mean(1).max() < 245
assert np.abs(np.diff(x, axis=0)).mean(1).min() > 0
audio = np.frombuffer(media("-vn", "-f", "f32le"), dtype="<f4")
assert 0.1 < np.abs(audio).max() < 1
print(
    f"240 distinct frames, 10 s, stereo peak {20*np.log10(np.abs(audio).max()):.2f} dBFS"
)
print(
    f"Blender reported {sum(times):.2f} s total; mean {np.mean(times):.2f} s; median {np.median(times):.2f} s"
)
