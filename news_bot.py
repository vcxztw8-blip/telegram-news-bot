import feedparser
import requests
from datetime import datetime, timezone, timedelta
import os

TELEGRAM_TOKEN = os.environ["TELEGRAM_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]

FEEDS = [
    {"name": "公視新聞", "url": "https://news.pts.org.tw/xml/newsfeed.xml"},
    {"name": "報導者", "url": "https://www.twreporter.org/a/rss2.xml"},
]

MAX_PER_SOURCE = 5

TAIWAN_KEYWORDS = [
    "台灣", "臺灣", "台北", "兩岸", "台積電", "TSMC",
    "民進黨", "國民黨", "總統", "立法院", "taiwanese", "taiwan",
]

def is_taiwan_related(title, summary):
    text = (title + " " + summary).lower()
    return any(kw.lower() in text for kw in TAIWAN_KEYWORDS)

def fetch_news():
    today = datetime.now(timezone(timedelta(hours=8))).strftime("%Y/%m/%d")
    taiwan_news = []
    other_news = []

    for feed_info in FEEDS:
        feed = feedparser.parse(feed_info["url"])
        entries = feed.entries[:MAX_PER_SOURCE]
        for entry in entries:
            title = entry.get("title", "（無標題）")
            summary = entry.get("summary", "")
            summary = summary[:100].replace("\n", " ").strip()
            if summary and not summary.endswith("…"):
                summary += "…"
            link = entry.get("link", "")
            item = {
                "source": feed_info["name"],
                "title": title,
                "summary": summary,
                "link": link,
            }
            if is_taiwan_related(title, summary):
                taiwan_news.append(item)
            else:
                other_news.append(item)

    return today, taiwan_news, other_news

def build_message(today, taiwan_news, other_news):
    lines = [f"📰 每日新聞速報 {today}\n"]

    if taiwan_news:
        lines.append("🇹🇼 *台灣重點新聞*")
        for item in taiwan_news:
            lines.append(f"\n▍{item['title']}")
            if item["summary"]:
                lines.append(f"{item['summary']}")
            lines.append(f"🔗 {item['link']}")

    if other_news:
        lines.append(
