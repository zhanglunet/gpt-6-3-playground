"""Plot the four XY camera paths onto a true orthographic render using the framing metadata."""

import shutil
import csv, json, math, hashlib
from PIL import Image, ImageDraw
from presentation import (
    out,
    work,
    put,
    dark,
    paper,
    accent,
    muted,
    scaled,
    original,
)


def read(which):
    with (out / which).open() as fp:
        return list(csv.DictReader(fp))


top = work if (work / "top.json").is_file() else out
meta = json.loads((top / "top.json").read_text())
assert hashlib.sha256((top / "top.png").read_bytes()).hexdigest() == meta["sha256"]
if top != out:
    for name in ("top.png", "top.json"):
        shutil.copyfile(top / name, out / name)
plate = original(top / "top.png")
W, H = plate.size
assert (W, H) == (2048, 1536) == tuple(meta["pixels"])
viewer = Image.new("RGB", (W, H + 533), paper)
viewer.paste(plate, (0, 146))
base_draw = ImageDraw.Draw(viewer)
put(base_draw, 62, 72, "上下天光", 63)
base_draw.line((355, 46, 355, 99), fill="#baa781", width=2)
put(base_draw, 407, 75, "四个镜头的路线", 48)
put(base_draw, W - 57, 76, "三维场景俯视图    /    每秒 24 帧", 34, muted, "rm", False)
long = read("camera.csv")
other = read("close-camera.csv")
assert len(long) == 240 and len(other) == 288
shots = [long] + [[r for r in other if int(r["take"]) == i] for i in (1, 2, 3)]
assert all(len(a) == 96 for a in shots[1:])


def point(x, y):
    return (
        W / 2 + (float(x) - meta["x"]) * W / meta["width"],
        H / 2 - (float(y) - meta["y"]) * W / meta["width"],
    )


zoom = 3
over = Image.new("RGBA", (W * zoom, H * zoom))
pen = ImageDraw.Draw(over)


def dot(p, r, fill, stroke=None, width=0):
    x, y = [k * zoom for k in p]
    rr = r * zoom
    pen.ellipse((x - rr, y - rr, x + rr, y + rr), fill, stroke, width=width * zoom)


def line(pts, c, n):
    pen.line(
        [(x * zoom, y * zoom) for x, y in pts], fill=c, width=n * zoom, joint="curve"
    )


def triangle(pts, fill):
    pen.polygon([(x * zoom, y * zoom) for x, y in pts], fill=fill)


def number(pos, n, c):
    x, y = pos
    dot(pos, 39, c, "#fffce8", 4)
    put(pen, x * zoom, (y - 1) * zoom, f"{n:02}", 34 * zoom, "white", "mm", False)


tracks = [
    ("湖面推进", "00—10 秒", "从湖面右前方下降，向主楼靠近。", (82, 10)),
    ("掠过水亭", "10—14 秒", "横移时，近处的檐角先越过主楼。", (81, 38)),
    ("穿过长亭", "14—18 秒", "把镜头放到人眼的高度，顺着廊桥走。", (-80, 57)),
    ("回到石阶", "18—22 秒", "从左前方靠近，最后对准楼下正门。", (-87, 24)),
]
ink = "#0f3a34"
colors = [accent, ink, ink, ink]
shade = "#0d2929"
for i, (rows, row) in enumerate(zip(shots, tracks)):
    points = [point(r["x"], r["y"]) for r in rows]
    x, y = points[0]
    xe, ye = points[-1]
    dx, dy = xe - points[-3][0], ye - points[-3][1]
    theta = math.atan2(dy, dx)
    c = colors[i]
    line(points, shade, 17)
    line(points, "#fffdeb", 12)
    line(points, c, 6)

    def tip(length, width):
        return [
            (xe + math.cos(theta) * length * 0.15, ye + math.sin(theta) * length * 0.15)
        ] + [
            (
                xe - length * math.cos(theta) + sg * width * math.sin(theta),
                ye - length * math.sin(theta) - sg * width * math.cos(theta),
            )
            for sg in (-1, 1)
        ]

    triangle(tip(35, 22), shade)
    triangle(tip(31, 18), "#fffdeb")
    triangle(tip(24, 12), c)
    offset = row[-1]
    pos = (x + offset[0], y + offset[1])
    line([pos, points[0]], "#fffdeb", 3)
    dot(points[0], 10, c, "#fffdeb", 4)
    number(pos, i + 1, c)
for word, x, y, dy in [
    ("长亭", -27, -9.2, 88),
    ("主楼", 0, 6.7, -75),
    ("水亭", 21, -12.5, 75),
]:
    px, py = point(x, y)
    line([(px, py), (px, py + dy)], paper, 3)
    dot((px, py), 5, paper)
    py += dy
    pen.rounded_rectangle(
        ((px - 66) * zoom, (py - 32) * zoom, (px + 66) * zoom, (py + 32) * zoom),
        radius=8 * zoom,
        fill="#102e2cde",
    )
    put(pen, px * zoom, py * zoom, word, 34 * zoom, paper, "mm")
key = scaled(over, W, H)
viewer.paste(key, (0, 146), key)
base_draw = ImageDraw.Draw(viewer)
for i, (label, stamp, notes, _) in enumerate(tracks):
    x = 98 + (i % 2) * 1000
    y = 146 + H + 77 + i // 2 * 135
    base_draw.ellipse((x - 36, y - 36, x + 36, y + 36), fill=colors[i])
    put(base_draw, x, y - 1, "%02d" % (i + 1), 34, "white", "mm", False)
    put(base_draw, x + 56, y - 14, label, 40)
    put(base_draw, x + 286, y - 11, stamp, 31, accent, "lm", False)
    put(base_draw, x + 56, y + 44, notes, 32, muted, "lm", False)
base_draw.line((51, H + 442, W - 51, H + 442), fill="#c8c8bb", width=2)
put(
    base_draw,
    59,
    H + 486,
    "圆点表示起点，箭头表示移动方向。前 10 秒单独成片，加长版保留四个镜头。",
    30,
    muted,
    "lm",
    False,
)
put(base_draw, W - 59, H + 486, "场景推想，未经测绘", 30, accent, "rm")
viewer.save(out / "plan.jpg", quality=93, subsampling=0)
print(out / "plan.jpg")
