"""Assemble comparison plates and a self-contained interactive viewer. Uses final Blender stills."""

from pathlib import Path
import io, base64, shutil, argparse
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache

base = Path(__file__).resolve().parents[1]
out = base / "release"
work = base / "work"
paper = "#f7f3e9"
dark = "#173f37"
accent = "#a34833"
muted = "#56675e"


@lru_cache
def font(size, serif=True):
    path = "NotoSerifCJK-Bold.ttc" if serif else "NotoSansCJK-Regular.ttc"
    return ImageFont.truetype("/usr/share/fonts/opentype/noto/" + path, size, index=2)


def put(d, x, y, s, size=28, color=dark, anchor="lm", serif=True):
    d.text((x, y), s, font=font(size, serif), fill=color, anchor=anchor)


def original(p):
    with Image.open(p) as im:
        return im.convert("RGB")


def scaled(img, w, h):
    return img.resize((w, h), Image.Resampling.LANCZOS)


def plate():
    shutil.copyfile(work / "plate/0001.png", out / "plate.png")
    a = original(out / "plate.png")
    assert a.size == (3840, 1632)
    scaled(a, 1536, 653).save(out / "cover.jpg", quality=94, subsampling=0)


def viewer():
    shutil.copyfile(work / "matched/0001.png", out / "matched.png")
    images = [
        scaled(original(base.parent / "release/plate.png"), 1920, 1080),
        original(base.parent / "v2/release/matched.png"),
        original(out / "matched.png"),
    ]
    assert all(p.size == (1920, 1080) for p in images)
    html = (base / "tools/compare.template.html").read_text()
    for img, key in zip(images, ["ONE", "TWO", "THREE"]):
        data = io.BytesIO()
        img.save(data, "JPEG", quality=94, subsampling=0, optimize=True)
        html = html.replace(
            "@" + key + "@",
            "data:image/jpeg;base64," + base64.b64encode(data.getvalue()).decode(),
        )
    (out / "compare.html").write_text(html)
    # A mobile-friendly plate for editorial use.
    card = Image.new("RGB", (1152, 3 * 732), paper)
    draw = ImageDraw.Draw(card)
    for i, (pic, title) in enumerate(
        zip(
            images,
            ["搭出楼与两座水亭", "分开枝叶，拉开远近", "让屋瓦、柳条和水面接住阳光"],
        )
    ):
        y = 732 * i
        put(draw, 30, y + 39, "第" + "一二三"[i] + "版", 32, accent)
        draw.line((151, y + 22, 151, y + 60), fill="#bfb5a3", width=2)
        put(draw, 186, y + 40, title, 32)
        put(draw, 1114, y + 42, "27 mm  /  16∶9", 23, muted, "rm", False)
        card.paste(scaled(pic, 1152, 648), (0, y + 84))
    card.save(out / "three.jpg", quality=93, subsampling=0)
    # Four matched crops from versions 2 and 3.
    regions = [
        ("屋瓦", 0.461, 0.357),
        ("柳岸", 0.264, 0.436),
        ("水亭", 0.722, 0.535),
        ("倒影", 0.457, 0.716),
    ]
    canvas = Image.new("RGB", (1440, 4 * 302 + 96), paper)
    d = ImageDraw.Draw(canvas)
    put(d, 40, 43, "局部对读", 39)
    put(d, 451, 45, "第二版", 32, muted, "mm")
    put(d, 1101, 45, "第三版", 32, accent, "mm")
    for j, (label, x, y) in enumerate(regions):
        cy = 96 + 302 * j
        put(d, 30, cy + 139, label, 29, accent)
        for k, pic in enumerate(images[1:]):
            x0 = int(x * 1920 - 249)
            y0 = int(y * 1080 - 110)
            canvas.paste(
                scaled(pic.crop((x0, y0, x0 + 498, y0 + 220)), 640, 283),
                (131 + k * 650, cy),
            )
    canvas.save(out / "details.jpg", quality=94, subsampling=0)


def labels():
    # The two cinematic rows run at 24 fps. Headers never cover image pixels.
    titles = [("第二版", "程序设色", "02"), ("第三版", "自然光与材质", "03")]
    for j, (version, subtitle, num) in enumerate(titles):
        row = Image.new("RGB", (1280, 96), paper)
        d = ImageDraw.Draw(row)
        put(d, 34, 47, version, 37, accent)
        d.line((178, 25, 178, 71), fill="#948c79", width=2)
        put(d, 213, 47, subtitle, 35)
        put(
            d,
            1246,
            48,
            "圆明园  ·  上下天光      /      同机位",
            26,
            muted,
            "rm",
            False,
        )
        row.save(work / ("title" + num + ".png"))


def contact():
    # Three production frames rather than denoiser tests.
    board = Image.new("RGB", (1280, 3 * 608), paper)
    d = ImageDraw.Draw(board)
    for i, (frame, section) in enumerate(
        [(1, "水亭与曲桥"), (120, "沿曲桥望向主楼"), (240, "石阶与露台")]
    ):
        y = i * 608
        put(d, 31, y + 30, section, 28)
        put(d, 1247, y + 30, f"{frame:03d}  /  240", 23, accent, "rm", False)
        board.paste(
            scaled(original(work / "frames" / f"{frame:04d}.png"), 1280, 544),
            (0, y + 64),
        )
    board.save(out / "keyframes.jpg", quality=94, subsampling=0)


def director():
    """Four timestamps from the final uncompressed render, placed in reading order."""
    board = Image.new("RGB", (1280, 4 * 621), paper)
    d = ImageDraw.Draw(board)
    for i, (directory, frame, timecode, section) in enumerate(
        [
            ("frames", 25, "00∶01", "湖面推进"),
            ("close", 25, "00∶11", "掠过水亭"),
            ("close", 109, "00∶14.5", "穿过长亭"),
            ("close", 283, "00∶21.75", "回到石阶"),
        ]
    ):
        y = i * 621
        put(d, 31, y + 37, f"0{i+1}", 27, accent, "lm", False)
        d.line((92, y + 18, 92, y + 58), fill="#c4bbab", width=2)
        put(d, 119, y + 37, section, 34)
        put(d, 1247, y + 37, timecode, 27, muted, "rm", False)
        board.paste(
            scaled(original(work / directory / f"{frame:04d}.png"), 1280, 544),
            (0, y + 77),
        )
    board.save(out / "director-shots.jpg", quality=94, subsampling=0)
    close_stills()


def close_stills():
    for f, label in [(1, "pavilion"), (97, "gallery"), (288, "landing")]:
        scaled(original(work / "close" / f"{f:04d}.png"), 1536, 653).save(
            out / (label + ".jpg"), quality=95, subsampling=0
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("modes", nargs="*", default=["plate", "viewer", "labels", "contact"])
    for name in p.parse_args().modes:
        {
            "plate": plate,
            "viewer": viewer,
            "labels": labels,
            "contact": contact,
            "director": director,
            "close-stills": close_stills,
        }[name]()
