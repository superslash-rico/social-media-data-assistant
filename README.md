# 社媒数据助手

把公开社媒作品的链接或研究问题发给你的 OpenBot 智能体，它会用你自己的 TikHub 账户找接口、取数据、整理结果。适合内容选题、作品拆解、竞品研究和趋势跟踪。每次请求 TikHub 业务接口后，都会尝试刷新并回报账户的付费余额和免费额度。

## 把这段话发给你的 OpenBot 智能体

复制下面整段发给你平时使用的 OpenBot 智能体。智能体有本地技能管理权限时，可以自行下载、检查、安装并启用。已有 OpenBot 和 Python 3.9 或更新版本即可，安装 Skill 无需 GitHub 账户或额外的 Python 依赖。

```text
请在当前 OpenBot 智能体上安装并启用「社媒数据助手」Skill。公开仓库是 https://github.com/superslash-rico/social-media-data-assistant 。从 https://github.com/superslash-rico/social-media-data-assistant/releases/latest/download/social-media-data-assistant.zip 下载最新正式安装包。

请把 ZIP 下载到你的工作区，先检查归档路径和文件清单，再解压到新目录，保留含 SKILL.md 的 social-media-data-assistant 文件夹和其内部结构。阅读 SKILL.md、README.md 和 scripts/，确认来源与作用，按 OpenBot 的本地技能安装流程处理。

先用 list_local_skills 查本机技能库。已有这个官方 Skill 的相同版本时直接复用，避免重复注册；若已注册但尚未安装到当前智能体，用 install_local_skill 安装对应修订，已安装但停用时用 set_skill_enabled 启用。首次注册时，用 create_skill 指向工作区内含 SKILL.md 的文件夹，再读回当前智能体的技能状态确认已启用。已有较旧版本且确认来自这个仓库时，按 OpenBot 的修订流程更新，保留用户的安装设置和已有凭据；若遇到同名但来源不明的技能，请先告知我。

安装时请用 Python 3 运行 scripts/tikhub.py platforms，确认离线目录可读。完成后告诉我安装结果，并介绍三个我可以直接发给你的查询示例。安装阶段先不绑定账户、不要求提供密钥，也不调用 TikHub 数据接口。等我发出第一条实际查询，再按 Skill 引导我在 TikHub 注册、验证邮箱、创建专用 API Key，并用 OpenBot 安全表单绑定 TIKHUB_API_KEY。请勿让我把 Key 发到聊天里。
```

如果智能体无法访问 GitHub，可以把 ZIP 作为附件发给它，再发同一段指令。如果智能体没有本地技能权限，改在有权限的 OpenBot 智能体对话里发这段话。 [下载最新 Skill ZIP](https://github.com/superslash-rico/social-media-data-assistant/releases/latest/download/social-media-data-assistant.zip) · [版本记录](https://github.com/superslash-rico/social-media-data-assistant/releases)

## 这个 Skill 能做什么

| 任务 | 可以获取或处理的内容 |
| --- | --- |
| 查作品和互动 | 用公开作品链接查发布文案、话题、作者、封面，以及接口提供的点赞、收藏、评论和分享数。 |
| 查评论 | 获取公开评论正文，按需翻页或查询回复。结果附评论样本范围。 |
| 查账号、热榜与趋势 | 查询公开账号资料和作品，用热榜、关键词和时间窗口找候选话题。 |
| 跨平台研究 | 查指定平台上的关键词与代表作品，整理数据、出处和采集时间，并标明缺失字段。 |
| 拆视频 | 接口返回可用播放信息时可获取视频来源。当前智能体具备媒体分析工具时，可进一步转写口播、分析开场和画面，并结合评论样本。 |
| 了解 TikHub | 未绑定 Key 时也能离线查询平台覆盖、接口和参数，了解开通流程。实时价格以 TikHub 官方入口或账户查询结果为准。 |

首版目录收录 711 个筛选过的公开内容查询接口，覆盖抖音、TikTok、小红书、X、B 站、YouTube、微信等平台。特定字段是否可用，取决于作品状态、接口版本、账户权限和源平台。发布、点赞、私信、充值和购买数据集有各自的操作入口。 [TikHub API 市场](https://user.tikhub.io/dashboard/api-marketplace)

## 装好后可以直接这样问

- 「查这条抖音作品的文案、点赞、收藏和评论数，再给我最多 20 条公开评论。链接是……」
- 「看最近一周 X 和小红书上大家怎么讨论这个 AI 产品。每个平台给我 5 条有原始链接的代表作品。」
- 「拆解这条视频的前 10 秒，结合评论总结观众最关心的三个问题。能处理视频时给我一段开头口播转写。」
- 「我还没绑定，先介绍哪些数据比较适合做选题，以及大概怎么收费。」

## 第一次查数据

1. 智能体先检查本机是否已为它保存 `TIKHUB_API_KEY`。已有可用 Key 时会复用。
2. 第一次绑定时，在 TikHub 注册并验证邮箱，进入控制台的「API 设置 → API 密钥」，创建一把专用于该智能体的 Key，授予读取用户信息及所需数据接口的权限。
3. 在 OpenBot 弹出的安全表单填写 Key，可选择仅给当前智能体使用。表单由 OpenBot 服务器所有者或管理员提交。每位安装者使用自己的 TikHub 账户和余额。
4. 智能体查询账户验证 Key，随后继续原来的查询。首次只想了解功能时，可以先问能力和费用。

[TikHub 注册](https://user.tikhub.io/register) · [TikHub 开通指南](https://tikhub.io/getting-started) · [TikHub 计费说明](https://tikhub.io/pricing)

## 怎么看余额与费用

一次任务可能调用多个接口。例如查作品详情一次、查评论第一页一次，会有两条余额回执。每条回执按调用顺序给出付费余额、免费额度和查询时间，最后一条是最近一次刷新。像下面这样，金额仅作格式示例：

> TikHub 付费余额 $1.25 · 免费额度 $0.05 · 查询于 2026-11-30 13:30（北京时间）

看不到新余额时，智能体会显示「本次余额未刷新」，并继续交付已取到的数据。余额回执是账户快照，单个接口的价格和实际扣费请查看定价和用量日志。批量查询或多页评论可先指定样本范围。 [TikHub 使用日志](https://user.tikhub.io/dashboard/log)

## 遇到问题

| 提示或现象 | 怎么处理 |
| --- | --- |
| 还没绑定 | 与启用了 Skill 的智能体私聊，让它打开安全表单。 |
| Key 无效或权限不足 | 到 TikHub 检查 Key 的有效期、当前权限和对应接口的访问状态。 |
| 余额不足 | 检查付费余额、免费额度及该接口可用的计费方式。 |
| 请求太频繁 | 让智能体降低请求频率，并减少同时查询的页数。 |
| 作品取不到或字段缺失 | 先确认原链接仍公开可访问。删除、私密、地区限制及源平台变更都可能影响返回。 |

## 更新与文件

正式版本发布在 [GitHub Releases](https://github.com/superslash-rico/social-media-data-assistant/releases)。给原来的智能体发「请从这个仓库的最新正式版本更新已安装的社媒数据助手，并核对是否启用」，附上仓库地址即可。已有的可用 Key 继续由 OpenBot 安全保存。

- [SKILL.md](SKILL.md) 存放智能体工作流程。
- [references/workflows.md](references/workflows.md) 提供常见查询路径。
- [scripts/tikhub.py](scripts/tikhub.py) 负责选择和调用接口、返回余额回执。
- [references/NOTICE.md](references/NOTICE.md) 记录接口目录来源及第三方许可。

首版已验证本地安装、离线检索和模拟余额回执。实际扣费及扣费后余额需在自己的 TikHub 账户上验证。
