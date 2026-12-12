# 《西园北里 · 记忆里的回家路》制作记录

[观看或下载样片](release/xiyuan.mp4) · [史料和分镜时间码](README.md) · [原帧目录](frames/) · [复剪工程](edit/)

## 从口述到图像

下面整理了各轮实际使用的构图要求及修改原因，提示词为摘要。点击版本号查看留存的原尺寸 PNG。前七轮用来辨认空间，最终样片只采用第八轮的两幅图。

| 版本 | 画面要求 | 看图后的决定 |
| --- | --- | --- |
| [01](art/v01.png) | 夏日长沙，窄巷、院墙、平房、竹椅和自行车 | 比记忆中窄，房子太矮、太破旧 |
| [02](art/v02.png) | 加宽巷子，改成维护较好的民国二层楼 | 过宽。收回到一辆小轿车能过的宽度，定位到 18 号附近 |
| [03](art/v03.png) | 左侧周南中学校墙，右侧青砖楼临街，门牌 18 | 校墙还要高，右边各栋分开，进门有院，湘春路较远 |
| 04 | 高校墙对面是低院墙，瓦檐木门内有树和退后的独栋住宅 | 原图未在工作区找到。住户指出实际是多户合住，转向查找老照片和纪录片 |
| [05](art/v05.png) | 以黑白街景照、麻石和乘凉画面为参考，画出晾晒、聊天和回家的孩子 | 巷道与生活场景较接近，房屋仍过于连片 |
| [06](art/v06.png) | 第四版的独栋楼配第五版的巷子，加高校墙 | 入户关系仍有偏差，确认门直接朝巷开 |
| [07](art/v07.png) | 进门就是小院，房屋在后，临门一侧上方有天台 | 花格栏杆等推想未获确认。改用央视原帧约束画面 |
| [08 街景](art/v08-street.png) | 用同一旧照的两帧校正翻拍角度，保留右侧台阶、弯道、石板、檐口并轻度上色 | 用于片头和全幅对照 |
| [08 街坊](art/v08-neighbors.png) | 保留彩色录像的原视角，参考晾衣位置、光影和街坊聚坐，改善暗部可见度 | 用于实拍转复原的叠化 |

## 原帧与复原图对照

| 央视节目原帧 | AI 复原 |
| --- | --- |
| ![西园北里专题 00:32.6](frames/xiyuan-2021-00-32.6.png) ![同一旧照 00:34.2](frames/xiyuan-2021-00-34.2.png) | ![麻石巷道上色](art/v08-street.png) |
| ![长沙岁月下集 21:01](frames/changsha-lower-21-01.png) | ![街坊生活复原](art/v08-neighbors.png) |

原帧文件名末尾为分、秒。街景照片的年代和街坊片段的地点未确认。两幅图经生成式补绘，人物面貌与建筑细部不可当成原始影像证据。复剪直接读取留存的成图，不需要重新生成。

## 剪辑和声音

五段素材按原片起始秒数命名。用 FFmpeg 精确定位后按 25 帧每秒截取，去除原声，用 FFV1 无损保存解码画面。没有收录两部完整节目。相关节目及照片的权利归各自权利人，仓库公开不代表获得第三方素材的再利用许可。

| 成片起点 | 原片 | 素材 | 帧数 |
| --- | --- | --- | ---: |
| 00:05 | [消费主张](https://tv.cctv.com/2021/10/28/VIDEfqMrNrfIQpZhzVQ9Whub211028.shtml) | [旧照](edit/clips/31.32.mkv) | 100 |
| 00:15 | [长沙岁月 下](https://tv.cctv.com/2010/02/02/VIDE1355583756660916.shtml) | [石板](edit/clips/1204.mkv) | 175 |
| 00:22 | 同上 | [门槛](edit/clips/918.mkv) | 100 |
| 00:26 | 同上 | [辣椒](edit/clips/1216.24.mkv) | 150 |
| 00:32 | 同上 | [街坊](edit/clips/1253.mkv) | 200 |

[剪辑脚本](edit/film.py)包含字幕、镜头顺序、裁剪、亮度、叠化和署名。[配乐脚本](edit/music.py)以固定随机种子 85 合成琴音、空间混响、虫声、鸟鸣、车铃和脚步等，输出 [44.1 kHz 立体声 WAV](release/track.wav)。[九帧预览](release/check.jpg)供快速检查。

## 本地复剪

测试环境为 Linux、Python 3.12.14、FFmpeg 7.1.5（含 ffprobe、libx264、AAC）。需安装 Noto CJK 字体，脚本读取 /usr/share/fonts/opentype/noto 下的 NotoSerifCJK-Regular.ttc 和 NotoSansCJK-Regular.ttc，简体中文索引为 2。

从仓库根目录执行以下命令。

```bash
cd video/002-xiyuan-beili
sha256sum -c SHA256SUMS
python3 -m venv edit/.venv
source edit/.venv/bin/activate
python -m pip install -r edit/requirements.txt
bash edit/rebuild.sh
```

新文件写入 edit/build，保留 release 中的归档版。脚本逐字节比对 WAV 和 MP4。不同字体或编码器版本可能产生差异。主动修改镜头或声音时可依次单独运行 python edit/music.py 和 python edit/film.py。
