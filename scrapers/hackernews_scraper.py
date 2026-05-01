import httpx
from datetime import datetime, timezone

ALGOLIA_URL = "https://hn.algolia.com/api/v1/search"

AI_KEYWORDS = [
    "ai", "artificial intelligence", "machine learning", "llm", "gpt", "claude",
    "gemini", "openai", "anthropic", "deepmind", "neural", "chatgpt", "mistral",
    "llama", "agent", "copilot", "diffusion", "transformer", "benchmark", "nlp",
    "stable diffusion", "midjourney", "hugging face", "fine-tuning", "rag"
]


def _is_ai_relevant(title: str) -> bool:
    return any(kw in title.lower() for kw in AI_KEYWORDS)


def scrape_hackernews() -> list[dict]:
    stories = []

    try:
        response = httpx.get(ALGOLIA_URL, params={
            "tags": "story",
            "numericFilters": "points>50",
            "hitsPerPage": 50,
        }, timeout=15)
        data = response.json()

        for hit in data.get("hits", []):
            title = hit.get("title", "")
            if not _is_ai_relevant(title):
                continue

            url = hit.get("url") or f"https://news.ycombinator.com/item?id={hit.get('objectID')}"
            points = hit.get("points", 0)
            comments = hit.get("num_comments", 0)
            created_at = hit.get("created_at", "")

            try:
                published_at = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
            except Exception:
                published_at = datetime.now(timezone.utc)

            stories.append({
                "title": title,
                "url": url,
                "source": "Hacker News",
                "bin": "community_reaction",
                "engagement": points + comments,
                "published_at": published_at.isoformat(),
                "raw_text": title,
                "tags": [],
            })

    except Exception as e:
        print(f"  [HN] Failed: {e}")

    print(f"[HN] Scraped {len(stories)} AI stories")
    return stories


if __name__ == "__main__":
    results = scrape_hackernews()
    for r in results[:5]:
        print(f"  [{r['engagement']} pts] {r['title'][:80]}")
