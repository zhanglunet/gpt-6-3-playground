# 用 AI 复原圆明园，曲桥该不该留？从一部短片看 406 条 GPT-6.3 范例

我做了一部 97 秒的短片，叫《圆明园 · 后湖的石阶》。剪到一半，最让我犹豫的，是画面里两座漂亮的水亭和通往它们的曲桥。

要不要留下它们？答案取决于你想回到哪一年。

为弄清这个问题，我翻了古画，也找了遗址照片。后来，我又让 AI 在云端用 Blender 搭出这座楼，把同一段镜头拍了三遍。

## 同一片湖面，隔了 269 年

2013 年春天，摄影者站在圆明园后湖边，拍下了对岸伸向水面的几级石阶。这里曾是圆明园四十景之一的“上下天光”。

![后湖北岸的上下天光遗址与临水石阶](https://raw.githubusercontent.com/zhanglunet/gpt-6-3-playground/cea4d40503b8caa9c088630f36ba6ade346b81fe/video/005-yuanmingyuan/archive/2013.jpg)

*上下天光遗址，颐园新居摄于 2013 年 3 月 18 日。[照片来源](https://commons.wikimedia.org/wiki/File:上下天光遗址_20130318.JPG) · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)*

再把时间往前拨 269 年。翻开乾隆九年（1744 年）的《圆明园四十景图咏》，第八幅画的就是这里。顺着二层楼向两边看，曲桥在湖面上折了几道弯，尽头各有一座水亭。

![清代《圆明园四十景图咏》第八景上下天光](https://raw.githubusercontent.com/zhanglunet/gpt-6-3-playground/cea4d40503b8caa9c088630f36ba6ade346b81fe/video/005-yuanmingyuan/archive/08.jpg)

*《上下天光》，清代唐岱、沈源绘。[数字图来源](https://commons.wikimedia.org/wiki/File:Island_of_Heavenly_Light.jpg) · [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/)*

我请 AI 把视角降到对岸，想看看站在湖边平视这座楼，会看到怎样的景象。你可以对照两张图，找找桥在哪儿转弯，亭子离岸有多远。

![依据乾隆九年画册推想的上下天光，临水楼阁两侧伸出曲桥](https://raw.githubusercontent.com/zhanglunet/gpt-6-3-playground/cea4d40503b8caa9c088630f36ba6ade346b81fe/video/005-yuanmingyuan/art/lake.png)

*依据古画与遗址照片生成的 AI 复原图。建筑比例、栏杆样式和植被含有推想，图片按 CC BY-SA 3.0 分享。*

我原以为，有了这幅古画，就能知道 1860 年焚园前夕的湖面是什么样子。可一查改建记录，才发现中间隔着一次大变化。

据[书格整理的《圆明园四十景图咏》](https://shuge.org/ebook/yuanming-yuan-si-shi-jing/)，道光七年（1827 年），上下天光改建时拆去了曲桥和水亭。这条记载还需要工程原档印证，已经足以提醒我，不能把乾隆年间的景色直接搬到咸丰年间。

**最后，我留下了曲桥，也在画面上写明了依据的年代。** 至于今天岸边这几级石阶究竟建于何时，我还没找到确切答案。

[观看《圆明园 · 后湖的石阶》及制作记录](https://github.com/zhanglunet/gpt-6-3-playground/tree/main/video/005-yuanmingyuan) · [翻阅四十景图录](https://github.com/zhanglunet/gpt-6-3-playground/blob/main/video/005-yuanmingyuan/ATLAS.md)

## 在范例库里搜“圆明园”，能看到两种拍法

做完短片，我也想看看别人怎么用 AI 处理这类题材。于是我把自己的实验、官方演示和社区作品收进了一个范例库，方便搜索、播放和追溯出处。

**[Astra Atlas · GPT-6.3 范例库](https://astra-atlas-zhanglunet.pages.dev/)**

搜索“圆明园”，可以把我的短片和[社区作者 @shenfanlaogou 的 Blender 作品](https://x.com/shenfanlaogou/status/2131538187952771177)放在一起看。

看 Blender 那条时，留意镜头往前走，近处的树怎样一点点遮住远处的屋檐。这是三维场景很有意思的地方，换个位置，眼前的景物关系就变了。

我的短片用了三幅 AI 静帧，配合古画、照片、地图和镜头推拉。可以直接拖到 **第 64 秒**，看伊兰泰笔下的谐奇趣南面，再看奥尔末拍下的废墟。试着在两幅画面里找同一扇拱门。你能认出多少原来的轮廓？

## 我也用 Blender 拍了 10 秒，第一版就穿帮了

看过社区的作品，我决定把那张《上下天光》拆开来做。楼、亭子、栏杆和台阶各自有了位置。我请 AI 在云端写 Python 脚本，让 Blender 里的摄影机从湖面右侧慢慢靠向主楼。

第一版镜头推近，白栏杆底下竟然钻出了一排瓦。

![第一次试拍，底层屋檐穿过二层露台](https://raw.githubusercontent.com/zhanglunet/gpt-6-3-playground/89c5cbca77f91abc43317f1aba66f419615da950/video/006-shangxia/tests/v1-end.png)

*第一轮试拍。看二层白栏下沿，两头翘起的黑色屋檐挡住了露台。*

原来，建楼的程序每搭完一层，就自动盖上一个屋顶。可古画里的楼下层宽、上层窄，空出来的一圈正好让人走到栏杆边。我把下层多出来的屋顶拿掉，又沿着桥从头检查了一遍，把拐弯处没接上的几截栏杆补齐。

[观看 10 秒样片《上下天光》](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/main/video/006-shangxia/release/lake.mp4) · [查看工程与试拍记录](https://github.com/zhanglunet/gpt-6-3-playground/tree/main/video/006-shangxia)

第一版 10 秒，240 帧，在云端用 4 核 CPU 渲染了约 4 分 54 秒。这时的树还是一团团的色块。

## 再拍一次，问题出在水里

第二次拍，我把一团团树冠拆成枝条和叶簇，给檐下加了斜撑，也想让远处的山淡一点。试拍出来，画面左边的长亭快看不见了，水里的红栏杆却还清清楚楚。

![试拍画面，左侧水亭颜色很淡，倒影却很鲜艳](https://raw.githubusercontent.com/zhanglunet/gpt-6-3-playground/1440cd2098f517b79d91725abfa12922b5cece14/video/006-shangxia/v2/trial.png)

*看左边那座长亭。水面上下，像是两种天气。*

问题出在计算距离的方式。我让镜头里的景物离得越远，颜色越淡。可一到水面，程序就从反射点开始重新算距离。这样一来，水里的亭子就比真正的亭子“近”了许多。

后来我改用景物在岸上的位置来决定雾色。水上水下，同一根柱子用同一份距离。再加上水面本身的颜色和波纹，倒影终于和楼阁处在同一片暮色里。

[观看第二版 10 秒宽幅漫游](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/main/video/006-shangxia/v2/release/lake.mp4) · [查看第二版建模记录](https://github.com/zhanglunet/gpt-6-3-playground/tree/main/video/006-shangxia/v2)

## 第三遍，终于能看清屋顶的瓦了

再翻那幅古画，我注意到楼前的平台上有几个小点，看着像花盆。顺着右边的曲桥走，穿过小亭，岸边还藏着一间小屋。镜头如果再靠近一点，会看到什么？

![第三版的湖面、曲桥和二层楼](https://raw.githubusercontent.com/zhanglunet/gpt-6-3-playground/61553bcfe9249eb924d7864457bc75d33ad85c04/video/006-shangxia/v3/release/cover.jpg)

*第三版的云端渲染。平台上摆了四盆绿植，花盆的样式和数量是根据画意补的。*

这次，我让 AI 在 Blender 里把瓦一行行铺上去。两行凹瓦的接缝上再压一道筒瓦。太阳从侧面照过来，每道瓦垄都有了深浅。楼左边的垂柳也动了。靠近树干的地方摆动很小，风吹过时，最先看得出动静的是细长的柳梢。

屋顶做好了，桥上却多出几根黑柱子。

![第二轮试拍中，红栏杆的几根立柱发黑](https://raw.githubusercontent.com/zhanglunet/gpt-6-3-playground/ff97162c8207bdeaa0c7ec588af8c74bc393c1d6/video/006-shangxia/v3/tests/02-grove/0240.png)

*从石阶沿红栏杆往两边看，转弯的地方有几根柱子几乎是黑的。*

程序一段一段造桥，每段开头立一根柱子，收尾再立一根。单看每一段都对。可上一段的终点，正好也是下一段的起点。两根一模一样的柱子叠在了一起。让相邻两段共用一根柱子，黑斑就消失了。

为了看清这三次究竟改了什么，我把摄影机放回同一个地方，统一用 27 毫米焦距又拍了一组静帧。

![同一机位的三版上下天光](https://raw.githubusercontent.com/zhanglunet/gpt-6-3-playground/61553bcfe9249eb924d7864457bc75d33ad85c04/video/006-shangxia/v3/release/three.jpg)

*先看右边亭子的檐角，再看楼左边的柳树，最后看湖里的倒影。*

[看第三版 10 秒漫游](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/main/video/006-shangxia/v3/release/lake.mp4) · [上下同步播放第二、三版](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/main/video/006-shangxia/v3/release/compare.mp4) · [下载可拖动的静帧对照页](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/main/video/006-shangxia/v3/release/compare.html)

第二、三版正片的摄影机走同一条路线，每一帧的角度和焦距也相同。第三版把画面提高到 1920 × 816，用光线追踪计算树影和水里的反射。仍用 4 核 CPU，把 240 帧各自的渲染时间加起来，约为 **9 小时 49 分钟**。其中有几帧和其他试拍同时在跑，建模、试拍和剪辑的时间另算。

第一版，我给下水的台阶做了九级。第三版，又改成七级。**模型里一级都能数清，史料却还没告诉我究竟有几级。**

[打开第三版 Blender 工程和试拍记录](https://github.com/zhanglunet/gpt-6-3-playground/tree/main/video/006-shangxia/v3)

现在回到范例库，换个玩法。刚才我们一直盯着画面，接下来的两道题，得把声音也打开。

## 搜“网球”，听一听球拍碰到球的瞬间

[OpenAI 的官方演示](https://openai.com/zh-Hans-CN/index/introducing-gpt-6-3-astra/)用了一段 AI 生成的网球对拉视频。镜头固定在发球者身后。只看这个角度，很难说准球从多高的地方过网，又落在了哪条线附近。

试着关掉声音看一遍，再开声音重播。你会发现，哪怕眼睛跟丢了球，耳朵往往还知道下一拍是什么时候打出去的。

Astra 把击球声与画面里的球员动作、球的位置对应起来，估算出三维球路。范例库里可以播放原始片段。打开详情中的“官方演示”，还能换到俯视角度看落点。

这个例子让我想到，以后拿一段操作录像请 AI 找问题，可以把原声也留着。画面上看不清的那次点击，也许恰好能听见。

## 搜“硬币”，先和 AI 比一局

[Sound & Motion](https://az9713.github.io/GPT-6.3-Astra-video-audio-understanding/) 里有个很适合发给朋友的小实验。

几个杯子里，有一个装着硬币。听声音，找出它。接着，盯住这个杯子，看它经过六次交换，最后停在哪里。

你可以先给自己出三道题。

- 闭上眼睛听，能认出硬币最初在哪个杯子里吗？
- 静音再看，能从头到尾跟住同一个杯子吗？
- 声音和画面一起开，最后选哪个？

如果答错了，试着指出自己是在哪一次交换时跟丢的。拿同样的问题问 AI，也让它给出时间点。这样，双方都可以把视频拖回那一秒，看看究竟发生了什么。

## 406 条范例，该从哪里看起？

截至 2026 年 12 月 12 日，网站收录了 **406 条范例，其中 391 条有视频播放入口**，另有 41 份文档、评测和制作资料。

想看短片，点“只看视频”，再点封面。想看网站里的五部自制短片，打开“全部来源”，选“本站实验”。上面这组三维试拍另存放在 GitHub 仓库里。想研究别人怎么做，点进详情找项目仓库、作者原帖或制作方法。遇到喜欢的作品，点书签就能收藏。收藏保存在当前浏览器里，换设备前可以导出 CSV。

这 406 条里，有 7 条官方演示、13 条作者项目、5 条本站实验，另外 381 条来自 [Flowith 的开放社区索引](https://github.com/flowith-ai/awesome-gpt-6.3-astra)。社区部分按帖子计数，同一件作品可能出现多次。我没有逐一复现，也无法独立核实每条作品使用的模型版本。部分外部视频需要登录原平台，或者会受网络环境影响。

## 还有一幅画，我想等一等

我还想把镜头固定在后湖对岸，连续放三幅不同年代的画面。第一幅是 1744 年画里的楼阁和曲桥，第二幅尝试表现改建后的湖岸，第三幅回到 2013 年照片里的石阶。

现在最缺的是中间那一幅。知道桥拆了，还得弄清楼改成了什么样，岸线又变了多少。要是你见过道光年间上下天光的图样，欢迎在留言区告诉我出处。

如果让你从圆明园四十景里挑一景，站到画里去看一眼，你会选哪里？

---

[打开 Astra Atlas，搜索“圆明园”](https://astra-atlas-zhanglunet.pages.dev/) · [查看网站源码](https://github.com/zhanglunet/gpt-6-3-playground/tree/main/sites/astra-atlas)
