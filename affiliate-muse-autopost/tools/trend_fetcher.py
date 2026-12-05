import json
import feedparser

RSS_FEEDS = [
    "https://trends.google.com/trending/rss?geo=ID",
]

def fetch_trends(limit_per_feed: int = 10) -> list[dict]:
    items = []
    for url in RSS_FEEDS:
        parsed = feedparser.parse(url)
        for entry in parsed.entries[:limit_per_feed]:
            items.append({
                "title": entry.get("title", ""),
                "link": entry.get("link", ""),
                "published": entry.get("published", ""),
            })
    return items

if __name__ == "__main__":
    data = fetch_trends()
    with open("trends_output.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"Berhasil menyimpan {len(data)} item tren ke trends_output.json")