# 素材下载与校验

[项目首页](README.md) · [视频目录](video/README.md) · [公众号原稿](articles/wechat/astra-atlas.md) · [第三版发布页](https://github.com/zhanglunet/gpt-6-3-playground/releases/tag/shangxia-v3)

成片、文章、Blender 工程、脚本与制作记录都能从 `main` 分支直接打开。下面的 ZIP 由同一仓库的 [`shangxia-v3-files` 分支](https://github.com/zhanglunet/gpt-6-3-playground/tree/shangxia-v3-files) 通过 Git LFS 保存。点击表中的链接可单独下载，GitHub 自动生成的源码压缩包不包含这些分支上的素材。

| 下载 | 大小 | 内容 |
| --- | ---: | --- |
| [公众号图文包](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/astra-wechat-images.zip) | 16.7 MB | Markdown 本地稿、8 张配图、交互对照页及排版说明 |
| [公众号完整包](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/astra-wechat.zip) | 173.0 MB | 图文包全部内容、三版漫游和一条同步对照视频 |
| [第三版工程包](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/blender-projects.zip) | 85.1 MB | 两个 .blend、机位表、俯视路线图、两条音轨和说明 |
| [第三版逐帧原图](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/lake-frames.zip) | 1130.3 MB | 1920 × 816，共 240 张 PNG |
| [第二版逐帧原图](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/lake-v2-frames.zip) | 336.6 MB | 1280 × 544，共 240 张 PNG |
| [第一版逐帧原图](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/lake-v1-frames.zip) | 198.3 MB | 960 × 540，共 240 张 PNG |
| [补拍断点](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/close-progress.zip) | 84.8 MB | 18 张已完成的 PNG、耗时表和说明，尚未合成加长版 |
| [范例库早期快照](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/astra-atlas-initial.zip) | 163 KB | 保留初版页面作对照。当前网站以 [public/](sites/astra-atlas/public/) 为准 |

## 怎样取用

- **准备公众号稿件**　选上表中的任意一个公众号包，解压后保留 `images/` 目录。打开 `astra-atlas.md` 预览，视频文件与文章的对应关系见[文章说明](articles/wechat/)。
- **查看场景或调整机位**　解压第三版工程包，用 Blender 4.3 或兼容版本打开 `lake.blend`。补拍工程 `close.blend` 会读取主场景，请让两份文件留在同一目录。重建步骤见[工程说明](video/006-shangxia/v3/README.md)。
- **重新剪辑**　三版各含 240 张 PNG，均从 `0001.png` 开始，按每秒 24 帧播放。请分目录解压，以免同名画面互相覆盖。第三版主片的逐帧耗时和哈希见[渲染表](video/006-shangxia/v3/release/render.csv)。
- **继续补拍**　10 秒长镜头与同步对照已完成。22 秒剪辑的额外 288 帧只渲染了 18 帧。参照[制作记录](video/006-shangxia/v3/PROCESS.md#十二补拍断点)恢复主片和补拍目录，再继续渲染。

## 校验下载

把 [SHA256SUMS](https://github.com/zhanglunet/gpt-6-3-playground/raw/refs/heads/shangxia-v3-files/SHA256SUMS) 和下载的 ZIP 放进同一目录。在 Linux 下运行以下命令即可校验已下载的包。

```bash
sha256sum --ignore-missing -c SHA256SUMS
```

也可以用 macOS 的 `shasum -a 256 astra-wechat.zip` 或 PowerShell 的 `Get-FileHash .\astra-wechat.zip -Algorithm SHA256` 计算单个文件的摘要，对照[完整校验表](https://github.com/zhanglunet/gpt-6-3-playground/blob/shangxia-v3-files/SHA256SUMS)。

若文件只有一百多字节且以 `version https://git-lfs.github.com/spec/v1` 开头，拿到的是 Git LFS 指针。请使用上表的下载链接，或在安装 Git LFS 后检出素材分支。

历史图像和第三方作品的来源与使用条件见[史料目录](video/005-yuanmingyuan/ATLAS.md)和[第三版素材清单](video/006-shangxia/v3/assets/)。范例库中的外部视频保留原平台入口。
