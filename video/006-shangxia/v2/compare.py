"""Make a self-contained before/after viewer and a WeChat-friendly figure."""

import base64, io
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

photos = []
for f in ("../release/plate.png", "release/matched.png"):
    with Image.open(f) as src:
        photos.append(src.convert("RGB").resize((1920, 1080), Image.Resampling.LANCZOS))
sheet = Image.new("RGB", (1280, 1600), "#fbf5e7")
draw = ImageDraw.Draw(sheet)
font = "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc"
for i, (pic, title) in enumerate(
    zip(
        photos,
        [
            "第一版    /    整块树冠与平涂设色",
            "第二版    /    分枝叶簇、侧光与远山薄雾",
        ],
    )
):
    draw.text(
        (36, 800 * i + 38),
        title,
        font=ImageFont.truetype(font, 32, index=2),
        fill="#183d39",
        anchor="lm",
    )
    sheet.paste(pic.resize((1280, 720), Image.Resampling.LANCZOS), (0, 800 * i + 80))
sheet.save("release/compare.jpg", quality=93)


def url(pic):
    data = io.BytesIO()
    pic.save(data, format="JPEG", quality=94)
    return "data:image/jpeg;base64," + base64.b64encode(data.getvalue()).decode()


html = """<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>上下天光 · 同机位对照</title>
<style>
*{box-sizing:border-box} body{margin:0 auto;width:min(96%,1280px);background:#faf6ea;color:#213d39;font:16px/1.65 system-ui}
header{display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:8px;margin:22px 0 12px}h1{font:700 clamp(22px,3vw,34px) serif;margin:0}
small{color:#705332}figure{margin:0;position:relative;aspect-ratio:16/9;--cut:50%}
img{width:100%;display:block;position:absolute}#old{clip-path:inset(0 calc(100% - var(--cut)) 0 0)}
i{position:absolute;left:var(--cut);height:100%;border-left:2px solid white;pointer-events:none;filter:drop-shadow(0 1px 3px #263b3e)}
i:after{content:'◀  ▶';font:13px system-ui;white-space:pre;position:absolute;top:50%;left:0;transform:translate(-50%,-50%);padding:10px;border-radius:22px;background:white}
input{position:absolute;width:100%;height:100%;opacity:0;margin:0;cursor:ew-resize;touch-action:pan-y}
figure:focus-within{outline:3px solid #ad5533}
nav{margin-top:16px;display:flex;gap:8px;justify-content:center}
button{padding:8px 18px;font:inherit;color:inherit;border:1px solid #c1beac;background:none;cursor:pointer;border-radius:5px}
button:hover{background:#eee6cb}p{text-align:center;margin:12px auto;font-size:15px}
</style><header><h1>上下天光 · 同机位对照</h1><small>后湖视角　/　27 mm　/　16∶9</small></header>
<figure id="view"><img alt="第二版" src="NEWURL"><img id="old" alt="第一版" src="OLDURL"><i></i>
<input type="range" min="0" max="100" step="0.1" value="50" aria-label="第一版可见比例" id="slide"></figure>
<nav><button data-cut="100">第一版</button><button data-cut="50">左右对照</button><button data-cut="0">第二版</button></nav>
<p>左为第一版，右为第二版。拖动分界线，看看檐下的斜撑、树冠和水里的倒影。</p>
<script>
const slider=document.querySelector('#slide');
function show(){document.querySelector('#view').style.setProperty('--cut',slider.value+'%')}
slider.oninput=show;
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{slider.value=b.dataset.cut;show()});
show()
</script></html>"""
Path("release/compare.html").write_text(
    html.replace("NEWURL", url(photos[1])).replace("OLDURL", url(photos[0])),
    encoding="utf-8",
)
