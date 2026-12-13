# 006　圆明园 · 上下天光

[第三版工程与制作过程](v3/) · [10 秒长镜头](v3/release/lake.mp4?raw=true) · [二、三版同步对照](v3/release/compare.mp4?raw=true) · [三版静帧](v3/release/three.jpg)

[第二版宽幅漫游与制作过程](v2/) · [同机位对照](v2/release/compare.jpg)

## 第一版

[观看 10 秒 MP4](release/lake.mp4?raw=true) · [4K 静帧](release/plate.png) · [六帧预览](release/preview.jpg) · [下载 Blender 工程](lake.blend?raw=true) · [三轮试拍与依据](PROCESS.md)

[![从湖面向上下天光移动](release/cover.jpg)](release/lake.mp4?raw=true)

沿用[前一部 97 秒短片](../005-yuanmingyuan/)研究的《圆明园四十景图咏》第八景，重新搭建一个局部三维场景。镜头从画面右前方下降，越过湖面，向主楼台阶靠近。采用简化的几何造型和设色，桥、亭、山林均为视觉推想，未做实地测绘。模型仅用于这一机位范围。

## 怎么查看

用 Blender 4.3.2 打开 lake.blend，切到相机视图，选择渲染预览，在时间线拖动 1 到 240 帧。模型按主楼、桥亭、秋林及湖面四组网格保存，材质使用顶点颜色和程序节点。没有外部贴图。音乐由脚本生成，在编码阶段混入。要单独改桥长或屋顶曲线，可以编辑 build.py 后重新生成，先备份手改工程。

[俯视图](release/plan.jpg) · [逐帧相机参数](release/camera.csv) · [每帧用时及 PNG 哈希](release/render.csv) · [媒体信息](release/probe.json) · [公众号文章](../../articles/wechat/astra-atlas.md)

## 云端复现

在本目录的独立副本中运行。重建会覆盖同名输出。原环境为 Linux、4 核 CPU 配额、16 GiB 内存，无可用独显。需要 Blender 4.3.2、FFmpeg 与 ffprobe、ImageMagick 的 convert、Noto Serif CJK 字体，以及 Python 3 的 numpy、scipy 和 Pillow。

```bash
# 先校验下载的文件
sha256sum -c SHA256SUMS

# 直接用现有工程渲染并配乐
blender -b lake.blend -t 4 -a
bash encode.sh

# 或从建模开始，依次输出工程、动画、静帧、机位图、声音与校验记录
bash reproduce.sh
```

| 文件 | 用途 |
| --- | --- |
| [build.py](build.py) | 生成网格、着色、水纹和逐帧相机运动 |
| [tests](tests/) | 留存前两轮脚本及试拍帧，在独立目录运行旧脚本可重看对应阶段 |
| [still.sh](still.sh) | 以 400% 尺寸单独渲染第 1 帧 |
| [overhead.py](overhead.py)、[diagram.py](diagram.py) | 读取相机轨迹，导出俯视图和带图例的机位图 |
| [sound.py](sound.py)、[encode.sh](encode.sh) | 合成原声、降噪、编码、导出六帧图与媒体参数 |
| [check.py](check.py) | 检查原始帧、逐帧解码视频、检查音频峰值与静帧尺寸 |

## 本次实测

动画共 240 帧，Blender 逐帧用时合计 293.59 秒，均值 1.22 秒，中位数 1.11 秒。逐帧核验 PNG 哈希均不同，成片完整解码后未发现相邻重复帧或全黑帧。H.264 视频 960 × 540、24 fps，AAC 立体声 48 kHz，峰值 −2.85 dBFS。音画均为 10.000 秒。

耗时取自 Blender 每帧日志，包含保存时间，部分帧与 4K 静帧和俯视图同时渲染。未计入写脚本、建模、试拍、编码与上传。硬件、软件版本和并发负载会影响用时及输出哈希。SHA256SUMS 用于核对原始下载。
