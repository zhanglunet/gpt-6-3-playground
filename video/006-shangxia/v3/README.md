# 上下天光 · 第三版

[下载 Blender 工程](lake.blend?raw=true) · [制作记录](PROCESS.md) · [试拍档案](tests/) · [素材来源](assets/) · [上一版](../v2/)

![第三版试拍](tests/04-wind/0001.png)

以 1744 年《圆明园四十景图咏》第八景为依据的三维推想。主楼、回廊、屋瓦、近岸树木和水面均在 Blender 中搭建。按 [第二版相机](../v2/release/camera.csv) 设置 240 帧、每秒 24 帧，使用 Cycles CPU 与 OpenImageDenoise。

工程已打包贴图。完整打开工程需 Blender 4.3 或兼容版本，推荐支持 OpenImageDenoise 的官方构建。若使用 Python 3.11，可在本目录安装 [依赖](tools/dependencies.txt)，再运行以下命令。

```bash
python tools/verify_assets.py
python tools/inspect_scene.py
python render.py 1 --size 960 408 --samples 6 --out work/preview
```
