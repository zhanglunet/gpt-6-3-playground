"""Build a publication package without changing the public article or publishing it."""

from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
import argparse, re, shutil

repo = Path(__file__).resolve().parents[4]
src = repo / "articles/wechat/astra-atlas.md"
p = argparse.ArgumentParser()
p.add_argument("outdir", type=Path)
args = p.parse_args()
args.outdir.mkdir(parents=True, exist_ok=True)
md = src.read_text()
assert "长沙" not in md and "西园北里" not in md and "待逐帧核验" not in md
shutil.copyfile(src, args.outdir / src.name)


def build(filename, with_video):
    local = md
    with ZipFile(args.outdir / filename, "w", compression=ZIP_STORED) as z:
        for i, url in enumerate(
            re.findall(
                r"!\[[^\]]*\]\((https://raw.githubusercontent\.com/[^)]+)\)", md
            ),
            1,
        ):
            image = repo / ("video/" + url.split("/video/", 1)[1])
            assert image.is_file() and image.resolve().is_relative_to(repo)
            name = f"images/{i:02d}-{image.name}"
            z.write(image, name)
            local = local.replace("](" + url + ")", "](" + name + ")")
        # The overhead diagram is linked from the text rather than embedded.
        for url in re.findall(
            r"\]\((https://raw\.githubusercontent\.com/[^)]+/video/006-shangxia/v3/release/plan\.jpg)\)",
            local,
        ):
            name = "images/v3-plan.jpg"
            z.write(repo / "video/006-shangxia/v3/release/plan.jpg", name)
            local = local.replace("](" + url + ")", "](" + name + ")")
        for url in sorted(
            set(
                re.findall(
                    r"\]\((https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/main/video/006-shangxia/[^)]*)\)",
                    local,
                )
            )
        ):
            path = repo / ("video/" + url.split("/video/", 1)[1])
            assert path.is_file() and path.resolve().is_relative_to(repo)
            if path.suffix == ".mp4" and not with_video:
                continue
            folder = path.parent.parent.name
            folder = folder if folder in ["v2", "v3"] else "v1"
            label = folder + "-" + path.name
            z.write(path, label)
            local = local.replace(url, label)
        assert "![" in local and "](https://raw.githubusercontent.com" not in "\n".join(
            line for line in local.splitlines() if line.startswith("![")
        )
        z.writestr(src.name, local)
        note = """# 上下天光 · 公众号排版说明

打开 astra-atlas.md 阅读。图片按正文顺序存放在 images 文件夹里。发布前，请把图片上传到公众号素材库，保留图注与来源。网页中显示的链接不会自动变成公众号原生播放器。

v3-compare.html 是独立交互页，下载到本地浏览器即可拖动查看。公众号正文可使用三版静帧图。建议把“阅读原文”设为 https://astra-atlas-zhanglunet.pages.dev/ 。文章已区分范例库介绍和仓库中的制作实验。

"""
        if with_video:
            note += """## 视频文件

v1-lake.mp4 与 v2-lake.mp4 是前两版。v3-lake.mp4 为第三版 10 秒原片，v3-compare.mp4 上下同步播放第二、三版。若正文只放一个视频，建议放同步对照，读者更容易看出差异。请按需要在公众号编辑器插入本地文件。

"""
            if "v3-director.mp4" in z.namelist():
                note += "v3-director.mp4 为 22 秒加长版，包含完整的 10 秒湖面镜头，可放在“走进长亭”一节。若已插入加长版，10 秒原片可以保留为文内链接。\n"
        z.writestr("排版说明.md", note)
    with ZipFile(args.outdir / filename) as z:
        assert not z.testzip()
        assert len(z.namelist()) == len(set(z.namelist()))
        text = z.read(src.name).decode()
        for link in re.findall(r"\]\(([^)]+)\)", text):
            if not link.startswith(("https:", "http:", "#")):
                assert link in z.namelist(), link
        print(filename, len(z.namelist()), "files")


build("astra-wechat-images.zip", False)
build("astra-wechat.zip", True)
