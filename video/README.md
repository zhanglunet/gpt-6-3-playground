# 视频目录

[返回仓库首页](../README.md) · 点击片名打开 MP4，点击预览查看画面。

| 成片 | 预览 | 时长 | 分辨率 | 帧率 | 帧数 |
| --- | --- | ---: | --- | ---: | ---: |
| [006 上下天光 · 第三版](006-shangxia/v3/release/lake.mp4?raw=true) | [六帧](006-shangxia/v3/release/preview.jpg) | 10 秒 | 1920 × 816 | 24 fps | 240 |
| [006 上下天光 · 第二、三版同步播放](006-shangxia/v3/release/compare.mp4?raw=true) | [局部对照](006-shangxia/v3/release/details.jpg) | 10 秒 | 1280 × 1280 | 24 fps | 240 |
| [006 上下天光 · 第二版](006-shangxia/v2/release/lake.mp4?raw=true) | [六帧](006-shangxia/v2/release/preview.jpg) | 10 秒 | 1280 × 544 | 24 fps | 240 |
| [006 上下天光 · 第一版](006-shangxia/release/lake.mp4?raw=true) | [六帧](006-shangxia/release/preview.jpg) | 10 秒 | 960 × 540 | 24 fps | 240 |
| [005 圆明园](005-yuanmingyuan/release/garden.mp4?raw=true) | [十六帧](005-yuanmingyuan/release/preview.jpg) | 97 秒 | 1280 × 720 | 24 fps | 2328 |
| [004 牛津大学](004-oxford/release/oxford.mp4?raw=true) | [五帧](004-oxford/release/preview.jpg) | 34 秒 | 1080 × 1920 | 30 fps | 1020 |
| [003 耒阳师范附属小学](003-leiyang/release/leiyang.mp4?raw=true) | [八帧](003-leiyang/release/check.jpg) | 52 秒 | 1280 × 720 | 24 fps | 1248 |
| [002 西园北里](002-xiyuan-beili/release/xiyuan.mp4?raw=true) | [九帧](002-xiyuan-beili/release/check.jpg) | 52 秒 | 1280 × 720 | 25 fps | 1300 |
| [001 小球弹跳](001-bounce/bounce.mp4?raw=true) | [动图](001-bounce/preview.gif) | 6 秒 | 1920 × 1080 | 24 fps | 144 |

## 素材与制作

[三版原图与工程包](../ARCHIVE.md) · [公众号原稿和配图](../articles/wechat/) · [返回首页](../README.md)

- **006 上下天光 · 第三版**　[主工程和补拍工程](006-shangxia/v3/) · [建模、声音与实测](006-shangxia/v3/PROCESS.md) · [七轮试拍](006-shangxia/v3/tests/) · [四段机位](006-shangxia/v3/release/plan.jpg) · [三版静帧](006-shangxia/v3/release/three.jpg) · [交互对照页](006-shangxia/v3/release/compare.html?raw=true)
- **006 上下天光 · 前两版**　[第二版工程与图解](006-shangxia/v2/) · [两版对照](006-shangxia/v2/release/compare.jpg) · [Blender 工程与复现步骤](006-shangxia/) · [三轮试拍](006-shangxia/PROCESS.md) · [4K 静帧](006-shangxia/release/plate.png) · [镜头路线](006-shangxia/release/plan.jpg)
- **005 圆明园**　[四十景图录](005-yuanmingyuan/ATLAS.md)按原册编号提供数字图、方位及来源。对照[史料时间线](005-yuanmingyuan/HISTORY.md)和[分镜](005-yuanmingyuan/README.md)，用[构建脚本](005-yuanmingyuan/edit/build.sh)重新生成地图、配乐和短片。[版本对照](005-yuanmingyuan/README.md#版本与下载)收录 91 秒初剪、97 秒定稿和[独立音轨](005-yuanmingyuan/release/track.wav?raw=true)。
- **004 牛津大学**　按[来源清单](004-oxford/sources.md)获取五段竖屏实拍素材。按[复剪说明](004-oxford/README.md#复剪)先运行[配乐脚本](004-oxford/edit/score.py)，再运行[剪辑脚本](004-oxford/edit/cut.py)。
- **003 耒阳**　对照[三期城区图](003-leiyang/maps/compare.png)和[现址街区图](003-leiyang/maps/today.png)。[考证记录](003-leiyang/README.md)区分了当年口述、现代校址与美术推想。[原始数据](003-leiyang/maps/)和[制作脚本](003-leiyang/edit/)可用于重新绘图与剪辑。
- **002 西园北里**　先查[央视片源和时间码](002-xiyuan-beili/README.md)，再看[八轮修改](002-xiyuan-beili/PROCESS.md)。[复剪脚本](002-xiyuan-beili/edit/rebuild.sh)会比对重建结果与归档成片。
- **001 小球弹跳**　下方保留[提示词](#提示词)和[回放检查](#回放检查)，可用来复测反弹高度和静止时间。

## 视频测试 01 · 小球弹跳

![红球三次弹跳后滚动停止](001-bounce/preview.gif)

[下载高清 MP4](001-bounce/bounce.mp4?raw=true) · 1920 × 1080 · 24 fps · 6 秒 · 无声

逐帧测量成片，三次反弹分别在 1.38 秒、2.38 秒和 3.08 秒达到最高点，球底离地约 335、161 和 71 像素。最后 24 帧球的位置保持不变。

### 提示词

> 制作一段 6 秒、16:9、24 fps 的无声 MP4 视频。固定侧面机位，浅灰背景，深灰水平地面。一个红色橡胶球从画面左上方落下，向右运动。小球触地后弹起三次，每次弹起的高度逐渐降低，随后贴地滚动，最后一秒停在右侧。全程保持球体完整可见，保留接触阴影，无字幕、无切镜。

### 回放检查

- [x] 视频时长 6 秒，共 144 帧，宽高比为 16:9。
- [x] 逐帧记录三次反弹的最高点，确认高度依次降低。
- [x] 触地时球体没有穿过地面，阴影与球的位置一致。
- [x] 最后 24 帧小球静止，镜头全程固定。
