import os
import httpx
from pytrends.request import TrendReq
from bs4 import BeautifulSoup
from datetime import datetime, timezone

AI_TREND_KEYWORDS = [
    "ChatGPT", "Claude AI", "Gemini AI", "artificial intelligence",
    "AI tools", "OpenAI", "LLM", "AI agent", "AI video", "AI image"
]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
}


def scrape_google_trends() -> list[dict]:
    stories = []
    try:
        pytrends = TrendReq(hl="en-US", tz=0, timeout=(10, 25))
        pytrends.build_payload(AI_TREND_KEYWORDS[:5], timeframe="now 1-d", geo="")
        related = pytrends.related_queries()

        for keyword in AI_TREND_KEYWORDS[:5]:
            data = related.get(keyword, {})
            rising = data.get("rising")
            if rising is not None and not rising.empty:
                for _, row in rising.head(3).iterrows():
                    query = row.get("query", "")
                    value = row.get("value", 0)
                    if query:
                        stories.append({
                            "title": f"Rising search: '{query}' (+{value}% related to {keyword})",
                            "url": f"https://trends.google.com/trends/explore?q={query.replace(' ', '+')}",
                            "source": "Google Trends",
                            "bin": "search_trends",
                            "engagement": int(value),
                            "published_at": datetime.now(timezone.utc).isoformat(),
                            "raw_text": f"People are increasingly searching for: {query}",
                            "tags": [],
                        })
    except Exception as e:
        print(f"  [Trends] Google Trends failed: {e}")

    print(f"[Trends] Scraped {len(stories)} trending searches")
    return stories


def scrape_product_hunt() -> list[dict]:
    stories = []
    try:
        response = httpx.get(
            "https://www.producthunt.com/feed",
            headers=HEADERS,
            timeout=15,
            follow_redirects=True
        )
        import feedparser
        feed = feedparser.parse(response.text)

        ai_keywords = ["ai", "gpt", "llm", "artificial intelligence", "machine learning",
                       "chatbot", "automation", "generative", "neural", "agent"]

        for entry in feed.entries[:30]:
            title = entry.get("title", "")
            summary = entry.get("summary", "")
            text = (title + " " + summary).lower()

            if not any(kw in text for kw in ai_keywords):
                continue

            stories.append({
                "title": title,
                "url": entry.get("link", ""),
                "source": "Product Hunt",
                "bin": "tool_radar",
                "engagement": 0,
                "published_at": datetime.now(timezone.utc).isoformat(),
                "raw_text": f"{title}. {summary}"[:500],
                "tags": [],
            })

    except Exception as e:
        print(f"  [ProductHunt] Failed: {e}")

    print(f"[ProductHunt] Scraped {len(stories)} AI tools")
    return stories


def scrape_trends_sources() -> list[dict]:
    stories = []
    stories.extend(scrape_google_trends())
    stories.extend(scrape_product_hunt())
    return stories


if __name__ == "__main__":
    results = scrape_trends_sources()
    for r in results[:5]:
        print(f"  [{r['bin']}] {r['source']}: {r['title'][:80]}")
