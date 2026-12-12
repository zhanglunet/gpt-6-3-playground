# GPT 6.3 Playground

这里记录 GPT 6.3 的视频制作、图像生成、编程和信息提取实验。每个项目保留任务描述、制作过程和验证结果，方便回看作品或重新测试。

## 牛津大学 · 屋顶与街道

[观看 34 秒竖屏短片](video/004-oxford/release/oxford.mp4?raw=true) · [实拍来源、分镜和复剪](video/004-oxford/)

[![牛津大学实拍五帧](video/004-oxford/release/preview.jpg)](video/004-oxford/release/oxford.mp4?raw=true)

## 耒阳师范附属小学 · 通往附小的小路

**[观看 52 秒短片](video/003-leiyang/release/leiyang.mp4?raw=true)** · [地图、分镜与复剪](video/003-leiyang/README.md) · [校园今址](video/003-leiyang/maps/today.png)

从一条通往校门的小路，回望 1979 年的湖南耒阳。影片对照 1975、1980、2020 三期建筑占地估算与现代街区图。尚未找到当年校门和小路的测绘图，校园生活镜头均标为 AI 情景推想。

[![三期耒阳城区图](video/003-leiyang/maps/compare.png)](video/003-leiyang/)

## 西园北里 · 记忆里的回家路

**[下载 52 秒短片](video/002-xiyuan-beili/release/xiyuan.mp4?raw=true)** · [查看八轮复原对照](video/002-xiyuan-beili/PROCESS.md) · [查阅史料与时间码](video/002-xiyuan-beili/README.md) · [本地复剪](video/002-xiyuan-beili/PROCESS.md#本地复剪)

这部短片从一段关于长沙西园北里 18 号的记忆出发。巷子只够一辆小轿车通过，周南中学的高墙在一侧。推开临巷的大门，先到几户人家共用的小院，住宅在院后，靠门的一侧楼上有座天台。

[![短片九帧预览，依次展示街巷旧照、麻石路、木门、街坊与复原画面](video/002-xiyuan-beili/release/check.jpg)](video/002-xiyuan-beili/release/xiyuan.mp4?raw=true)

> **关于年代和地点**　1985 年是住户回忆中的年份。央视专题里的黑白照片没有明确拍摄日期，《长沙岁月》中的街坊镜头也没有定位到 18 号。片中的上色和补绘包含推想，考证时请对照原帧。

### 从口述到成片

| 阶段 | 做了什么 | 留下的依据 |
| --- | --- | --- |
| 第 1–4 轮 | 根据住户反馈调整巷宽、校墙高度和民国二层住宅的间距，确认院落由多户合住。 | [口述修正记录](video/002-xiyuan-beili/README.md#住户记忆与四轮修正) |
| 查找影像 | 从何立伟的回忆文章追到央视《一个人和一座城市·长沙岁月》下集，再从《消费主张》找到西园北里旧照。核对旁白后，排除了把“望麓园六号”当成 18 号的误读。 | [片源、地图和报刊线索](video/002-xiyuan-beili/README.md) |
| 第 5–7 轮 | 参考旧照的麻石铺地和街坊聚坐的情景，逐步厘清巷子、大门、小院、天台和住宅的位置。 | [各版构图与修改原因](video/002-xiyuan-beili/PROCESS.md#从口述到图像) |
| 第 8 轮 | 将旧照的两个翻拍角度用于街景上色，另取《长沙岁月》下集 21:01 的画面复原街坊生活。 | [原帧与复原图并排对照](video/002-xiyuan-beili/PROCESS.md#原帧与复原图对照) |
| 剪辑与验证 | 将 5 段实拍、2 幅复原图和口述文字剪成短片，合成配乐、脚步、虫鸣和车铃。归档时重跑脚本，生成的 MP4 和 WAV 均与成品逐字节一致。 | [镜头清单与声音制作](video/002-xiyuan-beili/PROCESS.md#剪辑和声音) |

### 西园北里项目目录

下表路径均相对于 [video/002-xiyuan-beili/](video/002-xiyuan-beili/)。

| 路径 | 内容 |
| --- | --- |
| [release/](video/002-xiyuan-beili/release/) | [成片 MP4](video/002-xiyuan-beili/release/xiyuan.mp4?raw=true)（1280 × 720，25 fps）、[立体声 WAV](video/002-xiyuan-beili/release/track.wav?raw=true) 和 [九帧预览](video/002-xiyuan-beili/release/check.jpg) |
| [README.md](video/002-xiyuan-beili/README.md) | 史料出处、口述记录、待考问题和成片分镜时间码 |
| [PROCESS.md](video/002-xiyuan-beili/PROCESS.md) | 八轮构图要求摘要、修改反馈、原帧对照、剪辑参数和复剪命令 |
| [art/](video/002-xiyuan-beili/art/) | 8 张 AI 复原图。第四版仅留文字记录，第八版有街景和街坊两张图 |
| [frames/](video/002-xiyuan-beili/frames/) | 21 张央视节目截图。文件名前缀区分节目，末尾标注原片分、秒 |
| [edit/clips/](video/002-xiyuan-beili/edit/clips/) | 5 段剪辑用无声素材，文件名为原片起始秒数，例如 `1204.mkv` 对应 20:04 |
| [edit/](video/002-xiyuan-beili/edit/) | [画面与字幕](video/002-xiyuan-beili/edit/film.py)、[声音合成](video/002-xiyuan-beili/edit/music.py)、[依赖清单](video/002-xiyuan-beili/edit/requirements.txt) 和 [复剪脚本](video/002-xiyuan-beili/edit/rebuild.sh) |
| [SHA256SUMS](video/002-xiyuan-beili/SHA256SUMS) | 归档文件校验值，用于检查下载是否完整 |

**想重新剪辑？** 在 Linux 上按[本地复剪说明](video/002-xiyuan-beili/PROCESS.md#本地复剪)安装 FFmpeg、Noto CJK 字体及 Python 依赖。进入项目目录运行 `bash edit/rebuild.sh`，新文件写入 `edit/build/`，原成片保留在 `release/`。脚本会自动比对两个版本，字体和编码器版本可能影响结果。

央视节目片段和照片的权利归各自权利人。公开归档不代表取得第三方素材的再发布许可。

## 其他实验与仓库目录

| 目录 | 任务 | 可查看的内容 |
| --- | --- | --- |
| [video/001-bounce/](video/001-bounce/) | 小球弹跳 | [6 秒视频](video/001-bounce/bounce.mp4?raw=true) · [动图和逐帧验证](video/README.md) |
| [images/](images/) | 静物构图 | 检查物品数量、颜色、方位和光影的示例提示词 |
| [coding/](coding/) | 合并时间段 | Python 函数要求、边界条件和测试样例 |
| [other/](other/) | 会议纪要 | 信息提取示例和缺失信息的处理方法 |

## 添加一次实验

在对应分类下新建目录，将 [TEMPLATE.md](TEMPLATE.md) 复制为该目录的 `README.md`。记录完整提示词、输入素材、工具版本和输出，再附上时间码、截图或测试日志。比较两次尝试时，尽量只改一个条件。

仓库公开可见。提交前请移除个人信息和密钥。大型视频可放在 GitHub Releases，并在实验记录中附上链接。
