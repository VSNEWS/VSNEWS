# VsNews

[VsNews](https://www.vsnews.ai) 是 AI、科技与财经快讯站点，提供全文最全最快的实时快讯、KOL 观点、行情和宏观解读。正文由服务端直接输出，不执行 JavaScript 也能阅读，无需登录即可访问。我们终生免费，提供各种接入方式

VsNews publishes real-time news on AI, technology, and markets. The site is Chinese by default; add `?lang=en` to any page for English, e.g. https://www.vsnews.ai/news/ai?lang=en

## 入口

| 内容 | 地址 |
| --- | --- |
| 最新快讯 | https://www.vsnews.ai/news |
| 热门 | https://www.vsnews.ai/news/hot |
| KOL 观点 | https://www.vsnews.ai/news/kol |
| 行情 | https://www.vsnews.ai/market |
| 中文 RSS | https://www.vsnews.ai/news/rss.xml |
| 英文 RSS | https://www.vsnews.ai/news/rss.xml?lang=en |
| 站点地图 | https://www.vsnews.ai/sitemap.xml |
| MCP（远程） | https://www.vsnews.ai/mcp |
| 本仓库每天更新的新闻 | [VsNews最新新闻](VsNews最新新闻.md) |
| 按日保留的历史新闻 | [新闻归档](archive/README.md) |

## 频道

| 频道 | 地址 | `category` 参数 |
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

## 给 AI 助手：接入 MCP

在支持远程 MCP 的客户端（如 Claude 等）中添加：

```
https://www.vsnews.ai/mcp
```

- 无需账号、API Key，不需要登录。客户端若询问登录方式，选"不需要登录"。
- 只读。

| 工具 | 用途 |
| --- | --- |
| `list_news` | 最新快讯列表，可按频道、语言筛选 |
| `get_news` | 读取单篇快讯正文 |
| `search_news` | 站内搜索 |
| `list_posts` | 查看某个推特账号的帖子 |

装好后可以问：「给我 VsNews 最新三条 AI 快讯」。能调出 `list_news`，且返回的链接是 `https://www.vsnews.ai/...`，就说明接入成功。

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

**详情页地址**以接口或 RSS 里返回的链接为准，形如 `https://www.vsnews.ai/news/crypto/212047?lang=cn`。请直接使用返回的链接，不要根据 id 自行拼接。

**频道页**由服务端直出，可直接读取页面源码中的 `application/ld+json` 获取该频道最新条目。

## 引用说明

使用 VsNews 内容时，请保留标题、来源和原文链接。
