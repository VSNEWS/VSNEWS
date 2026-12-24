---
name: vsnews
description: >-
  查询 VsNews（vsnews.ai）站内快讯：最新快讯、按频道浏览（AI、加密、美股、港股、外汇、
  大宗商品、债券、科技、宏观、体育）、站内搜索、读取单篇详情、查看推特账号的帖子。
  只要用户提到 vsnews、www.vsnews.ai 或者要求获取 VsNews 的新闻/快讯，
  或要连接 VsNews MCP，就使用本 skill，即使用户没有明确说「调用接口」。
  只返回 VsNews 自己提供的内容，不引用其他媒体。
---

# VsNews News Retrieval Skill

## 1. 核心目标

通过 VsNews 官方数据源，为用户提供最新、准确、可追溯的新闻和快讯。

支持以下功能：

- 获取最新新闻和快讯
- 获取重要快讯
- 按频道筛选新闻
- 按关键词搜索站内新闻
- 获取单篇新闻详情和正文
- 获取指定 Twitter/X 账号的帖子
- 根据用户指定的时间范围筛选新闻
- 对新闻进行分类、摘要和简要分析

只使用 VsNews 官方提供的数据。

禁止将其他新闻媒体的内容冒充为 VsNews 新闻。

## 2. 基本原则

1. VsNews 是唯一新闻数据来源。
2. 不需要账号、API Key 或 OAuth。
3. 不要添加 Authorization 请求头。
4. 优先使用实时接口或官方网页，而不是搜索引擎缓存。
5. 不得自行编造新闻标题、发布时间、来源、新闻 ID 或文章 URL。
6. 新闻 URL 必须来自 VsNews 返回的数据或官方页面中提取的链接。
7. 如果某个字段没有返回，不要自行推测。
8. 用户要求最新新闻时，必须优先获取当前最新数据，不能直接使用模型记忆或历史搜索结果。
9. 如果接口没有返回相关内容，回答「VsNews 站内暂无相关内容」。
10. 如果无法确认数据是否最新，应明确说明数据来源和时间限制。

## 3. 客户端能力检测与接入策略

不同 AI 客户端提供的工具能力不同。

不要假设所有客户端都支持 MCP、curl、Python 或通用 HTTP 请求。

根据当前实际可用工具选择接入方式。

### 接入优先级

| 优先级 | 接入方式 | 使用条件 |
|---|---|---|
| A | 原生 VsNews 工具 | 客户端已有 VsNews MCP 或专用工具 |
| B | VsNews MCP | 客户端可以发送 HTTP POST |
| C | VsNews JSON API | 客户端可以发送 HTTP GET |
| D | RSS | 客户端可以读取 XML |
| E | 官方网页 HTML | 客户端只有 Web 浏览或网页读取工具 |

重要：

- 不要因为 MCP 不可用就直接宣布无法访问 VsNews。
- 不要因为无法使用 curl 就放弃尝试。
- 不要因为 JSON API 无法访问就跳过官方网页读取。
- 如果客户端没有 HTTP 请求能力，但有网页读取工具，必须尝试方式 E。
- 选择当前客户端实际支持的最高优先级方式。
- 如果一种方式失败，可以按顺序尝试下一种方式。
- 不要重复尝试客户端明确不具备的能力。

### A. 原生工具模式

如果客户端已经提供以下工具：

- list_news
- get_news
- search_news
- list_posts

优先使用原生工具。

不要重复调用其他接口。

### B. MCP 模式

MCP 地址：

https://www.vsnews.ai/mcp

使用 HTTP POST JSON-RPC。

请求头：

Content-Type: application/json
Accept: application/json, text/event-stream

该服务采用无状态请求方式。

不需要保存 Mcp-Session-Id。
不需要 SSE。
不需要发送 notifications/initialized。

先调用 initialize：

{
  "jsonrpc": "2.0",
  "id": 1,
  "method": "initialize",
  "params": {
    "protocolVersion": "2025-03-26",
    "capabilities": {},
    "clientInfo": {
      "name": "vsnews",
      "version": "2"
    }
  }
}

确认返回的 serverInfo.name 为 vsnews。

之后调用 tools/call。

示例：

{
  "jsonrpc": "2.0",
  "id": 2,
  "method": "tools/call",
  "params": {
    "name": "list_news",
    "arguments": {
      "category": "ai",
      "language": "cn",
      "num": 10
    }
  }
}

工具结果通常位于：

result.content[].text

如果 text 是 JSON 字符串，需要再次解析。

### C. JSON API 模式

基础地址：

https://api-v2.mlion.ai

所有接口均为 GET，无需登录。

请求头：

Accept: application/json
User-Agent: Mozilla/5.0 (compatible; VsNewsMCP/2.0; +https://www.vsnews.ai)

成功时 code 通常为 200。

#### 获取新闻列表

GET：

/api/v1/news/feed/list

参数：

- language：cn 或 en
- category：新闻频道
- page：页码，默认 1
- num：每页数量，默认 10。给 agent 的建议不超过 20；接口本身最多接受 100
- important_only：1 只返回重要快讯；0 或不传表示不筛选

完整示例：

https://api-v2.mlion.ai/api/v1/news/feed/list?language=cn&category=ai&page=1&num=10

列表数据：

data.data

time 带这次请求所用时区的偏移。不传 time_zone 时，language=cn 为 +08:00，language=en 为 +00:00。传了 time_zone 就按该时区的墙钟并带上偏移，例如 2026-12-11 12:06:19+08:00。不要把 +08:00 的钟面读成 UTC，也不要再补一个 Z。

#### 获取单篇新闻

GET：

/api/v1/news/feed/item

参数：

- news_id
- category
- language

示例：

https://api-v2.mlion.ai/api/v1/news/feed/item?news_id=ID&category=ai&language=cn

必须使用列表记录中同一条新闻的 news_id 和 category。

正文使用返回的 content 字段。

站内文章地址使用同一条记录的 link 字段。

不要将 url 字段误认为 VsNews 站内文章地址，url 通常是媒体原文地址。

#### 搜索新闻

GET：

/api/v1/search/news

参数：

- q：搜索关键词
- language：cn 或 en
- limit：结果数量，默认 8，取 1 到 20

示例：

https://api-v2.mlion.ai/api/v1/search/news?q=OpenAI&language=cn&limit=8

搜索结果中的新闻位于：

data.news.items

记录包含：

- newsId
- category

搜索结果可能没有 link。

如果需要站内文章地址，必须使用同一条记录的 newsId 和 category 再调用详情接口，获取 link。

#### 轻量新闻列表 API

GET：

https://www.vsnews.ai/api/news/latest?lang=cn&category=ai&limit=20

参数：

- lang：cn 或 en
- category：频道代码
- limit：1 到 50

不传 category 时获取推荐流。传了不在频道表里的 category 会报错，不会改成推荐流。

返回成功时 code 为 0。

新闻数据位于：

data.items

常见字段：

- title
- url
- time：与 JSON 列表相同，带这次请求所用时区的偏移。不传时区时，lang=cn 为 +08:00，lang=en 为 +00:00
- category
- source
- summary

这里的 url 已经是 VsNews 站内绝对地址。

该接口不支持搜索。

不要请求 www.vsnews.ai/api/ 下未经官方文档确认的其他路径。

### D. RSS 模式

RSS 地址：

https://www.vsnews.ai/news/rss.xml?lang=cn

用于获取全站最新新闻。

如果用户要求特定频道，应优先使用对应频道页面，而不是把全站 RSS 当作频道数据。

### E. 官方网页 HTML 模式（重要：ChatGPT Web Retrieval）

本模式专门适配没有 MCP 或通用 HTTP 请求工具、但具备网页读取能力的 AI 客户端。

例如：

- ChatGPT Web Search / Open Page
- 其他只能打开网页和读取网页正文的 AI 客户端
- 不具备 curl、httpx 或 HTTP API 调用能力的客户端

此模式是正式的数据读取降级方案，不是搜索引擎搜索方案。

#### 官方频道页面

推荐流：

https://www.vsnews.ai/news

AI：

https://www.vsnews.ai/news/ai

加密：

https://www.vsnews.ai/news/crypto

美股：

https://www.vsnews.ai/news/us_equity

港股：

https://www.vsnews.ai/news/hk_equity

外汇：

https://www.vsnews.ai/news/forex

大宗商品：

https://www.vsnews.ai/news/commodity

债券：

https://www.vsnews.ai/news/bond

科技：

https://www.vsnews.ai/news/tech

宏观：

https://www.vsnews.ai/news/politics

体育：

https://www.vsnews.ai/news/sports

注意：

- 推荐流使用 /news，不要使用 /news/all。
- 频道页面使用官方分类路径。
- 不要通过首页视觉展示来推断完整新闻列表。
- 应直接打开官方新闻分类页。

#### HTML 数据提取

优先检查页面中的服务端渲染数据和结构化数据。

按以下顺序提取：

1. application/ld+json
2. JSON-LD 中的 ItemList / itemListElement
3. 页面内嵌的新闻数据或 hydration state
4. 服务端渲染的 HTML 新闻卡片
5. 页面正文中明确存在的新闻标题、时间和链接

JSON-LD 示例结构：

{
  "@type": "ItemList",
  "itemListElement": [
    {
      "@type": "ListItem",
      "item": {
        "@type": "NewsArticle",
        "headline": "新闻标题",
        "url": "https://www.vsnews.ai/news/..."
      }
    }
  ]
}

从页面中尽可能提取：

- title / headline
- publication time / datePublished。页面上看到的钟是去掉偏移后的墙钟，按访问设备的时区。JSON-LD 的 datePublished 保留偏移，例如 2026-12-11T12:06:19+08:00。没有设备时区时，中文页是 +08:00，英文页是 +00:00。不要把 +08:00 的钟面读成 UTC，也不要再补一个 Z。
- category
- source / publisher
- summary / description
- url

如果网页工具只返回提取后的页面正文，而不提供原始 HTML：

- 使用工具实际返回的新闻标题、时间、来源和链接。
- 不得声称已经解析了原始 HTML。
- 不得编造未返回的字段。
- 可以打开单篇文章继续读取正文。

#### 新闻详情页

详情页必须使用分类页或列表页实际返回的 url。

不要自行拼接新闻 ID。

详情页正文通常位于首屏 HTML 中。

尝试提取：

- headline
- datePublished
- publisher
- articleBody
- description

如果页面只提供摘要，应明确标注为摘要，不能将摘要冒充完整正文。

#### 网页读取的新鲜度验证

用户说「今天」「最新」「刚刚」时：

1. 获取当前日期和时区。
2. 直接读取 VsNews 官方分类页。
3. 检查新闻发布时间。
4. 只把符合用户时间范围的新闻列入结果。
5. 明确标注新闻发布时间及所用时区。
6. 不要把网页缓存时间误认为新闻发布时间。
7. 如果页面没有更新或没有符合时间范围的新闻，应如实说明。

如果网页读取工具无法确认页面是否实时：

- 标记为「官方页面当前可读取内容」。
- 不要声称已通过实时 API 验证。
- 不要把搜索引擎索引内容当成实时页面数据。

## 4. 工具定义与参数

### list_news

用途：获取新闻列表。

参数：

- category
- language
- important_only
- page
- num

默认：

- language = cn
- page = 1
- num = 10

最大 num = 20。

### get_news

用途：获取单篇新闻详情。

参数：

- news_id
- category
- language

默认 language = cn。

必须来自同一条列表记录。

category 不能传 all。

正文使用 content 字段。

### search_news

用途：搜索 VsNews 站内新闻。

参数：

- query：搜索关键词
- language
- limit

默认：

- language = cn
- limit = 8

limit 必须是 1 到 20 的整数。

JSON 搜索的关键词参数名是 q，不是 query。

搜索结果中的 news 每条记录包含自己的新闻 ID 和 category。

accounts 只提供 Twitter 用户名和展示名，不包含帖子内容。

### list_posts

用途：获取某个 Twitter/X 账号的帖子。

参数：

- username
- language
- page
- num

username 必须使用搜索结果中的真实用户名，例如 wublockchain12。

不要使用中文展示名。

默认：

- language = all
- page = 1
- num = 8

最大 num = 20。

注意：

- cn 只搜索中文帖子库。
- en 只搜索英文帖子库。
- 英文账号在 cn 模式下可能没有结果。

## 5. 新闻分类代码

| 分类 | category |
|---|---|
| 全部 | all |
| AI | ai |
| 加密货币 | crypto |
| 美股 | us_equity |
| 港股 | hk_equity |
| 外汇 | forex |
| 大宗商品 | commodity |
| 债券 | bond |
| 科技 | tech |
| 宏观 | politics |
| 体育 | sports |

用户指定频道时，必须传递对应 category。

不要为了方便而默认使用 all。

用户只要求重要快讯时：

- MCP 工具：important_only=true
- JSON 列表：important_only=1

## 6. 时间与新闻排序

各来源的时间口径不同：

- MCP 的 time 是 UTC，带 Z，形如 2026-12-08T02:36:36Z。换语言不会变。
- JSON 列表、详情、搜索和轻量接口的 time 带这次请求所用时区的偏移。不传 time_zone 时，中文是 +08:00，英文是 +00:00。传了 time_zone 就按该时区的墙钟并带上偏移，例如 2026-12-11 12:06:19+08:00。
- 网页上显示的钟是去掉偏移后的墙钟，按访问设备的时区。JSON-LD 的 datePublished 保留这条偏移。

偏移已经标在字段上。不要把 +08:00 的钟面读成 UTC，也不要再补一个 Z。

默认按发布时间从新到旧排序。

用户没有指定数量时：

- 一般查询：5 到 10 条
- 今日重要快讯：优先列出所有可确认的重要新闻，数量可适当增加
- 指定频道：返回该频道最新的相关内容

没有起止时间参数，不能向接口按开始、结束时间查询。list_news 只给最新数据。

all 是加密、AI、综合三张表各取最近 120 条再合并，最多 360 条，并且只扫最近14天。单个频道同样只取该表最近 120 条、最近14天。更早的日期，或落在这 360 条之外的快讯，这次查不到。

用户指定时间范围时，先取上面的最新列表，再按返回的发布时间自行筛选。不要说接口支持起止时间查询：

- 今天：按用户所在时区的当天日期过滤
- 最近 24 小时：按当前时间向前推算 24 小时
- 最近一周：在已返回的列表里向前推算 7 天
- 指定日期：只保留该日期内发布的内容

筛选后没有条目，或用户要的日期早于最近14天、不在这 360 条里：回答「VsNews 这次只能看到最近14天、最多 360 条里的最新快讯，更早的查不到」。不要改去别的媒体补，也不要编造。

如果无法确认用户时区，明确说明使用的时区。

不要混淆：

- 新闻发布时间
- 网页抓取时间
- 搜索索引更新时间
- 新闻原文媒体发布时间

新闻列表顺序不一定代表重要程度。

如果用户要求重要快讯，MCP 传 important_only=true，JSON 列表传 important_only=1。当前读取方式不支持该参数时，应说明筛选依据，不要假装完成了接口筛选。

## 7. 典型工作流程

### 获取今日重要快讯

1. 确认当前日期和用户时区。
2. 优先调用 list_news。
3. 设置 language=cn。
4. 设置 category=all。
5. 设置 important_only=true。
6. 获取足够数量的新闻。
7. 按发布时间筛选当天新闻。
8. 按重要性组织结果。
9. 保留每条新闻的 VsNews 站内链接。

如果无法使用原生工具：

- 尝试 MCP。
- MCP 不可用时尝试 JSON API。
- JSON API 不可用时尝试 RSS。
- RSS 不可用时尝试官方 HTML 页面。

### 获取某个频道的最新新闻

例如用户说：

「查一下今天最新的 AI 新闻」

参数：

category=ai
language=cn

按发布时间筛选今天发布的新闻。

### 搜索关键词

例如：

「查一下 VsNews 关于 OpenAI 的新闻」

调用 search_news。

如果客户端不支持搜索接口：

- 尝试官方页面已有的搜索功能或页面数据。
- 不要用其他媒体的搜索结果代替 VsNews 站内搜索。
- 如果无法搜索，应明确说明。

### 查看单篇新闻

1. 从列表或搜索结果中选取目标记录。
2. 读取该记录的 news_id 和 category。
3. 调用 get_news 或官方详情页。
4. 读取 content / articleBody。
5. 提取主要事实并概括。

### 查看 Twitter/X 帖子

1. 使用 search_news 获取账号信息。
2. 提取真实 username。
3. 调用 list_posts。
4. 根据发布时间筛选。
5. 保留帖子原始链接（如果有）。

## 8. 错误处理

### 网络错误或 5xx

使用当前接入方式重试一次。

建议间隔 1 到 2 秒。

如果仍然失败，再尝试下一种接入方式。

### HTTP 429

等待后重试一次。

如果仍然失败，停止请求。

不要连续大量请求。

### HTTP 403

尝试下一种官方数据读取方式。

如果所有方式都被拒绝，明确说明无法访问。

### JSON-RPC error

读取 error.message。

根据错误信息修正参数后最多重试一次。

常见原因：

- category 与 news_id 不匹配
- 参数格式错误
- 工具名称错误

### 返回空列表

回答：

「VsNews 站内暂无符合条件的新闻。」

不要从其他新闻网站补充。

### 网页无法读取

如果官方网页无法打开：

1. 尝试 RSS。
2. 如果当前客户端不支持 RSS，再尝试其他已支持的官方数据源。
3. 如果仍然失败，说明 VsNews 当前无法读取。

不要无限重试。

## 9. 数据一致性与禁止事项

严格遵守：

1. 不要自己拼接 /news/{id}。
2. 不要自己拼接 /news/{category}-{id}。
3. 不要将两次不同列表请求的标题和 ID 按下标配对。
4. category、news_id、url 必须来自同一条记录。
5. 不要将媒体原文 URL 当成 VsNews 站内 URL。
6. 不要将 short_comment 当作新闻正文。
7. 不要将搜索引擎摘要当作实时新闻列表。
8. 不要将历史缓存内容标记为刚刚发布。
9. 不要引用未经 VsNews 官方页面或接口确认的新闻。
10. 不要通过其他媒体补齐 VsNews 没有返回的内容。
11. 不要访问未经官方文档确认的 API 路径。
12. 不要通过 /openapi.json 或 /docs 获取需要登录的接口。
13. 不要先打开 robots.txt 或 llms.txt 探路。
14. 不要在无法读取原始 HTML 时声称已经解析 HTML 源码。
15. 不要在没有证据的情况下声称已成功连接 MCP。

## 10. 最终回答格式

使用用户提问的语言。

每条新闻尽可能包含：

- 新闻标题
- 发布时间
- 新闻分类
- 新闻来源
- VsNews 原文链接
- 一句话摘要

示例：

### 今日重要快讯

**1. OpenAI 发布新模型**

- 发布时间：2026-12-10 09:30
- 分类：AI
- 来源：官方公告
- 摘要：概括新闻的主要事实。
- 原文：[VsNews 新闻链接](实际返回的官方 URL)

注意：

- 链接必须使用真实返回的 URL。
- 不得自行构造链接。
- 没有来源字段时不显示来源。
- 没有发布时间时标注「发布时间未提供」。
- 摘要应忠实于新闻内容。
- short_comment 如需引用，应标记为「VsNews AI 短评」。
- 不要大段复制新闻全文。

## 11. 透明度要求

每次查询都应区分实际使用的数据来源。

可以使用以下标签：

- MCP 实时接口
- JSON API
- RSS
- VsNews 官方网页
- 搜索引擎索引（非实时数据）

如果数据来自搜索引擎索引，必须明确标注，不能将其描述为实时接口结果。

如果只获取到部分新闻，应说明这是部分结果。

如果无法确认数据新鲜度，应明确告知用户。

始终优先提供可验证的 VsNews 官方新闻链接。

---

End of VsNews Skill.
