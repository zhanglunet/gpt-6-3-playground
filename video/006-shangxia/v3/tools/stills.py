"""Match the two full-size rendered stills to the original records, including the PNG hash."""

import csv, hashlib
from pathlib import Path
from PIL import Image

base = Path(__file__).resolve().parents[1]
release = base / "release"
with (release / "stills.csv").open("w") as fp:
    writer = None
    for name, w, h, lens, limit in [
        ("plate", 3840, 1632, 26, 36),
        ("matched", 1920, 1080, 27, 32),
    ]:
        with (base / "work" / name / "times.csv").open() as fi:
            row = list(csv.DictReader(fi))[-1]
        assert row["frame"] == "1" and list(
            map(int, [row["width"], row["height"], row["sample_limit"]])
        ) == [w, h, limit]
        path = release / (name + ".png")
        assert hashlib.sha256(path.read_bytes()).hexdigest() == row["sha256"]
        with Image.open(path) as im:
            assert im.size == (w, h) and im.mode == "RGB"
            im.verify()
        data = dict(file=path.name, lens_mm=lens, **row)
        if not writer:
            writer = csv.DictWriter(fp, data.keys(), lineterminator="\n")
            writer.writeheader()
        writer.writerow(data)
        print(path.name, row["seconds"], row["sha256"])
