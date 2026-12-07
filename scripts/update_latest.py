"""Refresh latest.md from VsNews, and mirror the dataset card when HF_TOKEN is set.

Sources, in order: JSON /api/news/latest, then RSS. A failed fetch leaves the
existing file untouched. Hugging Face upload is skipped when HF_TOKEN is absent.
"""

from __future__ import annotations

import json
import os
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
LATEST_PATH = ROOT / "VsNews最新新闻.md"
LEGACY_LATEST = ROOT / "latest.md"
ARCHIVE_DIR = ROOT / "archive"
DAY_LABEL = "VsNews新闻"
CARD_TEMPLATE = ROOT / "hf" / "README.md"
SITE = "https://www.vsnews.ai"
API_URL = f"{SITE}/api/news/latest?lang=cn&limit=8"
RSS_URL = f"{SITE}/news/rss.xml"
UA = "VsNews-index/1.0 (+https://github.com/VSNEWS/VSNEWS)"
CST = timezone(timedelta(hours=8))
HF_DATASET = "vsnews"

LABELS = {
    "ai": "AI",
    "crypto": "Crypto",
    "us_equity": "美股",
    "hk_equity": "港股",
    "forex": "外汇",
    "commodity": "商品",
    "tech": "科技",
    "politics": "宏观",
    "bond": "债券",
    "sports": "体育",
}


def fetch(url: str) -> bytes:
    req = Request(url, headers={"User-Agent": UA, "Accept": "*/*"})
    with urlopen(req, timeout=30) as resp:
        return resp.read()


def from_api() -> list[dict]:
    payload = json.loads(fetch(API_URL).decode("utf-8"))
    if payload.get("code") not in (0, None):
        raise RuntimeError(f"api code {payload.get('code')}")
    data = payload.get("data") or {}
    items = data.get("items") or []
    out = []
    for item in items:
        title = (item.get("title") or "").strip()
        url = (item.get("url") or "").strip()
        if not title or not url.startswith("http"):
            continue
        out.append({"title": title, "url": url, "summary": (item.get("summary") or "").strip(), "category": (item.get("category") or "").strip(), "time": (item.get("time") or "").strip()})
    if not out:
        raise RuntimeError("api returned no items")
    return out[:8]
def from_rss() -> list[dict]:
    root = ET.fromstring(fetch(RSS_URL))
    out = []
    for item in root.findall("./channel/item"):
        title = (item.findtext("title") or "").strip()
        url = (item.findtext("link") or "").strip()
        if not title or not url.startswith("http"):
            continue
        published = (item.findtext("pubDate") or "").strip()
        when = ""
        if published:
            try:
                when = parsedate_to_datetime(published).astimezone(CST).strftime("%Y-%m-%d %H:%M")
            except (TypeError, ValueError, OverflowError):
                when = published
        out.append({
            "title": title,
            "url": url,
            "summary": (item.findtext("description") or "").strip(),
            "category": (item.findtext("category") or "").strip(),
            "time": when,
        })
        if len(out) >= 8:
            break
    if not out:
        raise RuntimeError("rss returned no items")
    return out


def load_items() -> list[dict]:
    try:
        return from_api()
    except (HTTPError, URLError, TimeoutError, json.JSONDecodeError, RuntimeError, OSError) as exc:
        print(f"json feed unavailable, using rss: {exc}", file=sys.stderr)
    return from_rss()


def esc(text: str) -> str:
    return text.replace("\r", " ").replace("\n", " ").replace("|", "\|").strip()


def headline_lines(items: list[dict]) -> str:
    lines = []
    for item in items:
        label = LABELS.get(item["category"], item["category"])
        prefix = f"{label} · " if label else ""
        clock = f"（{esc(item["time"])}）" if item["time"] else ""
        lines.append(f"- {prefix}[{esc(item["title"])}]({item["url"]}){clock}")
        if item["summary"]:
            lines.append(f"  {esc(item["summary"])}")
    return "\n".join(lines)

def day_filename(day: str) -> str:
    return f"{day}-{DAY_LABEL}.md"


def render_latest(items: list[dict], day: str) -> str:
    body = headline_lines(items)
    return (
        f"# VsNews 最新新闻\n\n"
        f"来源：[VsNews]({SITE})，AI、科技与财经新闻。这一页是当天新闻，标题链回原文。"
        f"每一天的副本在 [VsNews新闻归档](archive/README.md)。\n\n"
        f"更新日期：{day}（北京时间）\n\n"
        f"{body}\n\n"
        f"更多新闻见 {SITE}/news ，订阅 {SITE}/news/rss.xml 。\n"
    )


def render_archive_page(items: list[dict], day: str) -> str:
    body = headline_lines(items)
    return (
        f"# {day} VsNews 新闻\n\n"
        f"来源：[VsNews]({SITE})。这是 {day}（北京时间）的 AI、科技与财经新闻，标题链回原文。\n\n"
        f"{body}\n\n"
        f"当天新闻见 [VsNews最新新闻](../VsNews最新新闻.md)，全部日期见 [新闻归档](README.md)。\n"
    )


def render_archive_index(days: list[str]) -> str:
    lines = "\n".join(f"- [{day} {DAY_LABEL}]({day_filename(day)})" for day in days) or "还没有归档。"
    return (
        f"# VsNews 新闻归档\n\n"
        f"每个工作日一份 AI、科技与财经新闻，日期为北京时间。当天内容在 [VsNews最新新闻](../VsNews最新新闻.md)。\n\n"
        f"{lines}\n"
    )


def archive_days() -> list[str]:
    if not ARCHIVE_DIR.is_dir():
        return []
    days = []
    for path in ARCHIVE_DIR.glob(f"[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]-{DAY_LABEL}.md"):
        days.append(path.name[:10])
    return sorted(set(days), reverse=True)


def remove_legacy_names() -> None:
    if LEGACY_LATEST.exists():
        LEGACY_LATEST.unlink()
        print("removed latest.md")
    if not ARCHIVE_DIR.is_dir():
        return
    for path in ARCHIVE_DIR.glob("[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9].md"):
        path.unlink()
        print(f"removed {path.relative_to(ROOT)}")
def write_if_changed(path: Path, text: str) -> None:
    previous = path.read_text(encoding="utf-8") if path.exists() else ""
    if text == previous:
        print(f"{path.relative_to(ROOT)} unchanged")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    print(f"wrote {path.relative_to(ROOT)}")


def hf_request(method: str, url: str, token: str, payload: dict | None = None, content_type: str | None = None) -> tuple[int, str]:
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    headers = {"Authorization": f"Bearer {token}", "User-Agent": UA}
    if content_type:
        headers["Content-Type"] = content_type
    req = Request(url, data=data, headers=headers, method=method)
    try:
        with urlopen(req, timeout=60) as resp:
            return resp.status, resp.read().decode("utf-8", errors="replace")
    except HTTPError as exc:
        return exc.code, exc.read().decode("utf-8", errors="replace")


def mirror_huggingface(card: str, token: str) -> None:
    status, body = hf_request("GET", "https://huggingface.co/api/whoami-v2", token)
    if status != 200:
        raise SystemExit(f"huggingface whoami failed: {status} {body[:300]}")
    namespace = json.loads(body).get("name") or ""
    if not namespace:
        raise SystemExit("huggingface whoami returned no username")
    status, body = hf_request(
        "POST",
        "https://huggingface.co/api/repos/create",
        token,
        {"name": HF_DATASET, "type": "dataset", "private": False},
        "application/json",
    )
    if status not in (200, 201, 409):
        raise SystemExit(f"create dataset failed: {status} {body[:400]}")
    status, body = hf_request(
        "POST",
        f"https://huggingface.co/api/datasets/{namespace}/{HF_DATASET}/commit/main",
        token,
        {
            "summary": "Update VsNews dataset card",
            "files": [{"path": "README.md", "content": card, "encoding": "utf-8"}],
        },
        "application/json",
    )
    if status != 200:
        raise SystemExit(f"huggingface commit failed: {status} {body[:400]}")
    print(f"updated https://huggingface.co/datasets/{namespace}/{HF_DATASET}")


def main() -> None:
    items = load_items()
    day = datetime.now(CST).strftime("%Y-%m-%d")
    write_if_changed(ARCHIVE_DIR / day_filename(day), render_archive_page(items, day))
    write_if_changed(ARCHIVE_DIR / "README.md", render_archive_index(archive_days()))
    write_if_changed(LATEST_PATH, render_latest(items, day))
    remove_legacy_names()
    token = (os.environ.get("HF_TOKEN") or "").strip()
    if not token:
        print("HF_TOKEN unset, skipped huggingface")
        return
    template = CARD_TEMPLATE.read_text(encoding="utf-8")
    section = (
        f"更新日期：{day}（北京时间）\n\n"
        f"{headline_lines(items)}\n\n"
        f"历史按日保存在 https://github.com/VSNEWS/VSNEWS/tree/main/archive 。\n"
    )
    if "<!--LATEST-->" not in template:
        raise SystemExit("hf/README.md is missing <!--LATEST-->")
    mirror_huggingface(template.replace("<!--LATEST-->", section), token)


if __name__ == "__main__":
    main()
