"""Contact sheets for the exploratory angles and the camera corrections."""

from presentation import (
    base,
    paper,
    dark,
    accent,
    muted,
    put,
    scaled,
    original,
    Image,
    ImageDraw,
)
from hashlib import sha256
import csv

folder = base / "tests"


def audit(directory, n):
    rows = list(csv.DictReader((folder / directory / "times.csv").open()))
    assert len(rows) == n
    for r in rows:
        f = folder / directory / f"{int(r['frame']):04d}.png"
        assert sha256(f.read_bytes()).hexdigest() == r["sha256"]


def board(target, captions, images, rows):
    w, h = 1536, 326 * rows + 95
    panel = Image.new("RGB", (w, h), paper)
    d = ImageDraw.Draw(panel)
    for j, heading in enumerate(captions):
        put(d, 27 + 768 * j, 47, heading, 35, accent if j else dark)
    for i, f in enumerate(images):
        panel.paste(
            scaled(original(folder / f), 764, 322),
            (768 * (i % 2) + 2, 95 + (i // 2) * 326),
        )
    panel.save(folder / target, quality=93, subsampling=0)


if __name__ == "__main__":
    audit("06-framing", 9)
    audit("07-final", 7)
    labels = [
        "east-a",
        "east-b",
        "east-c",
        "west-a",
        "west-b",
        "west-c",
        "stairs-a",
        "stairs-b",
        "willow-a",
        "bridge-a",
        "bridge-b",
        "bridge-c",
    ]
    canvas = Image.new("RGB", (1670, 4 * 308 + 90), paper)
    d = ImageDraw.Draw(canvas)
    put(d, 27, 44, "长亭内外", 38)
    put(d, 250, 45, "十二个备选机位", 34, muted)
    put(d, 1640, 46, "05   /   试拍", 28, accent, "rm", False)
    for i, label in enumerate(labels):
        y = 90 + 308 * (i // 3)
        x = 556 * (i % 3) + 2
        canvas.paste(
            scaled(original(folder / "05-views" / (label + ".png")), 552, 235), (x, y)
        )
        put(d, x + 17, y + 266, f"{i+1:02d}     " + label, 26, accent, "lm", False)
    canvas.save(folder / "angles.jpg", quality=92, subsampling=0)
    board(
        "adjustments.jpg",
        ["第六轮   /   试镜", "第七轮   /   调整后"],
        [
            f"{name}/{idx:04d}.png"
            for idx in (96, 97, 146, 192, 240, 288)
            for name in ("06-framing", "07-final")
        ],
        6,
    )
