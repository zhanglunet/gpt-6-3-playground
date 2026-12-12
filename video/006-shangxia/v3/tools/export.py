"""Collect user-facing files and a portable Blender folder without redistributing the PNG sequence."""

from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
import os, shutil, argparse, hashlib

root = Path(__file__).resolve().parents[1]
release = root / "release"
p = argparse.ArgumentParser()
p.add_argument("destination", type=Path)
p.add_argument("--projects-only", action="store_true")
args = p.parse_args()
target = args.destination.resolve()
target.mkdir(exist_ok=True, parents=True)
assert not target.is_relative_to(root)


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def copy(f):
    out = target / f.name
    if not out.exists() or digest(out) != digest(f):
        shutil.copyfile(f, out)
    assert digest(out) == digest(f)


guide = """# 圆明园 · 上下天光　第三版

先解压整个文件夹，保留两个工程原来的文件名和相对位置。建议使用 Blender 4.3 官方构建。渲染器为 Cycles，需支持 OpenImageDenoise。

- lake.blend 是 10 秒湖面推进。主场景所用 23 张图已打包，时间线为 1 至 240 帧。
- close.blend 引用同目录下的 lake.blend。它包含 12 秒补拍内容，时间线为 1 至 288 帧。第 1、97、193 帧分别进入水亭、长亭和石阶镜头。
- 22 秒版本由两个工程依次渲染并剪接。每秒 24 帧。声音在视频编码时混入，Blender 时间线内没有音轨。score.flac 对应 10 秒单镜头，director-score.flac 对应 22 秒剪辑。
- 在 Blender 中按小键盘 0 切换相机视角，拖动时间线看运动。实体模式只显示简化色彩，按 F12 可渲染当前帧。高面数场景首次打开和刷新需要时间。
- plan.jpg 标出四段机位。camera.csv 对应第一段，close-camera.csv 对应后三段。工程单位、远岸地形、陈设和构件尺寸含推想。

画册和遗址照的来源、署名、CC BY-SA 3.0 许可与 Poly Haven 的 CC0 素材记录可在 GitHub 的制作档案查阅。

[制作档案](https://github.com/zhanglunet/gpt-6-3-playground/tree/main/video/006-shangxia/v3)
[画册与照片出处](https://github.com/zhanglunet/gpt-6-3-playground/blob/main/video/005-yuanmingyuan/ATLAS.md)
"""
files = [root / name for name in ("lake.blend", "close.blend")]
files += [
    release / name
    for name in (
        "plan.jpg",
        "camera.csv",
        "close-camera.csv",
        "score.flac",
        "director-score.flac",
    )
]
zip_path = target / "blender-projects.zip"
with ZipFile(zip_path.with_suffix(".tmp"), "w", compression=ZIP_STORED) as z:
    for f in files:
        copy(f)
        z.write(f, f.name)
    z.writestr("使用说明.md", guide)
    z.writestr("SHA256SUMS", "".join(digest(f) + "  " + f.name + "\n" for f in files))
with ZipFile(zip_path.with_suffix(".tmp")) as z:
    assert not z.testzip()
    assert all(hashlib.sha256(z.read(f.name)).hexdigest() == digest(f) for f in files)
os.replace(zip_path.with_suffix(".tmp"), zip_path)
print(zip_path, zip_path.stat().st_size)
if not args.projects_only:
    assert all(
        (release / (f + ".mp4")).exists() for f in ("lake", "compare", "director")
    )
    for f in release.iterdir():
        if f.suffix in [".jpg", ".png", ".mp4", ".html", ".flac"]:
            copy(f)
    copy(root / "tests/adjustments.jpg")
    print("Final media verified")
