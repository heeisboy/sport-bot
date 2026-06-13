import asyncio
import logging
import feedparser
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from config import RSS_FEEDS

logger = logging.getLogger(__name__)


def _fetch_feed_sync(url: str) -> list[dict]:
    try:
        resp = requests.get(url, timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        resp.raise_for_status()
    except Exception as e:
        logger.warning(f"Ошибка загрузки {url}: {e}")
        return []

    feed = feedparser.parse(resp.text)
    articles = []
    cutoff = datetime.now() - timedelta(hours=48)

    for entry in feed.entries[:15]:
        published = None
        if hasattr(entry, "published_parsed") and entry.published_parsed:
            published = datetime(*entry.published_parsed[:6])
        elif hasattr(entry, "updated_parsed") and entry.updated_parsed:
            published = datetime(*entry.updated_parsed[:6])

        if published and published < cutoff:
            continue

        summary = ""
        if hasattr(entry, "summary"):
            soup = BeautifulSoup(entry.summary, "html.parser")
            summary = soup.get_text(strip=True)[:500]

        articles.append({
            "title": entry.get("title", "Без заголовка"),
            "link": entry.get("link", ""),
            "summary": summary,
            "published": published.isoformat() if published else None,
            "source": url,
        })

    return articles


async def fetch_all_news() -> dict[str, list[dict]]:
    all_news = {}

    for sport, feeds in RSS_FEEDS.items():
        sport_articles = []
        for url in feeds:
            articles = await asyncio.to_thread(_fetch_feed_sync, url)
            sport_articles.extend(articles)
        if sport_articles:
            all_news[sport] = sport_articles[:15]
            logger.info(f"{sport}: {len(sport_articles)} новостей")

    return all_news
