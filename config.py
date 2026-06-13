import os
from dotenv import load_dotenv

load_dotenv()

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_CHANNEL_ID = os.getenv("TELEGRAM_CHANNEL_ID")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SUMMARY_INTERVAL_HOURS = int(os.getenv("SUMMARY_INTERVAL_HOURS", "4"))

RSS_FEEDS = {
    "Футбол": [
        "https://feeds.bbci.co.uk/sport/football/rss.xml",
        "https://www.espn.com/espn/rss/soccer/news",
    ],
    "Хоккей": [
        "https://feeds.bbci.co.uk/sport/ice-hockey/rss.xml",
    ],
    "Баскетбол": [
        "https://feeds.bbci.co.uk/sport/basketball/rss.xml",
    ],
    "Теннис": [
        "https://feeds.bbci.co.uk/sport/tennis/rss.xml",
    ],
    "Моторспорт": [
        "https://feeds.bbci.co.uk/sport/formula1/rss.xml",
    ],
    "Регби": [
        "https://feeds.bbci.co.uk/sport/rugby-union/rss.xml",
    ],
    "Гольф": [
        "https://feeds.bbci.co.uk/sport/golf/rss.xml",
    ],
    "MMA / Бокс": [
        "https://www.championat.com/rss/news/sport/mma/",
    ],
}
