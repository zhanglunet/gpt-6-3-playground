# 通往附小的小路 · 1979 年湖南耒阳

[观看 52 秒短片](release/leiyang.mp4?raw=true) · [八帧预览](release/check.jpg) · [在 Google 地图搜索附小](https://www.google.com/maps/search/?api=1&query=湖南省耒阳市大桥路139号耒阳师范附属小学) · [查看校园边界](https://www.openstreetmap.org/way/1252418129)

> 就是有一条小路，通往校门。

这句话决定了镜头的位置。早晨跟着孩子走向学校，放学再从同一处看他们出来。**尚未找到能看清校门的 1979 年耒阳县城街道图或校园平面图。** 小路有口述依据，路面、方向、坡度、菜地、大树、砖门柱和校舍都属美术推想。影片用静帧推拉、地图动画和合成声音讲述，没有使用当年的实拍镜头。

## 同一范围的三期地图

![1975、1980 和 2020 年耒阳城区建筑占地估算](maps/compare.png)

1979 年落在前两期之间。1980 年图上，橙黄色建筑密集区较集中，2020 年已向外围扩展。在这块约 12.6 × 10 公里的矩形范围内，三个时期建筑占地估算分别为 2.36、2.99 和 12.72 平方公里。这个数字只统计建筑占地，不能当作城区面积。三图的圆圈始终标记今天附小的位置，不能证明学校从未搬迁。

数据取自 Pesaresi & Politis (2023)，European Commission, Joint Research Centre [GHS-BUILT-S R2023A](https://human-settlement.emergency.copernicus.eu/ghs_buS2023.php)。三幅图均为模型估算，每格约 83 × 93 米。对照时统一北向、范围和色标，格值为平方米，求和后除以一百万。源文件选 [1980 年 R7_C30](https://jeodpp.jrc.ec.europa.eu/ftp/jrc-opendata/GHSL/GHS_BUILT_S_GLOBE_R2023A/GHS_BUILT_S_E1980_GLOBE_R2023A_4326_3ss/V1-0/tiles/GHS_BUILT_S_E1980_GLOBE_R2023A_4326_3ss_V1_0_R7_C30.zip)，替换年份可取另两期。解压后用 GDAL 裁切，三个 GeoTIFF 均保存在 maps 目录。

```sh
gdal_translate -projwin 112.786 26.46 112.912 26.37 *E1980*.tif 1980.tif
```

## 放大到今天的齐家岭

![附小今址及周边街道](maps/today.png)

[校方简介](http://www.hnlsfx.cn/?None1/Info2/)记载学校创办于 1961 年，今址在齐家岭大桥路 139 号。[学校位置导航](http://www.hnlsfx.cn/?None36/Info57/)使用百度地图。对照现址可在上方 Google 地图链接中按校名和地址搜索。片内街区图依据 OpenStreetMap 绘制，校园在神农路与大桥路交会处西侧。不同平台的坐标基准可能有偏移，请以路口和校园轮廓核对。没有从现代路网倒推出当年上学路线。

[街区数据](https://api.openstreetmap.org/api/0.6/map.json?bbox=112.839,26.409,112.859,26.422) © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)，ODbL 1.0。maps/ways.json 按要素保存编号、道路类型或建筑分类、名称和经纬度序列，校园按编号 1252418129 单独标色。参考点 WGS84 东经 112.8489237、北纬 26.4155389，表示校园附近中心位置，不能用来定位校门。

## 还缺哪张图

查找了耒阳县志附图、县城街道图及附小校史资料。[OldMapsOnline](https://www.oldmapsonline.org/en/Leiyang) 所见区域图比例尺不足。[USGS 1979 年检索](https://landsatlook.usgs.gov/stac-server/search?bbox=112.82,26.38,112.88,26.44&datetime=1979-01-01T00:00:00Z/1979-12-31T23:59:59Z&limit=3) 在本次查询中没有返回影像。1978 年 6 月 3 日有景号 LM03_L1GS_132042_19780603_20200906_02_T2，仅核到元数据，片中未使用。后续最有用的材料是 1978 至 1981 年齐家岭一带的大比例尺测绘图、校舍总平面图或能同时看到路口与校门的照片。先核对学校是否原址，再用路口和校界确定小路方向。

## 分镜与复剪

| 秒 | 画面 | 制作依据 |
| --- | --- | --- |
| 0–7 | 小路上学 | art/path.png。按口述生成，儿童视高、晨光、帆布书包 |
| 7–16 | 耒阳三期地图 | 逐期标亮，今址固定 |
| 16–24 | 现址街区 | 从城区切到约 850 米宽的街区，标注校界和主要道路 |
| 24–36 | 黑板到方格本 | art/class.png。以上学图为参考生成上下两幅，三角形衔接远近景 |
| 36–47 | 铃声与归途 | art/bell.png。沿用小路构图，生成檐下铜铃与傍晚出校的孩子 |
| 47–52 | 回到清晨 | 保留口述原句 |

从本目录执行以下命令。需要 Python、Pillow、NumPy、SciPy、Noto CJK 字体和 FFmpeg。配乐改编自仓库 002 项目的合成脚本，重新编写旋律和铃声、脚步时间。track.wav 是中间文件。release 目录保存成片和从成片提取的预览。已用 ffprobe 核对 1280 × 720、24 fps、1248 帧，H.264 视频与 AAC 音轨均为 52 秒。

```sh
python edit/music.py
python edit/film.py
ffmpeg -i release/leiyang.mp4 -vf "select='eq(n,80)+eq(n,300)+eq(n,480)+eq(n,650)+eq(n,780)+eq(n,930)+eq(n,1050)+eq(n,1160)',scale=400:225,tile=2x4" -frames:v 1 -q:v 2 -y release/check.jpg
```
