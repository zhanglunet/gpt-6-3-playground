# Astra Atlas · GPT-6.3 范例库

[当前公开站点](https://astra-atlas-zhanglunet.pages.dev/) · [范例与资料 JSON](public/data.json) · [回到实验仓库](../../README.md)

2026 年 12 月 12 日的快照包含 406 条范例、41 份资料。支持分类、来源筛选、关键词搜索、收藏、列表与网格视图、导出当前筛选结果。收藏保存在访客浏览器内，换域名后不会自动转移。所有站点资源都在 [public/](public/)，可独立托管。外部作品通过原始链接打开。

## 数据说明

- 7 条官方演示按任务拆分，见 [OpenAI 发布说明](https://openai.com/zh-Hans-CN/index/introducing-gpt-6-3-astra/)。
- 13 条作者项目依据作者公开说明，5 条本站实验来自[视频目录](../../video/README.md)。模型版本没有逐项独立核验。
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

在本目录执行以下命令。站点无需打包，直接发布 public 目录。请勿将仓库根目录作为发布目录。

```sh
node --check public/app.js
python3 verify.py
python3 -m http.server 8080 --directory public
```

[wrangler.jsonc](wrangler.jsonc) 指定 Cloudflare Pages 项目名和静态目录。后续更新可用已登录目标账户的 Wrangler 从此目录部署，生产分支为 main。

```sh
wrangler pages deploy public --project-name astra-atlas-zhanglunet --branch main
python3 verify.py https://astra-atlas-zhanglunet.pages.dev
```

不要在仓库保存账户密钥。
