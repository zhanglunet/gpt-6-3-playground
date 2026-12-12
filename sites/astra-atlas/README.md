# Astra Atlas · GPT-6.3 范例库

[当前公开站点](https://astra-atlas-zhanglunet.pages.dev/) · [范例与资料 JSON](public/data.json) · [回到实验仓库](../../README.md)

2026 年 12 月 12 日的快照包含 406 条范例、41 份资料。支持分类、来源筛选、关键词搜索、收藏、列表与网格视图、导出当前筛选结果。收藏保存在访客浏览器内，换域名后不会自动转移。所有站点资源都在 [public/](public/)，可独立托管。外部作品通过原始链接打开。

## 数据说明

- 7 条官方演示按任务拆分，见 [OpenAI 发布说明](https://openai.com/zh-Hans-CN/index/introducing-gpt-6-3-astra/)。
- 13 条作者项目依据作者公开说明，5 条本站实验来自[视频目录](../../video/README.md)。模型版本没有逐项独立核验。
- 381 条社区索引及部分资料摘要来自 [Flowith 开放数据](https://github.com/flowith-ai/awesome-gpt-6.3-astra)（CC0）。按帖子计数，可能有多个帖子介绍同一作品。早于正式发布的帖子在详情中另有提示。原作品权利归创作者。
- 封面使用分类插画与本仓库视频截帧。JSON 的第一个数组是范例，第二个数组是参考资料。

## 本地检查与 Cloudflare Pages

生产站点位于 Cloudflare Pages 项目 `astra-atlas-zhanglunet`，按目录直接上传。GitHub 保存源码，推送提交不会自动触发部署。[原站](https://astra-examples-zhanglunet.shuo3-com.chatgpt.site)保留用于访问旧收藏。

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
