
import json
import re
from pathlib import Path
from datetime import datetime, timezone

import feedparser

FEEDS = [
    {
        "url": "https://www.franceinfo.fr/politique.rss",
        "category": "Politique"
    },
    {
        "url": "https://www.franceinfo.fr/economie.rss",
        "category": "Économie"
    },
    {
        "url": "https://www.franceinfo.fr/monde.rss",
        "category": "Monde"
    },
    {
        "url": "https://www.franceinfo.fr/titres.rss",
        "category": "France"
    }
]

DROITE_KEYWORDS = [
    "droite", "rassemblement national", "rn",
    "les républicains", "lr", "reconquête",
    "horizons", "union des droites",
    "parti républicain"
]

def clean_text(value):
    return re.sub(r"<[^>]+>", "", value or "").strip()

articles = {}

for feed_info in FEEDS:
    print("Lecture :", feed_info["category"])

    try:
        feed = feedparser.parse(feed_info["url"])

        for entry in feed.entries[:30]:
            title = clean_text(entry.get("title", ""))
            link = entry.get("link", "")

            if not title or not link:
                continue

            category = feed_info["category"]
            text_to_check = (
                title + " " + clean_text(entry.get("summary", ""))
            ).lower()

            if (
                category == "Politique"
                and any(word in text_to_check for word in DROITE_KEYWORDS)
            ):
                category = "La droite en France"

            published = entry.get("published", "")

            article = {
                "title": title,
                "summary": clean_text(entry.get("summary", ""))[:350],
                "link": link,
                "source": "Franceinfo",
                "published": published,
                "category": category
            }

            articles[link] = article

    except Exception as error:
        print("Erreur :", error)

output = {
    "last_update": datetime.now(timezone.utc).isoformat(),
    "articles": sorted(
        articles.values(),
        key=lambda item: item["published"],
        reverse=True
    )[:100]
}

Path("data").mkdir(exist_ok=True)

with open("data/actualites.json", "w", encoding="utf-8") as file:
    json.dump(output, file, ensure_ascii=False, indent=2)

print("Actualités enregistrées :", len(output["articles"]))
