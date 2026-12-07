---
name: vsnews
description: >-
  查询 VsNews（vsnews.ai）站内快讯：最新快讯、按频道浏览（AI、加密、美股、港股、外汇、
  大宗商品、债券、科技、政治、体育）、站内搜索、读取单篇详情、查看推特账号的帖子。
  只要用户提到 vsnews、www.vsnews.ai，或要求获取 VsNews 的新闻/快讯/最新三条 AI 快讯，
  或要连接 VsNews MCP，就使用本 skill，即使用户没有明确说"调用接口"。
  只返回 VsNews 自己提供的内容，不抓取网页，不引用其他媒体。
---

# VsNews 快讯

## 原则

- 只使用 VsNews 接口返回的内容。接口没给出的，回答"VsNews 站内这次没有"，不要去别的媒体补，更不要当作 VsNews 的新闻。
- 不需要账号、API Key、OAuth。**不要带 `Authorization` 头**（带了过期 token 反而会 401）。
- 不要用浏览器渲染首页找新闻，不要抓网页正文。
- 链接一律使用接口返回的 `url` / `link`，不要自己拼。

## 选择接入方式（按顺序，选定后不再切换）

| 顺序 | 条件 | 做法 |
|---|---|---|
| A | 已有 `list_news` / `get_news` / `search_news` / `list_posts` 工具 | 直接调用工具，不要自己发请求 |
| B | 能发 HTTP | MCP：`https://www.vsnews.ai/mcp` |
| C | 不能连 MCP | 公开 JSON：`https://api-v2.mlion.ai` |
| D | JSON 也失败 | RSS 或频道页 JSON-LD |

**传输规则（B、C 通用）**：优先 `curl --http1.1`；没有 curl 就用**同一个** `httpx.Client` 复用连接。不要用 urllib，不要每次新建连接。失败时用同一种方式重试，不要换传输。

## 方式 B：MCP

端点 `https://www.vsnews.ai/mcp`，POST，请求头：

```
Content-Type: application/json
Accept: application/json, text/event-stream
```

流程：

1. 发 `initialize`，返回的 `serverInfo.name` 为 `vsnews` 即成功。
2. 响应头若带 `Mcp-Session-Id`，之后每个请求都带上；没有则无需处理。
3. 发 `notifications/initialized`（通知，无 `id`，无返回内容）。
4. 之后用 `tools/call` 查询。

响应可能是普通 JSON，也可能是 SSE（以 `data:` 开头的行），两种都要能解析。工具结果在 `result.content[].text`，若是 JSON 字符串，再解析一次。

curl 示例：

```bash
curl --http1.1 -sS 'https://www.vsnews.ai/mcp' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"vsnews","version":"1"}}}'

curl --http1.1 -sS 'https://www.vsnews.ai/mcp' \
  -H 'Content-Type: application/json' \
  -H 'Accept: application/json, text/event-stream' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"list_news","arguments":{"category":"ai","language":"cn","num":10}}}'
```

httpx 示例（整个过程共用一个 client）：

```python
import json, httpx

URL = "https://www.vsnews.ai/mcp"
HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json, text/event-stream",
}
client = httpx.Client(timeout=30.0)
_id = 0

def rpc(method, params=None, notify=False):
    global _id
    body = {"jsonrpc": "2.0", "method": method}
    if params is not None:
        body["params"] = params
    if not notify:
        _id += 1
        body["id"] = _id
    r = client.post(URL, headers=HEADERS, json=body)
    r.raise_for_status()
    if sid := r.headers.get("mcp-session-id"):
        HEADERS["Mcp-Session-Id"] = sid
    if notify or not r.text.strip():
        return None
    if "text/event-stream" in r.headers.get("content-type", ""):
        for line in r.text.splitlines():
            if line.startswith("data:"):
                msg = json.loads(line[5:].strip())
                if msg.get("id") == _id:
                    return msg
        return None
    return r.json()

rpc("initialize", {
    "protocolVersion": "2025-03-26",
    "capabilities": {},
    "clientInfo": {"name": "vsnews", "version": "1"},
})
rpc("notifications/initialized", notify=True)
res = rpc("tools/call", {"name": "list_news",
                         "arguments": {"category": "ai", "language": "cn", "num": 10}})
```

### 工具

| 工具 | 用途 | 关键参数 |
|---|---|---|
| `list_news` | 最新列表 | `category`、`language`、`important_only`、`page`（默认 1）、`num`（默认 10，最大 20） |
| `get_news` | 单篇详情 | `news_id`（字符串）+ `category`，必须来自同一条记录，不能传 `all`；`content` 才是正文 |
| `search_news` | 站内搜索 | 关键词；`news` 是快讯，`accounts` 只有推特用户名和展示名，没有帖子 |
| `list_posts` | 某推特账号的帖子 | `username` 用搜索结果里的用户名（如 `wublockchain12`），不要填中文展示名；语言不确定用 `all` |

参数取值：

- `language`：只用 `cn` 或 `en`。
- `category`：`all`、`ai`、`crypto`、`us_equity`、`hk_equity`、`forex`、`commodity`、`bond`、`tech`、`politics`、`sports`。
- 用户要某个频道就传对应 `category`，不要用 `all` 充数；只要重要快讯传 `important_only=true`。

典型流程：`list_news` 或 `search_news` → 选定一条 → 用**这条记录自己的** `news_id` 和 `category` 调 `get_news`。

## 方式 C：公开 JSON

基址 `https://api-v2.mlion.ai`，GET，无需登录。请求头：

```
Accept: application/json
User-Agent: Mozilla/5.0 (compatible; VsNewsMCP/1.7; +https://www.vsnews.ai)
```

成功时 `code` 为 `200`；列表在 `data.data`，详情就是 `data`。

```bash
curl --http1.1 -sS \
  -H 'Accept: application/json' \
  -H 'User-Agent: Mozilla/5.0 (compatible; VsNewsMCP/1.7; +https://www.vsnews.ai)' \
  'https://api-v2.mlion.ai/api/v1/news/feed/list?language=cn&category=ai&page=1&num=10'
```

- 列表：`/api/v1/news/feed/list?language=cn&category=ai&page=1&num=10`
- 详情：`/api/v1/news/feed/item?news_id=ID&category=ai&language=cn`
- 搜索：`/api/v1/search/news?q=关键词&language=cn&limit=8`

站内链接 = `https://www.vsnews.ai` + 同一条记录的 `link`（已含 `?lang=`）。

轻量备选：`GET https://www.vsnews.ai/api/news/latest?lang=cn&limit=20`，免登录。`lang` 取 `cn` 或 `en`，`limit` 为 1 到 50。返回字段：`title`、`url`、`time`、`category`、`source`、`summary`。返回全站最新，不分频道、不支持搜索。`www.vsnews.ai/api/` 下只有这一条可用，不要尝试其他路径。

## 方式 D：RSS / JSON-LD

- 全站最新：`https://www.vsnews.ai/news/rss.xml?lang=cn`（不分频道）。
- 只要某个频道：读 `https://www.vsnews.ai/news/{category}` 页面源码里的 `application/ld+json`，取 `headline` 和 `url`。这些页面由服务端直出，无需执行 JS。
- 详情页形如 `/news/<分类>/<id>`，正文在首屏 HTML 中，但地址必须用上面拿到的 `url`，不要自己按 id 拼。
- 这里仍失败或返回 403，就停止，如实告诉用户"VsNews 暂时无法访问"，不要改去别的站。

## 错误处理

- 网络错误或 5xx：用同一种传输重试 1 次，间隔 1～2 秒。
- 429：等待后重试 1 次，仍失败就停止，不要连续猛刷。
- JSON-RPC 返回 `error`：读 `error.message`，按提示修正参数（常见是 `category` 与 `news_id` 不匹配）后重试 1 次。
- 没有结果：回答"VsNews 站内暂无相关内容"。

## 禁止事项

- 不要自己拼 `/news/{id}` 或 `/news/{category}-{id}`，这两种地址已 404。
- 不要分别取一份标题、一份 id，再按下标配对：列表顶部会插入新条目，两次结果会错位。
- 不要把两次调用的结果混成一条：`category`、`news_id`、`url` 必须来自同一次返回的同一条记录。
- 不要先打开首页、`/robots.txt`、`/llms.txt` 来"探路"。
- 不要引用 `/openapi.json`、`/docs`，其中含需要登录的接口。

## 回答格式

- 每条包含：标题、发布时间、来源、`url`（原样引用）。
- 回答语言跟随用户，`language` 参数与之对应。
- `short_comment` 是 AI 短评，不是正文，引用时标注"AI 短评"。正文只取 `get_news` 的 `content`。
- 内容用自己的话概括，保留来源链接，不大段照搬全文。
- 用户没指定数量时给 5～10 条。
