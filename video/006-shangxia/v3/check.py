"""Verify raw hashes, sampling manifest, camera, encoded image order and stereo program."""

from pathlib import Path
import csv, hashlib, subprocess, json, statistics, argparse
import numpy as np
from PIL import Image

root = Path(__file__).resolve().parent
release = root / "release"
frames = root / "work/frames"


def sha(f):
    return hashlib.sha256(f.read_bytes()).hexdigest()


def media(path, args):
    return subprocess.check_output(
        ["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-i", str(path), *args, "-"]
    )


def plane(path, w, h):
    return (
        np.frombuffer(
            media(
                path,
                [
                    "-vf",
                    f"scale={w}:{h}:flags=area",
                    "-pix_fmt",
                    "gray",
                    "-f",
                    "rawvideo",
                ],
            ),
            dtype=np.uint8,
        )
        .reshape(-1, h, w)
        .astype("f")
    )


def sound(path):
    return np.frombuffer(media(path, ["-vn", "-f", "f32le"]), dtype="<f4").reshape(
        -1, 2
    )


def probe(path, target, frame_count):
    p = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-count_frames",
                "-show_entries",
                "stream=codec_name,width,height,pix_fmt,sample_rate,channels,r_frame_rate,nb_read_frames,duration,color_space,start_time",
                "-of",
                "json",
                str(path),
            ]
        )
    )
    v, a = p["streams"]
    assert (
        v["codec_name"],
        v["nb_read_frames"],
        v["r_frame_rate"],
        v["width"],
        v["height"],
        v["pix_fmt"],
        v["color_space"],
    ) == ("h264", str(frame_count), "24/1", *target, "yuv420p", "bt709")
    assert (a["codec_name"], a["channels"], int(a["sample_rate"])) == ("aac", 2, 48000)
    assert float(a["duration"]) == float(v["duration"]) == frame_count / 24
    assert float(a["start_time"]) == float(v["start_time"]) == 0.0
    raw = path.read_bytes()
    assert 0 < raw.index(b"moov") < raw.index(b"mdat")
    assert path.stat().st_size < 99_000_000
    pts = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-select_streams",
                "v:0",
                "-show_entries",
                "frame=best_effort_timestamp_time,key_frame",
                "-of",
                "json",
                str(path),
            ]
        )
    )["frames"]
    assert len(pts) == frame_count
    assert all(
        abs(float(r["best_effort_timestamp_time"]) - i / 24) < 0.000002
        for i, r in enumerate(pts)
    )
    keys = [i for i, r in enumerate(pts) if r["key_frame"]]
    if frame_count == 528:
        assert {0, 240, 336, 432}.issubset(keys)
    return dict(
        streams=p["streams"],
        presentation_times_checked=len(pts),
        keyframe_indices=keys,
        bytes=len(raw),
        sha256=hashlib.sha256(raw).hexdigest(),
    )


def sequence(folder, name, count, samples):
    byframe = {}
    with (folder / "times.csv").open() as fi:
        for row in csv.DictReader(fi):
            byframe[int(row["frame"])] = row
    assert sorted(byframe) == list(range(1, count + 1))
    orig = np.zeros((count, 102, 240), dtype="f")
    secs = []
    hashes = set()
    with (release / name).open("w") as fp:
        w = csv.DictWriter(fp, byframe[1].keys(), lineterminator="\n")
        w.writeheader()
        for k in range(1, count + 1):
            r = byframe[k]
            f = folder / f"{k:04d}.png"
            assert sha(f) == r["sha256"] and int(r["sample_limit"]) == samples
            assert [int(r["width"]), int(r["height"])] == [1920, 816]
            hashes.add(r["sha256"])
            secs.append(float(r["seconds"]))
            with Image.open(f) as im:
                assert im.size == (1920, 816) and im.mode == "RGB"
                orig[k - 1] = np.asarray(
                    im.convert("L").resize((240, 102), Image.Resampling.BOX)
                )
            w.writerow(r)
    assert len(hashes) == count and min(secs) > 0
    return orig, dict(
        distinct_frame_hashes=len(hashes),
        render_seconds_sum=round(sum(secs), 3),
        mean_s=round(statistics.mean(secs), 3),
        median_s=round(statistics.median(secs), 3),
        min_s=min(secs),
        max_s=max(secs),
    )


def summary(x, cuts):
    count = len(x)
    luminance = x.mean((1, 2))
    changes = np.abs(np.diff(x, axis=0)).mean((1, 2))
    small_hashes = {
        hashlib.sha256(frame.astype("u1").tobytes()).digest() for frame in x
    }
    assert len(small_hashes) == count, (len(small_hashes), count)
    assert 15 < luminance.min() and luminance.max() < 240 and changes.min() > 0.025
    takes = []
    for a, b in zip(cuts, cuts[1:] + [count]):
        dx = changes[a : b - 1]
        takes.append(
            dict(
                first_frame=a + 1,
                last_frame=b,
                min_step=round(float(dx.min()), 3),
                max_step=round(float(dx.max()), 3),
                median_step=round(float(np.median(dx)), 3),
                largest_step_after_frame=int(np.argmax(dx) + 1 + a),
            )
        )
    return dict(
        distinct_decoded_gray_thumbnails=len(small_hashes),
        lowest_luma=round(float(luminance.min()), 2),
        highest_luma=round(float(luminance.max()), 2),
        adjacent_frame_mean_abs_diff=takes,
        cuts_after_frames={str(k): round(float(changes[k - 1]), 3) for k in cuts[1:]},
    )


def compare_pixels(x, orig):
    # Pillow and FFmpeg use different grayscale transforms. Use frame averages, not identical pixels.
    error = np.abs(x - orig).mean((1, 2))
    assert error.max() < 6, error.max()
    return dict(
        max_frame_mean_luma_error_vs_png=round(float(error.max()), 3),
        mean_luma_error_vs_png=round(float(error.mean()), 3),
    )


def audio_check(path, reference, samples):
    mix = sound(path)
    assert len(mix) >= samples and np.isfinite(mix).all()
    peak = float(np.abs(mix).max())
    assert 0.1 < peak < 1
    score = sound(release / reference)
    assert score.shape == (samples, 2)
    corr = float(np.corrcoef(score.ravel(), mix[:samples].ravel())[0, 1])
    assert corr > 0.97, corr
    rms_series = (mix[:samples].reshape(-1, 24000, 2) ** 2).mean((1, 2)) ** 0.5
    assert rms_series.min() > 1e-4
    return dict(
        audio_match=round(corr, 6),
        peak_dbfs=round(20 * np.log10(peak), 3),
        quietest_half_second_dbfs=round(float(20 * np.log10(rms_series.min())), 3),
    )


def output(name, data):
    text = json.dumps(data, indent=2, ensure_ascii=False) + "\n"
    (release / name).write_text(text)
    print(text)


def verify():
    report = {}
    orig, report["render"] = sequence(frames, "render.csv", 240, 32)
    for name, size in [("plate.png", (3840, 1632)), ("matched.png", (1920, 1080))]:
        with Image.open(release / name) as im:
            assert im.size == size
            im.verify()
    for key, dims in [("lake", (1920, 816)), ("compare", (1280, 1280))]:
        path = release / (key + ".mp4")
        media_info = report[key] = probe(path, dims, 240)
        x = plane(path, 240, 102) if key == "lake" else plane(path, 320, 320)
        assert len(x) == 240
        decoded = media_info["decoded"] = summary(x, [0])
        if key == "lake":
            decoded.update(compare_pixels(x, orig))
        else:
            for version, band in [(2, x[:, 24:160, :]), (3, x[:, 184:320, :])]:
                ref = plane(
                    (
                        root.parent / "v2/release/lake.mp4"
                        if version == 2
                        else release / "lake.mp4"
                    ),
                    320,
                    136,
                )
                error = np.abs(band - ref).mean((1, 2))
                assert error.max() < 3, error.max()
                decoded[f"max_frame_mean_error_row{version}"] = round(
                    float(error.max()), 3
                )
        media_info["audio"] = audio_check(path, "score.flac", 480000)
    output("probe.json", report)
    return orig, report["render"]


def verify_long(master, opening):
    scene = json.loads((release / "close-scene.json").read_text())
    extra, render = sequence(
        root / "work/close", "close-render.csv", 288, scene["samples"]
    )
    orig = np.concatenate((master, extra))
    path = release / "director.mp4"
    report = probe(path, (1920, 816), 528)
    report.update(opening_render=opening, extra_render=render)
    report["total_render_seconds_sum"] = round(
        opening["render_seconds_sum"] + render["render_seconds_sum"], 3
    )
    x = plane(path, 240, 102)
    assert len(x) == 528
    report["decoded"] = summary(x, [0, 240, 336, 432])
    report["decoded"].update(compare_pixels(x, orig))
    dx = np.abs(np.diff(x, axis=0)).mean((1, 2))
    assert set(np.argsort(dx)[-3:] + 1) == {240, 336, 432}, np.argsort(dx)[-5:] + 1
    report["audio"] = audio_check(path, "director-score.flac", 1056000)
    output("director-probe.json", report)


if __name__ == "__main__":
    args = argparse.ArgumentParser()
    args.add_argument("--extended", action="store_true")
    full = args.parse_args().extended
    original, stats = verify()
    if full:
        verify_long(original, stats)
