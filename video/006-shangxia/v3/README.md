# 上下天光 · 第三版

[首页播放两部影片](https://astra-atlas-zhanglunet.pages.dev/#shangxia) · [10 秒长镜头](release/lake.mp4?raw=true) · [同步播放第二版与第三版](release/compare.mp4?raw=true) · [六帧预览](release/preview.jpg) · [公众号文章](../../../articles/wechat/astra-atlas.md)

手机观看　[10 秒原镜头](release/mobile/lake.mp4?raw=true) · [同步对照](release/mobile/compare.mp4?raw=true)

[下载主工程 lake.blend](lake.blend?raw=true) · [制作记录](PROCESS.md) · [试拍档案](tests/) · [素材来源](assets/) · [上一版](../v2/)

[![从水面望向上下天光](release/cover.jpg)](release/lake.mp4?raw=true)

[3840 × 1632 原图](release/plate.png) · [动画关键帧](release/keyframes.jpg) · [第 120 帧](release/key-mid.jpg) · [第 180 帧](release/key-180.jpg) · [三版同机位长图](release/three.jpg) · [局部细节](release/details.jpg) · [下载交互对照页](release/compare.html?raw=true)

对照页可在浏览器离线打开。选两版，移动分界线，点“屋瓦”“柳岸”“桥亭”和“倒影”查看细节。三张图均以 27 毫米焦距和 16∶9 画幅拍摄，正片采用宽画幅和变焦。

[原创配乐与环境声](release/score.flac?raw=true) · [单独听水声、风声和鸟鸣](release/ambience.flac?raw=true)

[主工程与补拍工程 ZIP](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/blender-projects.zip) · [240 帧原始 PNG](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/lake-frames.zip) · [公众号完整包](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/astra-wechat.zip) · [素材下载与校验](../../../ARCHIVE.md)

## 主工程与快速试拍

以 1744 年《圆明园四十景图咏》第八景为依据的三维推想。主楼、回廊、屋瓦、近岸树木和水面均在 Blender 中搭建。按 [第二版相机](../v2/release/camera.csv) 设置 240 帧、每秒 24 帧，使用 Cycles CPU 与 OpenImageDenoise。

工程已打包贴图。完整打开工程需 Blender 4.3 或兼容版本，推荐支持 OpenImageDenoise 的官方构建。若使用 Python 3.11，可在本目录安装 [依赖](tools/dependencies.txt)，再运行以下命令。

```bash
python tools/verify_assets.py
python tools/inspect_scene.py
python render.py 1 --size 960 408 --samples 6 --out work/preview
```

## 补拍工程

正片与同步对照各为 10 秒，首页嵌入两部影片原有的手机版 MP4。22 秒加长剪辑已停止补拍，尚未合成。下方是补拍静帧、镜头设计和独立音轨。[断点清单](tests/extension-progress.csv)与[续算说明](PROCESS.md)已归档。

[摄影机路线图](release/plan.jpg) · [水亭](release/pavilion.jpg) · [长亭](release/gallery.jpg) · [石阶](release/landing.jpg)

[下载 close.blend](close.blend?raw=true) · [补拍机位](release/close-camera.csv) · [机位与链接核验](release/close-scene.json) · [选景和调整](tests/#加长版试拍) · [22 秒完整音轨](release/director-score.flac?raw=true)

将两个工程解压或下载到同一个文件夹，保留文件名。主工程 `lake.blend` 可独立打开，`close.blend` 从它读取楼、桥、天空、树木和水面，再加三个镜头。打开后拖动时间线，第 1 帧在水亭前，第 97 帧走进长亭，第 193 帧从湖上转向石阶。两个工程分别渲染，剪接时再配声。

```bash
python tools/inspect_extension.py
python render.py 97 --project close.blend --size 960 408 --samples 5 --out work/preview-close
```


## 怎样比较

| 文件 | 画面 | 怎么看 |
| --- | --- | --- |
| [lake.mp4](release/lake.mp4?raw=true) | 1920 × 816，240 帧 | 从右前方看楼，逐渐向左靠近。沿用第二版的 240 组位置、方向和焦距。 |
| [compare.mp4](release/compare.mp4?raw=true) | 1280 × 1280，240 帧 | 上面是第二版，下面是第三版，时间与运动同步。两行标签在各自画幅外。 |

所有影片均为每秒 24 帧的 H.264，配 AAC 48 kHz 立体声。若 GitHub 打开的是文件介绍页，点击下载后播放。所有声音由 [score.py](score.py) 合成并在编码阶段混入，两个工程中都没有音轨。

[镜头参数](release/camera.csv) · [工程核验](release/scene.json) · [主镜头逐帧记录](release/render.csv) · [音画核验](release/probe.json) · [两张静帧记录](release/stills.csv)

## 从源码重建

在完整仓库的独立副本里切换到本目录。使用 Linux、Python 3.11 和支持 OpenImageDenoise 的 bpy 4.3.0。还需 FFmpeg 与 ffprobe（本次用 7.1.5，含 libx264）、Bash、patch，以及 Noto Serif CJK Bold 和 Noto Sans CJK Regular 字体。制图脚本按 Debian 的 /usr/share/fonts/opentype/noto/ 目录寻找字体。

```bash
sha256sum -c SHA256SUMS
python3.11 -m venv work/venv
source work/venv/bin/activate
python -m pip install -r tools/dependencies.txt

# 核对 26 份源素材及已打包的 23 张图片
python tools/verify_assets.py
python tools/inspect_scene.py
python tools/inspect_extension.py

# 从脚本重建主场景、静帧、对照页和两个 10 秒视频，再逐帧核对
bash reproduce.sh
```

渲染脚本按帧输出 PNG，先写临时文件再改名。中断后如果工程、分辨率和采样参数未变，可以用下列命令续算。重建工程、编码和生成清单会覆盖相应同名文件，先另存手工修改。

```bash
python render.py 1-240 --resume
bash encode.sh
python check.py
```

`render.py --resume` 依据文件存在与否跳过已输出帧。若已更改模型或渲染参数，请重新渲染整组。编码前需要完整的 240 张主镜头 PNG，逐帧核验还需要 release 下的两张独立静帧。脚本还会读取第一版的高分辨率首帧、第二版的机位表、静帧和成片。逐帧原图保留在云端工作目录，仓库记录每一帧的时间与 SHA-256。硬件、版本和并行负载会影响用时与文件哈希。

[试拍复现方法](tests/) · [历史图源和使用许可](PROCESS.md) · [素材清单](assets/) · [本次发布文件哈希](SHA256SUMS)

想重新生成图文稿的本地素材包，可执行 `python tools/wechat_pack.py work/article`。本地稿会把图片替换为相对路径，仓库中的文章保留公开链接。


## 其他文件

[五秒试映](tests/first-5s.mp4?raw=true)取自主镜头开头，配乐有单独的淡出。用 `bash tools/preview.sh` 可以重做试映。

[手机播放文件](release/mobile/)由 [mobile.py](tools/mobile.py) 从核验过的高清成片生成，保持原始帧率和同一条 AAC 音轨。每段旁边的 JSON 记录尺寸、音画长度、时间戳、画面比对与文件校验。执行 `python tools/mobile.py lake compare` 即可重新生成两条 10 秒手机视频。

[PNG 备份脚本](tools/archive_frames.py)可在已渲染的目录中使用。例如执行 `python tools/archive_frames.py /tmp/lake-frames.zip`，按已归档的 render.csv 逐帧核对并原样打包。三版 PNG 备份由同一仓库的 [Git LFS 素材分支](https://github.com/zhanglunet/gpt-6-3-playground/tree/shangxia-v3-files)保存，可以按版本单独下载。
