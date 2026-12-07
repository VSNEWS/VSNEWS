# VsNews

[VsNews](https://www.vsnews.ai) 是 AI、科技与财经快讯站点。实时快讯、KOL 观点、行情和宏观解读都在 https://www.vsnews.ai 。正文由服务端直接输出，不执行 JavaScript 也能阅读。

VsNews publishes real-time news on AI, technology, and markets. The site is Chinese by default. Add `?lang=en` to any page for English, for example https://www.vsnews.ai/news/ai?lang=en .

## 入口

- 最新快讯：https://www.vsnews.ai/news
- 热门：https://www.vsnews.ai/news/hot
- KOL 观点：https://www.vsnews.ai/news/kol
- 行情：https://www.vsnews.ai/market
- 中文 RSS：https://www.vsnews.ai/news/rss.xml
- 英文 RSS：https://www.vsnews.ai/news/rss.xml?lang=en
- 站点地图：https://www.vsnews.ai/sitemap.xml
- 本仓库每天更新的新闻：[VsNews最新新闻](VsNews最新新闻.md)
- 按日保留的历史新闻：[新闻归档](archive/README.md)

## 频道

| 频道 | 地址 |
| --- | --- |
| AI | https://www.vsnews.ai/news/ai |
| Crypto | https://www.vsnews.ai/news/crypto |
| 美股 | https://www.vsnews.ai/news/us_equity |
| 港股 | https://www.vsnews.ai/news/hk_equity |
| 外汇 | https://www.vsnews.ai/news/forex |
| 商品 | https://www.vsnews.ai/news/commodity |
| 科技 | https://www.vsnews.ai/news/tech |
| 宏观 | https://www.vsnews.ai/news/politics |
| 债券 | https://www.vsnews.ai/news/bond |
| 体育 | https://www.vsnews.ai/news/sports |

## 给程序读

公开快讯优先用 RSS。JSON 接口为 `GET https://www.vsnews.ai/api/news/latest?lang=cn&limit=20`，返回 `title`、`url`、`time`、`category`、`source`、`summary`。`lang` 取 `cn` 或 `en`，`limit` 为 1 到 50。

详情页地址以接口或 RSS 里的链接为准，形如 `https://www.vsnews.ai/news/crypto/212047?lang=cn`。
