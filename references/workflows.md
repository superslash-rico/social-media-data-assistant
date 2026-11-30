# 常用查询

以下命令从技能目录运行。离线查询无需 TikHub Key。

```sh
python3 scripts/tikhub.py platforms
python3 scripts/tikhub.py search --platform douyin 分享链接
python3 scripts/tikhub.py describe /api/v1/douyin/web/fetch_one_video_by_share_url
```

接口文件只写普通查询参数。按端点 `describe` 显示的字段生成 JSON。长数字作品 ID 能以字符串传输时保持原字符串。

## 抖音作品和评论

1. 识别分享文本内的公开 HTTPS 抖音链接。默认用 `GET /api/v1/douyin/web/fetch_one_video_by_share_url`，`query.share_url` 传链接。
2. 读取原始响应的作品 ID、发布描述、作者、发布时间、收藏数、点赞数、评论数、分享数。按实际响应定位 `aweme_detail` 或相应作品节点。常见统计字段为 `digg_count`、`collect_count`、`comment_count`、`share_count`。不存在的字段记为未取得，明确返回 0 的字段才显示 0。
3. 有获取评论正文的需求时，再用 `GET /api/v1/douyin/web/fetch_video_comments`。传 `aweme_id`、首个 `cursor=0` 及所需 `count`，通常先查 20 条。下一页用上一次返回的游标。评论回复只在用户需要时请求。评论数与读到的评论样本量分别显示。
4. 视频分析优先检查作品详情是否给出可播放地址及封面。单独查原画链接只用于确有此需求的任务。转写/画面识别请求使用当前环境已可用的工具，并保留处理状态。播放量是独立字段，需要时单独查。

来源：[作品详情](https://docs.tikhub.io/257556744e0) · [评论](https://docs.tikhub.io/186826152e0) · [原画](https://docs.tikhub.io/312096106e0) · [播放量](https://docs.tikhub.io/186826221e0)

## 跨平台内容研究

- 抖音综合搜索用 `/api/v1/douyin/search/fetch_general_search_v1`。搜索按文档填关键词和分页状态，首次不沿用其他关键词的游标。
- X 搜索用目录内的 `/api/v1/twitter/web/fetch_search_timeline`，需要最新内容时选择 `Latest`。小红书搜索用 `/api/v1/xiaohongshu/app_v2/search_notes`，翻页时保留同一查询的搜索标识。
- 每个平台用自己的排序和时间口径，同一内容按平台作品 ID 去重。跨平台结果给代表链接、时间范围、抓取时点和各平台数据缺口。

来源：[抖音搜索](https://docs.tikhub.io/370212773e0) · [X 搜索](https://docs.tikhub.io/215701673e0) · [小红书搜索](https://docs.tikhub.io/420136398e0)

## 命令和结果

- `platforms` 列出目录中的平台及数量，`search [关键词...] --platform <代号>` 查端点，`describe <完整路径>` 查看参数。
- `balance` 只查账户余额，既用于首次绑定验收，也可单独应用户请求执行。
- `price <完整路径>` 查对应接口信息并回报余额。它本身也是 API 调用，若用户要求避免任何可能的扣费，先用 API 市场查价。价格或费用口径以 TikHub 的最新数据为准。
- `call <完整路径> --params-file <JSON>` 执行一次请求，再尝试一次最新余额查询。可选 `--output` 向新文件写入结果。
- `ok` 是业务请求状态，`balance.status` 是余额独立状态。收到成功响应但作品对象为空时，依据作品对象和可见性字段说明数据缺口。

目录基于 TikHub 官方 SDK 的固定 OpenAPI 快照，通过 `scripts/build_catalog.py` 生成。来源和摘要值内嵌在 `endpoints.json`。更新时对照官方市场和文档，检查新版参数、可调用范围和移除的接口，再验收代表业务调用及余额回执。
