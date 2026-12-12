"""Draw a plan sheet using camera coordinates exported from Blender."""

import csv
from PIL import Image, ImageDraw, ImageFont

paper = "#fcf6e6"
ink = "#173f3d"
route = "#aa3823"
font = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"


def label(x, y, t, size=30, c=ink, anchor="lm"):
    d.text(
        (x, y), t, font=ImageFont.truetype(font, size, index=2), fill=c, anchor=anchor
    )


canvas = Image.new("RGB", (1620, 1410), paper)
canvas.paste(Image.open("top.png"), (0, 160))
d = ImageDraw.Draw(canvas)
label(64, 76, "上下天光   /   后湖镜头路线", 52)
label(1550, 78, "BLENDER    ·    10 s    /    24 fps", 30, route, "rm")
with open("release/camera.csv") as f:
    rows = list(csv.DictReader(f))
points = [(810 + float(r["x"]) * 15, 400 - float(r["y"]) * 15) for r in rows]
for i in (0, 239):
    x, y = points[i]
    for j in range(0, 90, 2):

        def q(t):
            return (
                x + (810 + 60 * (1 - i / 239) - x) * t / 100,
                y + (430 - y) * t / 100,
            )

        d.line([q(j), q(j + 1)], ink, 3)
d.line(points, route, 10)
for i, dx, dy in [(0, 37, -1), (120, -44, 55), (239, -42, 0)]:
    x, y = points[i]
    r = rows[i]
    d.ellipse((x - 16, y - 16, x + 16, y + 16), paper, route, 7)
    label(
        x + dx,
        y + dy,
        ("起点" if i == 0 else "终点" if i == 239 else "5 秒")
        + "   /   "
        + str(round(float(r["lens_mm"])))
        + " mm",
        34,
        ink,
        "lm" if dx > 0 else "rm",
    )
for i in (60, 180):
    x, y = points[i]
    d.polygon([(x - 22, y - 15), (x + 6, y + 22), (x + 23, y - 4)], route)
for x, y, t in [(405, 590, "长亭"), (1125, 640, "方亭"), (809, 556, "石阶")]:
    label(x, y, t, 33, ink, "mm")
label(
    60,
    1350,
    "实线为摄影机运动，虚线为视线。图中仅展示取景范围附近的模型，非历史测绘图。",
    29,
)
canvas.save("release/plan.jpg", quality=94)
