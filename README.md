<div align="center">

# VsNews

**AI、科技与财经实时快讯。免登录、全文直出、终身免费，原生支持 RSS / JSON / MCP。**

[![Website](https://img.shields.io/badge/网站-vsnews.ai-blue)](https://www.vsnews.ai)
[![RSS](https://img.shields.io/badge/RSS-订阅-orange)](https://www.vsnews.ai/news/rss.xml)
[![MCP](https://img.shields.io/badge/MCP-远程服务-green)](https://www.vsnews.ai/mcp)
[![Free](https://img.shields.io/badge/价格-终身免费-brightgreen)](https://www.vsnews.ai)
[![VsNews MCP on mcprush](https://mcprush.com/badge/vsnews-mcp/score.svg?theme=light)](https://mcprush.com/to/vsnews-mcp?ref=badge)

[中文](README.md) | [English](README.en.md)

</div>

<!-- https://www.vsnews.ai/assets/logo-long-light.png -->

## 为什么用 VsNews

- **全文快讯**：每条都有完整正文和原文链接，不只是标题。
- **不用登录**：网站、RSS、JSON、MCP 全部匿名可读，不需要 API Key。
- **服务端直出**：不执行 JavaScript 也能读到正文，爬虫、AI Agent、命令行都能直接用。
- **中英双语**：任意页面加 `?lang=en` 切换英文。
- **覆盖面广**：AI、Crypto、美股、港股、外汇、商品、债券、科技、宏观、体育，共 10 个频道。
- **AI 原生**：提供远程 MCP 服务，可直接接入 Claude、Cursor 等客户端。

## 30 秒上手

| 我想要 | 怎么做 |
| --- | --- |
| 看新闻 | 打开 https://www.vsnews.ai/news |
| 订阅 | RSS：`https://www.vsnews.ai/news/rss.xml`（英文加 `?lang=en`） |
| 给 AI 用 | 添加 MCP：`https://www.vsnews.ai/mcp` |
| 写程序 | `curl 'https://www.vsnews.ai/api/news/latest?lang=cn&limit=20'` |

## 接入 MCP

MCP 服务地址：

```
https://www.vsnews.ai/mcp
```

无需账号和 API Key，只读。客户端若询问登录方式，选“不需要登录”。

**Claude Code**

```bash
claude mcp add --transport http vsnews https://www.vsnews.ai/mcp
```

**Cursor / 其他支持远程 MCP 的客户端**（在 MCP 配置文件中加入）：

```json
{
  "mcpServers": {
    "vsnews": { "url": "https://www.vsnews.ai/mcp" }
  }
}
```

**Claude Desktop / claude.ai**：设置 → Connectors → 添加自定义连接器，填入上面的地址。

| 工具 | 用途 |
| --- | --- |
| `list_news` | 最新快讯列表，可按频道、语言筛选 |
| `get_news` | 读取单篇快讯正文 |
| `search_news` | 站内搜索 |
| `list_posts` | 查看某个推特账号的帖子 |

装好后可以问：

> 给我 VsNews 最新三条 AI 快讯
> 今天美股和美元有什么重要消息？
> 搜索 VsNews 上关于比特币 ETF 的最新报道

能调出 `list_news`，且返回的链接是 `https://www.vsnews.ai/...`，就说明接入成功。

### 在 Glama 试用（推荐先试再接入）

安装到本地客户端之前，可先在 Glama 浏览工具与质量评分，并用 [MCP Inspector](https://glama.ai/mcp/inspector) 在线试调：

[![VsNews MCP connector](https://glama.ai/mcp/connectors/ai.vsnews/vsnews/badges/score.svg)](https://glama.ai/mcp/connectors/ai.vsnews/vsnews)

- Glama：https://glama.ai/mcp/connectors/ai.vsnews/vsnews
- 官方 Registry：\i.vsnews/vsnews\（[搜索](https://registry.modelcontextprotocol.io/v0.1/servers?search=vsnews)）
- 介绍页：https://www.vsnews.ai/mcp.html



## 能用来做什么

- **晨报机器人**：定时拉取 RSS，推送到 Telegram、飞书、钉钉、Discord、企业微信。
- **AI Agent 的实时信息源**：让 Agent 通过 MCP 查最新事件，再回答问题。
- **笔记与知识库**：用 RSS 同步到 Obsidian、Notion、Readwise、Feedly。
- **行情与舆情监控**：按频道和关键词做提醒，辅助研究。
- **新闻聚合与数据分析**：用 JSON 接口做二次开发。

最小示例（Python，打印最新 5 条）：

```python
import requests

r = requests.get("https://www.vsnews.ai/api/news/latest",
                 params={"lang": "cn", "limit": 5}, timeout=10)
for item in r.json():          # 若返回结构带外层字段，请按实际响应调整
    print(item["time"], item["title"], item["url"])
```

<!-- TODO: 核对 JSON 接口的实际返回结构后再确认上面的示例 -->

## 内容入口

| 内容 | 地址 |
| --- | --- |
| 最新快讯 | https://www.vsnews.ai/news |
| 热门 | https://www.vsnews.ai/news/hot |
| KOL 观点 | https://www.vsnews.ai/news/kol |
| 行情 | https://www.vsnews.ai/market |
| 中文 RSS | https://www.vsnews.ai/news/rss.xml |
| 英文 RSS | https://www.vsnews.ai/news/rss.xml?lang=en |
| 站点地图 | https://www.vsnews.ai/sitemap.xml |
| 本仓库每天更新的新闻 | [VsNews最新新闻](VsNews最新新闻.md) |
| 按日保留的历史新闻 | [新闻归档](archive/README.md) |

## 频道

| 频道 | 地址 | `category` |
| --- | --- | --- |
| AI | https://www.vsnews.ai/news/ai | `ai` |
| Crypto | https://www.vsnews.ai/news/crypto | `crypto` |
| 美股 | https://www.vsnews.ai/news/us_equity | `us_equity` |
| 港股 | https://www.vsnews.ai/news/hk_equity | `hk_equity` |
| 外汇 | https://www.vsnews.ai/news/forex | `forex` |
| 商品 | https://www.vsnews.ai/news/commodity | `commodity` |
| 科技 | https://www.vsnews.ai/news/tech | `tech` |
| 宏观 | https://www.vsnews.ai/news/politics | `politics` |
| 债券 | https://www.vsnews.ai/news/bond | `bond` |
| 体育 | https://www.vsnews.ai/news/sports | `sports` |

全部频道用 `all`。

## 信源

VsNews 汇集公开信源的快讯，经去重、分类、翻译和摘要整理后发布，每条都保留原文链接。

| 频道 | 主要信源 |
| --- | --- |
| Crypto | TechFlow 深潮、PANews、BlockBeats 律动、币安广场、CryptoNews |
| AI | AIBase、AI-BOT；OpenAI、Google AI、DeepMind、Hugging Face、NVIDIA、Meta、AWS 官方博客；TechCrunch、The Verge、MIT Technology Review |
| 美股、港股、外汇、商品、债券、科技 | 华尔街见闻；CNBC、Bloomberg、MarketWatch、Yahoo Finance、Benzinga、Seeking Alpha、Nasdaq、SCMP、FXStreet、OilPrice、新浪财经、东方财富 |
| 宏观 | BBC、BBC 中文、The Guardian、NPR、德国之声 |
| 体育 | BBC Sport、The Guardian、ESPN |
| KOL 观点 | X（Twitter）上的行业 KOL 账号 |

## 给程序读

**优先用 RSS**，稳定且各类工具都支持。

**JSON 接口**（免登录，只读）：

```bash
curl 'https://www.vsnews.ai/api/news/latest?lang=cn&limit=20'
```

| 参数 | 说明 |
| --- | --- |
| `lang` | `cn` 或 `en` |
| `limit` | 1 到 50 |

返回字段：`title`、`url`、`time`、`category`、`source`、`summary`。该接口返回全站最新，不分频道。需要按频道、搜索或读取正文时，用 MCP 或频道页。

详情页地址以接口或 RSS 返回的链接为准，形如 `https://www.vsnews.ai/news/crypto/212047?lang=cn`，请直接使用，不要根据 id 自行拼接。

频道页由服务端直出，可读取页面源码中的 `application/ld+json` 获取该频道最新条目。

## 引用与署名

使用 VsNews 内容时，请保留标题、来源和原文链接，并注明出处：

```markdown
数据来自 [VsNews](https://www.vsnews.ai)
```

## 社区与反馈

- Bug、功能建议、希望新增的信源：欢迎提 [Issue](../../issues)。
- 欢迎提交 PR：各平台的推送示例（Telegram、飞书、Discord 等）、客户端接入教程。
-  [微信群](https://static.mlion.ai/community/wechat-group.png?v=1796302510878696683) / [Telegram](https://t.me/Vsnews_ai)

## 许可与使用说明

**商业使用**：允许。个人和商业项目都可以使用 VsNews 的 RSS、JSON 接口和 MCP 服务，不需要申请，也不收费。使用时请按上文"引用与署名"保留标题、来源和原文链接，并注明出处。

**版权**：每条快讯的原文版权归原发布方所有。VsNews 提供的是整理后的标题、摘要和原文链接，不授权你转售原文全文。

**本仓库**：代码、脚本和文档使用 [MIT License](LICENSE)。

**频率限制**（按 IP 计算）：

| 方式 | 建议频率 | 上限 |
| --- | --- | --- |
| RSS | 每 5 分钟拉取一次 | 每分钟 1 次 |
| JSON 接口 `/api/news/latest` | 每分钟不超过 30 次 | 60 次/分钟 |
| MCP | 每分钟不超过 30 次 | 60 次/分钟 |
