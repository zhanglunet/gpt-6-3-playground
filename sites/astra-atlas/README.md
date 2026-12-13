# Astra Atlas · GPT-6.3 范例库

[当前公开站点](https://astra-atlas-zhanglunet.pages.dev/) · [范例与资料 JSON](public/data.json) · [回到实验仓库](../../README.md)

截至 2026 年 12 月 13 日，站内有 408 条范例和 41 份资料。外部资料截至 12 月 12 日。支持分类、来源筛选、关键词搜索、收藏、列表与网格视图、导出当前筛选结果。收藏保存在访客浏览器内，换域名后不会自动转移。静态文件存放在 [public/](public/)，首屏视频的分段读取由 [Pages Functions](functions/media/) 提供。外部作品保留原始链接。

[范例清单 CSV](exports/astra-examples.csv?raw=true) · [资料清单 CSV](exports/astra-references.csv?raw=true) · [公众号文章与素材包](../../articles/wechat/)

首页导航下方提供 GitHub 仓库、最新 Release 和网站 ZIP 包三个入口。链接直接写在 [首页](public/index.html) 的 `project-links` 区域，关闭 JavaScript 也能使用。发布新版时，请一并更新版本号、发布页地址、下载地址、文件名和包大小，并与[仓库首页](../../README.md)核对。

## 直接播放

[《圆明园 · 上下天光》第三版](https://astra-atlas-zhanglunet.pages.dev/#shangxia)在首页首屏播放。[10 秒正片](public/media/shangxia-lake.mp4?raw=true)保留宽银幕构图，[10 秒同步对照](public/media/shangxia-compare.mp4?raw=true)将第二版和第三版上下排列。点击封面即可原位播放，手机上对照画面会自动展开。点击「高清原片」可获取原有的 1920 × 816 正片或 1280 × 1280 对照片。网页使用同源 H.264 视频、AAC 立体声和 WebP 封面。播放器不自动播放，默认只加载封面，打开其他视频时暂停上一部。

清单中点击带播放标记的封面或标题即可在站内打开视频。可用「只看视频」配合搜索和来源筛选，点击「本站实验」可找到七条本站视频。收藏不会中断播放，关闭弹窗会停止播放。手机浏览器若要求再次确认，请点播放器的播放键。

- **393 条视频入口**。381 条 X 社区视频、5 条其他外部视频和 7 条本站实验。其余 15 条保留项目页或文档入口。网球演示播放原始素材，三维轨迹交互见官方页面。
- [media/](public/media/) 保存本站七条视频的网页播放版，单个文件小于 25 MiB。高清原片仍在 [video/](../../video/)。原始视频的版权说明见各项目记录。
- 外部视频直接从原平台加载，未复制到本站。浏览器会在浏览封面、播放视频或使用原帖播放器时连接相应平台。X 视频无法载入时自动切换至原帖嵌入，也可手动切换。平台登录要求、地区限制、删帖或网络状况均可能影响播放。
- 新增视频时在 [data.json](public/data.json) 相应条目中填写 `video`（可嵌入的 HTTPS 视频地址或 `media/文件名.mp4`），可选 `cover`（HTTPS 封面）、`seconds`（秒数）与 `clip`（片段说明）。无视频的条目省略这些字段。

### 影片分段读取

部分浏览器会先请求 MP4 的前两个字节。静态托管若直接返回整份文件，WebKit 可能无法播放，Chromium 可能无法拖动进度条。[视频处理代码](lib/media-range.js)只作用于首屏影片路径，依据 `Range` 返回指定区间和 `206 Partial Content`，越界返回 `416`。封面、页面和清单仍由静态服务提供。若替换网页视频，请同步 [文件大小](lib/movie-sizes.json)。`verify.py` 会检查文件大小、首屏与清单的对应关系，并在指定线上地址时抽查开头、中间、结尾和越界请求。

[浏览器验收脚本](tests/playback.py)使用 Playwright 在桌面和手机视口检查首屏可见性、视频比例、切换、跳转、重播和清单弹窗。在装有支持 H.264 与 AAC 的 Chromium 或 WebKit 的环境中，先运行本地 Wrangler，再执行以下命令。

```sh
python3 tests/playback.py http://127.0.0.1:8788/ --browser chromium
python3 tests/playback.py http://127.0.0.1:8788/ --browser webkit
```

## 数据说明

- 7 条官方演示按任务拆分，见 [OpenAI 发布说明](https://openai.com/zh-Hans-CN/index/introducing-gpt-6-3-astra/)。
- 13 条作者项目依据作者公开说明，7 条本站实验来自[视频目录](../../video/README.md)。模型版本没有逐项独立核验。
- 381 条社区索引及部分资料摘要来自 [Flowith 开放数据](https://github.com/flowith-ai/awesome-gpt-6.3-astra)（CC0）。按帖子计数，可能有多个帖子介绍同一作品。早于正式发布的帖子在详情中另有提示。原作品权利归创作者。
- 封面使用分类插画与本仓库视频截帧。JSON 的第一个数组是范例，第二个数组是参考资料。

## 自动部署

生产地址为 [astra-atlas-zhanglunet.pages.dev](https://astra-atlas-zhanglunet.pages.dev/)。[GitHub Actions 工作流](../../.github/workflows/astra-pages.yml)调用 Wrangler 将本目录下的 `public/` 上传到现有 Cloudflare Pages 项目 `astra-atlas-zhanglunet`。[原站](https://astra-examples-zhanglunet.shuo3-com.chatgpt.site)保留用于访问旧收藏，不随此工作流更新。

| 操作 | 结果 |
| --- | --- |
| 推送或合并到 `main`，改动 `sites/astra-atlas/public/**` | 检查并部署 HTML、CSS、JS、图片和清单数据 |
| 在 `main` 修改本目录的 `verify.py`、`wrangler.jsonc` 或工作流本身 | 重新检查并部署 |
| 只修改 README、视频，或推送到其他分支 | 不发布 |
| 在 [Actions](https://github.com/zhanglunet/gpt-6-3-playground/actions/workflows/astra-pages.yml) 选择 Run workflow 并选择 `main` | 手动部署当前生产分支，适合更新密钥后重试 |

### 首次授权与密钥轮换

在 [Cloudflare 令牌设置](https://dash.cloudflare.com/profile/api-tokens)创建自定义 API 令牌。只选择目标账户，授予 Cloudflare Pages 的编辑权限。在仓库的 [Actions Secrets](https://github.com/zhanglunet/gpt-6-3-playground/settings/secrets/actions) 中分别保存两项仓库密钥。

| 名称 | 值 |
| --- | --- |
| `CLOUDFLARE_ACCOUNT_ID` | Pages 项目所属的账户 ID |
| `CLOUDFLARE_API_TOKEN` | 上述 API 令牌 |

本地 Wrangler 登录不会传到 GitHub 执行器。不要把令牌放入源码、提交信息或日志。更换凭据后手动运行一次工作流。确认新令牌生效后再停用旧令牌。

### 查看发布结果

1. 打开[运行记录](https://github.com/zhanglunet/gpt-6-3-playground/actions/workflows/astra-pages.yml)，核对提交哈希和 `deploy` 任务。多个推送共享生产队列，待执行的旧版本可能被更新的提交替换。
2. `Validate website` 会检查 JavaScript 语法、数据标识、链接格式和必要资源。此步骤失败时，请修复源码再提交。
3. `Publish to Cloudflare Pages` 使用仅在该步骤注入的两项密钥。缺少密钥时先补齐，权限错误时核对令牌范围和账户。
4. `Verify public site after propagation` 会匿名读取正式网址，按 SHA-256 与仓库静态文件比对，最多尝试六次。校验失败时新版本可能已上线，请先查看 Cloudflare 部署记录。需要回退时，在 GitHub 撤销有问题的站点变更并合并到 `main`。

## 本地检查与手动发布

在本目录执行以下命令，确保 Wrangler 同时读取同级的 `functions/` 和 `lib/`。只提供静态文件的 HTTP 服务可以检查排版，不能验证影片分段读取。

```sh
node --check public/app.js
node --check public/screening.js
python3 verify.py
wrangler pages dev public --port 8788
# 在另一个终端进入同一目录
python3 verify.py http://127.0.0.1:8788
```

[wrangler.jsonc](wrangler.jsonc) 指定 Cloudflare Pages 项目名和静态目录。后续更新可用已登录目标账户的 Wrangler 从此目录部署，生产分支为 main。

```sh
wrangler pages deploy public --project-name astra-atlas-zhanglunet --branch main
python3 verify.py https://astra-atlas-zhanglunet.pages.dev
```

不要在仓库保存账户密钥。
