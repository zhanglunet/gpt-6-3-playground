# 上下天光 · 第三版

[下载 Blender 工程](lake.blend?raw=true) · [制作记录](PROCESS.md) · [试拍档案](tests/) · [素材来源](assets/) · [上一版](../v2/)

[![从水面望向上下天光](release/cover.jpg)](release/plate.png)

[3840 × 1632 原图](release/plate.png) · [动画关键帧](release/keyframes.jpg) · [三版同机位长图](release/three.jpg) · [局部细节](release/details.jpg) · [下载交互对照页](release/compare.html?raw=true)

对照页可在浏览器离线打开。选两版，移动分界线，点“屋瓦”“柳岸”“桥亭”和“倒影”查看细节。三张图均以 27 毫米焦距和 16∶9 画幅拍摄，正片采用宽画幅和变焦。

[原创配乐与环境声](release/score.flac?raw=true) · [单独听水声、风声和鸟鸣](release/ambience.flac?raw=true)

以 1744 年《圆明园四十景图咏》第八景为依据的三维推想。主楼、回廊、屋瓦、近岸树木和水面均在 Blender 中搭建。按 [第二版相机](../v2/release/camera.csv) 设置 240 帧、每秒 24 帧，使用 Cycles CPU 与 OpenImageDenoise。

工程已打包贴图。完整打开工程需 Blender 4.3 或兼容版本，推荐支持 OpenImageDenoise 的官方构建。若使用 Python 3.11，可在本目录安装 [依赖](tools/dependencies.txt)，再运行以下命令。

```bash
python tools/verify_assets.py
python tools/inspect_scene.py
python render.py 1 --size 960 408 --samples 6 --out work/preview
```

## 补拍工程

[摄影机路线图](release/plan.jpg) · [水亭](release/pavilion.jpg) · [长亭](release/gallery.jpg) · [石阶](release/landing.jpg)

[下载 close.blend](close.blend?raw=true) · [补拍机位](release/close-camera.csv) · [机位与链接核验](release/close-scene.json) · [选景和调整](tests/#加长版试拍) · [22 秒完整音轨](release/director-score.flac?raw=true)

将两个工程解压或下载到同一个文件夹，保留文件名。主工程 `lake.blend` 可独立打开，`close.blend` 从它读取楼、桥、天空、树木和水面，再加三个镜头。打开后拖动时间线，第 1 帧在水亭前，第 97 帧走进长亭，第 193 帧从湖上转向石阶。两个工程分别渲染，剪接时再配声。

```bash
python tools/inspect_extension.py
python render.py 97 --project close.blend --size 960 408 --samples 5 --out work/preview-close
```
