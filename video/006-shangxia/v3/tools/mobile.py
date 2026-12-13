"""Make lightweight H.264 copies from the verified masters for phone playback."""

import argparse, json, sys, subprocess
from pathlib import Path
import numpy as np

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))
from check import plane, probe, summary, sound, release

p = argparse.ArgumentParser()
p.add_argument("names", nargs="+", choices=["lake", "compare", "director"])
args = p.parse_args()
mobile = release / "mobile"
mobile.mkdir(exist_ok=True)
for key in args.names:
    master = release / (key + ".mp4")
    out = mobile / master.name
    cinema = key != "compare"
    size = (1280, 544) if cinema else (960, 960)
    preview_size = (240, 102) if cinema else (240, 240)
    count = 528 if key == "director" else 240
    keys = [0, 240, 336, 432] if count == 528 else [0]
    subprocess.run(
        [
            "ffmpeg",
            "-nostdin",
            "-v",
            "error",
            "-y",
            "-i",
            str(master),
            "-map",
            "0:v",
            "-map",
            "0:a",
            "-vf",
            f"scale={size[0]}:{size[1]}:flags=lanczos,setsar=1",
            "-threads",
            "3",
            "-c:v",
            "libx264",
            "-preset",
            "medium",
            "-crf",
            "18",
            "-maxrate",
            "7200k",
            "-bufsize",
            "8M",
            "-pix_fmt",
            "yuv420p",
            "-colorspace",
            "bt709",
            "-color_trc",
            "bt709",
            "-color_primaries",
            "bt709",
            "-g",
            "96",
            "-force_key_frames",
            ",".join(str(k // 24) for k in keys),
            "-c:a",
            "copy",
            "-movflags",
            "+faststart",
            str(out),
        ],
        check=True,
    )
    info = probe(out, size, count)
    assert info["bytes"] < 24_000_000
    a = plane(master, *preview_size)
    b = plane(out, *preview_size)
    assert a.shape == b.shape
    info["decoded"] = summary(b, keys)
    delta = np.abs(b - a).mean((1, 2))
    assert delta.max() < 3
    info["max_frame_diff_vs_master"] = round(float(delta.max()), 3)
    assert np.array_equal(sound(master), sound(out))
    info["audio_identical_to_master"] = True
    out.with_suffix(".json").write_text(json.dumps(info, indent=2) + "\n")
    print(out.name, info["bytes"], count, "frames, audio OK", flush=True)
