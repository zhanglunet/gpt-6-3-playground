# 牛津大学 · 屋顶与街道

[观看竖屏短片](release/oxford.mp4?raw=true) · [五段实拍的作者与来源](sources.md)

![从牛津的屋顶走到桥下，再看向图书馆的穹顶](release/preview.jpg)

34 秒，1080 × 1920，30 fps。摄影师在不同时间拍下了这五段影像。素材于 2025 至 2026 年发布，具体拍摄日期未核实。片中保留原有镜头运动，调整了明暗和饱和度，加入中英文字幕。音乐、钟声和脚步声均由脚本合成。

| 时间 | 画面 | 素材编号 | 起点（秒） |
| --- | --- | --- | --- |
| 00–05 | 从屋顶俯瞰牛津街道 | 36323347 | 1 |
| 05–11 | 万灵学院双塔 | 36323345 | 0.4 |
| 11–17 | 沿哥特式门窗向上仰望 | 33371586 | 0.2 |
| 17–26 | 从赫特福德桥的石雕摇到街上行人 | 36323346 | 4 |
| 26–34 | 拉德克利夫图书馆的穹顶 | 35565514 | 0.5 |

[赫特福德学院](https://www.hertford.ox.ac.uk/)的桥横跨 New College Lane。[Radcliffe Camera](https://www.bodleian.ox.ac.uk/libraries/radcliffe-camera) 是博德利图书馆系统的阅览空间。

## 复剪

原始镜头按 [Pexels 许可](https://www.pexels.com/license/) 使用，仓库仅收录剪辑成片、预览、来源和制作代码。按来源链接获取 1080 × 1920 的 MP4，存为本目录下的 work/素材编号.mp4。安装 FFmpeg、Noto Serif CJK 和 Liberation Serif 字体，在本目录运行以下命令。

```sh
python -m pip install numpy scipy pillow
python edit/score.py
python edit/cut.py
```
