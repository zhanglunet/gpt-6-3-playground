# 圆明园 · 后湖的石阶

[观看 97 秒短片](release/garden.mp4?raw=true) · [十六帧预览](release/preview.jpg) · [四十景逐幅图录与方位](ATLAS.md) · [现代水系图](release/map.png) · [史料与年代](HISTORY.md)

一张摄于 2013 年的照片里，后湖北岸还留着通向水面的石阶。翻到乾隆九年画册第八景，同一带的岸边立着一座二层楼，两翼有曲桥和水亭。影片从这个问题开始，沿后湖走到福海，再对读一座西洋楼的铜版画和废墟照片。

[![圆明园十六帧预览](release/preview.jpg)](release/garden.mp4?raw=true)

## 版本与下载

| 文件 | 内容 |
| --- | --- |
| [97 秒定稿](release/garden.mp4?raw=true) · [十六帧预览](release/preview.jpg) | 1280 × 720，24 fps，共 2328 帧。第 64 至 70 秒加入伊兰泰的《谐奇趣南面》，随后切到奥尔末拍摄的废墟。 |
| [91 秒初剪](drafts/rough.mp4?raw=true) · [十五帧预览](drafts/rough.jpg) | 2184 帧。第 64 秒从上下天光改建直接转到废墟照片。另存[剪辑前的分镜检查图](drafts/storyboard.jpg)。 |
| [定稿配乐与环境声](release/track.wav?raw=true) | 97 秒立体声 WAV，44.1 kHz、16 位 PCM。音乐、鸟鸣、风雨和钟声已混合。 |
| [四十景资料表](archive/scenes.csv) · [逐景图录](ATLAS.md) | 按册页编号检索景名、相对位置、数字图、现代参考坐标与授权。31 景有现代同名点，9 景的坐标留空。 |

[仓库首页](../../README.md) · [全部视频](../README.md) · [归档校验值](SHA256SUMS)

## 画面依据

影片用真实照片、清代图像和三幅 AI 静帧剪辑，辅以镜头推拉、转场、动态地图、字幕和合成音乐。复原以 1744 年册页为依据。它没有还原全园，也没有逐栋测绘。画中时间是作品的年代，不能据此认定每栋建筑都在当年落成。

| 时间 | 场景 | 画面与判断 |
| --- | --- | --- |
| 00–16 秒 | 后湖北岸 | [2013 年照片](archive/2013.jpg)接[第八景](archive/08.jpg)与[复原图](art/lake.png)。借水面和中央楼阁确定视线。现存台阶的具体年代没有核定。 |
| 16–24 秒 | 北京海淀 | [水系图](release/map.png)依次圈出上下天光、碧桐书院和方壶胜境，均为现代位置参照。 |
| 24–30 秒 | 正大光明 | [第一景](archive/01.jpg)展示前朝空间，未生成复原图。 |
| 30–41 秒 | 碧桐书院 | [第六景](archive/06.jpg)与[双联图上半幅](art/gardens.png)对读。院落层次和林木取自画面，生成图里的瀑布与远山高度没有独立史证。诗句据书格转录。 |
| 41–52 秒 | 方壶胜境 | [第二十九景](archive/29.jpg)与[双联图下半幅](art/gardens.png)对读。三处临水突出部是构图依据，屋脊、亭顶层数、桥形、彩画和比例未逐一复核。 |
| 52–64 秒 | 四十景与改建 | 展开[全册缩览](release/atlas.jpg)，再看上下天光两侧的曲桥。关于 1827 年改建的说法据书格，尚待核对工程原档。 |
| 64–78 秒 | 长春园谐奇趣 | [伊兰泰铜版画](archive/xieqiqu.jpg)接[奥尔末照片](archive/1870s.jpg)。字幕交代 1860 年事件，照片约晚十二三年。 |
| 78–97 秒 | 回到后湖 | 对照遗址与推想，以《岳阳楼记》点明景名来历，片尾列出来源。 |

## 文件与复剪

- [archive/](archive/) 保存按原册顺序编号的四十幅数字图、一幅铜版画、两张照片、景名和现代水系数据。题诗与书法对页链接见[图录](ATLAS.md)。
- [art/](art/) 保存两张生成源图。第一张参照第八景和遗址照片，以对岸平视呈现二层楼和曲桥。第二张分别参照第六、二十九景，以斜俯视区分林间院落和临水殿阁。剪辑时将两幅分开取景。
- [edit/](edit/) 保存音乐、画面和构建脚本。音乐以五声音阶写成，合成拨弦、吹管、钟声、风雨和鸟鸣。未使用现场录音或清代乐谱。
- [release/](release/) 保存 H.264 / AAC 成片、缩览、地图和抽帧。复剪会重新写入该目录，先备份个人改版。

在 Linux 安装 FFmpeg、Noto CJK 字体、Python 3，在本目录运行以下命令。脚本使用已保存的图片和坐标，可离线剪辑。构建脚本生成 97 秒定稿，初剪单独归档。重新合成的音轨写入本目录的 `track.wav`，已发布的音轨保存在 `release/track.wav`。

下载完整项目后，在本目录执行 `sha256sum -c SHA256SUMS` 可检查脚本、素材、初剪与成片。建议在复剪前校验，编码器和字体版本会影响重新生成的文件。

```sh
python3 -m pip install numpy scipy pillow
bash edit/build.sh
ffprobe -v error -show_entries stream=codec_name,width,height,duration,nb_frames release/garden.mp4
```

## 署名与再使用

片中对图像做了局部取景、推拉、叠化、字幕和拼版。成片、缩览和本项目原创图文可授权部分按 [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) 分享。原图的作者、来源、授权及改动说明见[图录](ATLAS.md)和上表。公有领域图像保持原有状态。地图数据 © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，按 ODbL 1.0 提供。上述说明仅涉及本目录。
