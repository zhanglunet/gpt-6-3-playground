from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import subprocess as sp, numpy as np

W, H = 1280, 720
root = Path(__file__).resolve().parent
folder = root.parent / "art"
a, b = [
    Image.open(folder / ("v08-" + x + ".png")).convert("RGB")
    for x in ["street", "neighbors"]
]
bg = (21, 32, 30)
gold = (224, 182, 121)
iv = (249, 244, 228)


def panel(color=bg):
    return Image.new("RGB", (W, H), color)


def txt(im, x, y, msg, size, fg=iv, style="Serif", space=0):
    font = ImageFont.truetype(
        "/usr/share/fonts/opentype/noto/Noto" + style + "CJK-Regular.ttc", size, index=2
    )
    d = ImageDraw.Draw(im)
    for ch in msg:
        d.text((x, y), ch, font=font, fill=fg, anchor="lm")
        x += font.getlength(ch) + space


def line(im, x, y, w):
    ImageDraw.Draw(im).rectangle((x, y, x + w, y + 2), fill=gold)


def frame(im, w, h, cy=0.5, zoom=1):
    width = min(im.width, im.height * w / h) / zoom
    height = width * h / w
    x = (im.width - width) / 2
    y = (im.height - height) * cy
    return im.resize(
        (w, h), Image.Resampling.BICUBIC, box=(x, y, x + width, y + height)
    )


def video(start, duration, w, h, crop):
    file = str(root / "clips" / f"{start}.mkv")
    cmd = [
        "ffmpeg",
        "-loglevel",
        "error",
        "-i",
        file,
        "-vf",
        crop + f"scale={w}:{h}:flags=lanczos,setsar=1",
        "-frames:v",
        str(duration * 25),
        "-pix_fmt",
        "rgb24",
        "-f",
        "rawvideo",
        "-",
    ]
    p = sp.Popen(cmd, stdout=sp.PIPE)
    for i in range(duration * 25):
        yield Image.frombytes("RGB", (w, h), p.stdout.read(w * h * 3))
    assert p.wait() == 0


enc = sp.Popen(
    [
        "ffmpeg",
        "-loglevel",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1280x720",
        "-r",
        "25",
        "-i",
        "-",
        "-i",
        str(root / "build/track.wav"),
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "16",
        "-pix_fmt",
        "yuv420p",
        "-c:a",
        "aac",
        "-b:a",
        "192k",
        "-movflags",
        "+faststart",
        str(root / "build/xiyuan.mp4"),
    ],
    stdin=sp.PIPE,
)
black = panel((0, 0, 0))


def send(im, f=1):
    enc.stdin.write((Image.blend(black, im, max(0, f)) if f < 1 else im).tobytes())


def fade(i, n):
    return min(1, i / n)


mask = Image.fromarray(
    np.tile(
        np.interp(np.arange(W), [0, 340, 860, 1279], [201, 157, 38, 0]).astype("uint8"),
        (H, 1),
    )
)
for i in range(125):
    im = Image.composite(
        panel(), frame(a, W, H, 0.53 - i * 0.00043, 1.01 + i * 0.00034), mask
    )
    ti = im.copy()
    txt(ti, 94, 200, "长 沙    /    一 九 八 五", 21, gold, "Sans", 2)
    line(ti, 95, 250, 72)
    txt(ti, 86, 334, "西园北里", 88, iv, "Serif", 10)
    txt(ti, 95, 451, "记忆里的回家路", 33, iv, "Serif", 6)
    txt(ti, 95, 650, "影像札记     ·     旧照 AI 上色", 17, iv, "Sans", 1)
    send(Image.blend(im, ti, fade(i, 23)), min(fade(i, 15), fade(125 - i, 12)))
for i, im in enumerate(video(31.32, 4, W, H, "")):
    send(im, min(fade(i, 8), fade(100 - i, 9)))
card = panel()
txt(card, 103, 145, "西园北里   /   旧照", 23, gold, "Sans", 3)
line(card, 103, 190, 56)
for j, t in enumerate(
    ["巷子只够一辆小车通过。", "一边是周南中学的高墙，", "另一边，住着好几户人家。"]
):
    txt(card, 100, 286 + j * 65, t, 34)
txt(card, 103, 568, "据住户回忆", 21, gold)
txt(card, 103, 632, "右图源自央视《消费主张》所示旧照，拍摄年份未详。", 17, iv, "Sans")
card.paste(a.resize((540, 720), Image.Resampling.LANCZOS), (740, 0))
for i in range(150):
    send(card, min(fade(i, 12), fade(150 - i, 12)))


def inset(src, x):
    im = panel()
    im.paste(src, (0, 0))
    txt(im, 910, 140, "长 沙 岁 月", 20, gold, "Sans", 3)
    line(im, 910, 185, 54)
    for j, t in enumerate(x):
        txt(im, 910, 285 + j * 58, t, 31)
    txt(im, 910, 607, "央视纪录片  /  下集", 18, gold, "Sans")
    txt(im, 910, 647, "老长沙街景，具体地点待考", 17, iv, "Sans")
    return im


for start, dur, words in [
    (1204, 7, ["麻石板上，", "日头照得晃眼。"]),
    (918, 4, ["走到门边，", "脚步就慢了。"]),
    (1216.24, 6, ["门口晒着辣椒，", "竹椅摆到了巷里。"]),
]:
    for i, src in enumerate(
        video(start, dur, 858, 546, "crop=478:304:0:0,eq=gamma=1.08,")
    ):
        im = inset(Image.new("RGB", (858, 720), bg), words)
        im.paste(src, (0, 87))
        send(im, fade(i, 10) if start == 1204 else 1)
last = None
for i, src in enumerate(video(1253, 8, 960, 720, "eq=gamma=1.07,")):
    im = panel()
    im.paste(src, (160, 0))
    txt(im, 38, 61, "实拍", 21, gold)
    txt(im, 38, 97, "央视", 16)
    send(im)
    last = src
still = frame(b, 960, 720)
for i in range(150):
    im = panel()
    im.paste(Image.blend(last, still, fade(i, 29)), (160, 0))
    txt(im, 38, 61, "复原", 21, gold)
    txt(im, 38, 97, "AI", 16)
    send(im, fade(150 - i, 22))
end = panel()
txt(end, 105, 135, "十八号", 53, iv, "Serif", 9)
line(end, 106, 207, 67)
txt(end, 105, 284, "推开门，就是小院。房子都在后面，门这边楼上有个天台。", 31)
txt(end, 105, 350, "据住户口述整理", 21, gold)
for j, t in enumerate(
    [
        "影像来源    央视《消费主张》长沙·西园北里  /  《一个人和一座城市》长沙岁月（下）",
        "两幅复原图由 AI 补绘。片中影像均未确认为 1985 年的西园北里 18 号。",
        "配乐与环境声为后期合成。",
    ]
):
    txt(end, 105, 506 + j * 43, t, 20, iv, "Sans")
for i in range(150):
    send(end, min(fade(i, 13), fade(150 - i, 18)))
enc.stdin.close()
assert enc.wait() == 0
