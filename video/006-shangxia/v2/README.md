# 上下天光 · 后湖宽幅漫游

[第二版 MP4](release/lake.mp4?raw=true) · [Blender 工程](lake.blend?raw=true) · [3840 × 1632 静帧](release/plate.png) · [六帧预览](release/preview.jpg) · [制作日志](PROCESS.md)

[![第二版首帧](release/cover.jpg)](release/lake.mp4?raw=true)

从《圆明园四十景图咏》第八景出发，沿后湖向楼前石阶靠近。第二版延续第一版的布景，用枝叶、檐下斜撑、冷暖阴影和空气透视区分前后层次。仍是插画风格的三维推想，不能当作测绘或建筑复原依据。史料来源和使用许可见[第一版制作记录](../PROCESS.md)。

## 两种比较方式

[下载交互式对照页](release/compare.html?raw=true)，用浏览器打开后拖动分界线。页面自带两张图，支持方向键，不需要联网。也可[直接查看上下对照图](release/compare.jpg)。这里将机位、27 mm 焦距和 16∶9 画幅固定，便于检查物体本身的变化。

[第一版影片](../release/lake.mp4?raw=true)和[第二版影片](release/lake.mp4?raw=true)则保留各自的镜头设计。两版都用相同的配乐，时长 10 秒，24 fps。核对过两份相机表的 240 行，位置和角度逐帧相同，焦距不同。

| 版本 | 视频 | 焦距 | 叶片与光影 |
| --- | --- | --- | --- |
| [第一版](../) | 960 × 540 | 27 → 35 mm | 多面体树冠，按面设色 |
| 第二版 | 1280 × 544 | 26 → 29.3 mm | 枝叶分组，同组遮挡预计算，水面反射与实景共享雾色 |

## 复现

在完整仓库的独立副本中进入本目录。使用 Blender 4.3.2、FFmpeg、ImageMagick、Python 3 以及 numpy、scipy、Pillow 和 Noto Serif CJK。对照图用到父目录的首帧和摄影机表，配乐沿用父目录 sound.py。工程本身可单独下载并打开。

```bash
sha256sum -c SHA256SUMS
# 直接渲染已保存的场景并配乐
blender -b lake.blend -t 4 -a
bash encode.sh
# 或从零开始构建，覆盖本目录下已生成的同名文件
bash reproduce.sh
```

[build.py](build.py) 负责场景和镜头。[camera.py](camera.py) 导出[摄影机表](release/camera.csv)。[match.py](match.py) 与 [compare.py](compare.py) 生成固定视角对照。[still.sh](still.sh) 输出宽幅静帧。[encode.sh](encode.sh) 将 240 张 PNG 轻度降噪，编码为 H.264 并加入 48 kHz AAC 立体声。[check.py](check.py) 解码音画，检查时长、尺寸、帧数、画面重复与峰值。

## 验证

240 个 PNG 哈希均不同。完整解码后视频和音频均为 10.000 秒，未检出相邻重复帧或全黑帧，立体声峰值 −2.85 dBFS。Blender 逐帧用时累计 356.31 秒，均值 1.48 秒，中位数 1.39 秒。部分帧与静帧渲染并发，未计入建模、编码和上传时间。

[逐帧耗时与哈希](release/render.csv) · [媒体参数](release/probe.json) · [校验值](SHA256SUMS) · [公众号文章](../../../articles/wechat/astra-atlas.md)
