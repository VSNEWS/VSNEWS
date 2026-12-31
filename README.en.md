<div align="center">

# VsNews

**Real-time news on AI, tech and markets. No login, full text, free for life, with RSS / JSON / MCP built in.**

[![Website](https://img.shields.io/badge/site-vsnews.ai-blue)](https://www.vsnews.ai/?lang=en)
[![RSS](https://img.shields.io/badge/RSS-subscribe-orange)](https://www.vsnews.ai/news/rss.xml?lang=en)
[![MCP](https://img.shields.io/badge/MCP-remote-green)](https://www.vsnews.ai/mcp)
[![Free](https://img.shields.io/badge/price-free%20for%20life-brightgreen)](https://www.vsnews.ai/?lang=en)
[![VsNews MCP on mcprush](https://mcprush.com/badge/vsnews-mcp/score.svg?theme=light)](https://mcprush.com/to/vsnews-mcp?ref=badge)

[中文](README.md) | [English](README.en.md)

</div>

## Why VsNews

- **Full-text news**: every item has the complete body and a link to the original.
- **No login**: the site, RSS, JSON and MCP are all anonymous and read-only. No API key.
- **Server-rendered**: article text is in the HTML, so crawlers, AI agents and `curl` can read it without running JavaScript.
- **Bilingual**: add `?lang=en` to any page for English.
- **10 channels**: AI, Crypto, US stocks, HK stocks, FX, commodities, bonds, tech, politics/macro, sports.
- **AI-native**: a remote MCP server works with Claude, Cursor and other MCP clients.

## Quick start

| I want to | Do this |
| --- | --- |
| Read the news | https://www.vsnews.ai/news?lang=en |
| Subscribe | RSS: `https://www.vsnews.ai/news/rss.xml?lang=en` |
| Use it with an AI assistant | Add MCP server `https://www.vsnews.ai/mcp` |
| Call it from code | `curl 'https://www.vsnews.ai/api/news/latest?lang=en&limit=20'` |

## MCP setup

Server URL: `https://www.vsnews.ai/mcp`. No account or API key. Read-only. If the client asks for an auth method, choose none.

**Claude Code**

```bash
claude mcp add --transport http vsnews https://www.vsnews.ai/mcp
```

**Cursor and other clients with remote MCP support**

```json
{
  "mcpServers": {
    "vsnews": { "url": "https://www.vsnews.ai/mcp" }
  }
}
```

**Claude Desktop / claude.ai**: Settings → Connectors → add a custom connector with the URL above.

| Tool | Purpose |
| --- | --- |
| `list_news` | Latest news, filterable by channel and language |
| `get_news` | Read the full text of one item |
| `search_news` | Search the site |
| `list_posts` | Posts from a given X (Twitter) account |

Try asking:

> Give me the latest three AI headlines from VsNews.
> What moved US stocks and the dollar today?
> Search VsNews for the latest on Bitcoin ETFs.

If the client calls `list_news` and the links start with `https://www.vsnews.ai/`, the setup works.

## What you can build

- A morning-brief bot pushing RSS to Telegram, Discord, Slack or Feishu.
- A real-time news source for AI agents, via MCP.
- Notes sync to Obsidian, Notion or Readwise through RSS.
- Alerts and research tooling by channel or keyword.

```python
import requests

r = requests.get("https://www.vsnews.ai/api/news/latest",
                 params={"lang": "en", "limit": 5}, timeout=10)
for item in r.json():   # adjust if the response wraps the list in an outer field
    print(item["time"], item["title"], item["url"])
```

## Channels

| Channel | URL | `category` |
| --- | --- | --- |
| AI | https://www.vsnews.ai/news/ai?lang=en | `ai` |
| Crypto | https://www.vsnews.ai/news/crypto?lang=en | `crypto` |
| US stocks | https://www.vsnews.ai/news/us_equity?lang=en | `us_equity` |
| HK stocks | https://www.vsnews.ai/news/hk_equity?lang=en | `hk_equity` |
| FX | https://www.vsnews.ai/news/forex?lang=en | `forex` |
| Commodities | https://www.vsnews.ai/news/commodity?lang=en | `commodity` |
| Tech | https://www.vsnews.ai/news/tech?lang=en | `tech` |
| Politics / macro | https://www.vsnews.ai/news/politics?lang=en | `politics` |
| Bonds | https://www.vsnews.ai/news/bond?lang=en | `bond` |
| Sports | https://www.vsnews.ai/news/sports?lang=en | `sports` |

Use `all` for every channel. Other entry points: [hot](https://www.vsnews.ai/news/hot?lang=en), [KOL posts](https://www.vsnews.ai/news/kol?lang=en), [markets](https://www.vsnews.ai/market?lang=en), [sitemap](https://www.vsnews.ai/sitemap.xml).

## Sources

VsNews collects public sources, then deduplicates, classifies, translates and summarizes them. Each item keeps a link to the original.

| Channel | Main sources |
| --- | --- |
| Crypto | TechFlow, PANews, BlockBeats, Binance Square, CryptoNews |
| AI | AIBase, AI-BOT; official blogs of OpenAI, Google AI, DeepMind, Hugging Face, NVIDIA, Meta, AWS; TechCrunch, The Verge, MIT Technology Review |
| US/HK stocks, FX, commodities, bonds, tech | WallstreetCN; CNBC, Bloomberg, MarketWatch, Yahoo Finance, Benzinga, Seeking Alpha, Nasdaq, SCMP, FXStreet, OilPrice, Sina Finance, Eastmoney |
| Politics / macro | BBC, BBC Chinese, The Guardian, NPR, Deutsche Welle |
| Sports | BBC Sport, The Guardian, ESPN |
| KOL posts | Industry KOL accounts on X (Twitter) |

## For programs

Prefer RSS. The JSON endpoint is free and read-only:

```bash
curl 'https://www.vsnews.ai/api/news/latest?lang=en&limit=20'
```

`lang`: `cn` or `en`. `limit`: 1 to 50. Fields: `title`, `url`, `time`, `category`, `source`, `summary`. It returns the latest items site-wide, not per channel. For channel filtering, search or full text, use MCP or the channel pages. Use the `url` returned by the API or RSS as-is; don't build detail URLs from ids. Channel pages embed `application/ld+json` with the latest items.

## Attribution

When you reuse VsNews content, keep the title, source and original link, and credit us:

```markdown
Data from [VsNews](https://www.vsnews.ai)
```

## Community

Issues and PRs are welcome: new sources, bug reports, push-bot examples, client setup guides.

## License and usage

**Commercial use**: allowed. You can use the VsNews RSS feeds, JSON API and MCP server in personal and commercial projects. No application and no fee. Please follow the attribution rules above: keep the title, source and original link, and credit VsNews.

**Copyright**: the copyright of each original article belongs to its publisher. VsNews provides organized titles, summaries and links to the originals. You may not resell the full text of the original articles.

**This repository**: code, scripts and docs are under the [MIT License](LICENSE).

**Rate limits** (per IP):

| Method | Recommended | Maximum |
| --- | --- | --- |
| RSS | Poll every 5 minutes | 1 request/minute |
| JSON API `/api/news/latest` | Up to 30 requests/minute | 60 requests/minute |
| MCP | Up to 30 requests/minute | 60 requests/minute |

Requests over the limit get `429`; wait for the `Retry-After` period before retrying. If you need a higher rate or bulk historical data, open an Issue. The service is provided as is, with no SLA.

<!-- TODO: community links -->

[中文](README.md) | [English](README.en.md)
