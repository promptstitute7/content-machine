import httpx
from bs4 import BeautifulSoup
from datetime import datetime, timezone

GITHUB_TRENDING_URL = "https://github.com/trending"
AI_TOPICS = ["machine-learning", "deep-learning", "llm", "artificial-intelligence", "nlp", "transformers"]

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36"
}

AI_KEYWORDS = [
    "ai", "llm", "gpt", "neural", "ml", "deep learning", "transformer",
    "language model", "diffusion", "stable", "claude", "openai", "inference",
    "training", "fine-tun", "embedding", "rag", "agent", "multimodal"
]


def _is_ai_relevant(name: str, description: str) -> bool:
    text = (name + " " + description).lower()
    return any(kw in text for kw in AI_KEYWORDS)


def _scrape_trending_page(url: str) -> list[dict]:
    stories = []
    try:
        response = httpx.get(url, headers=HEADERS, timeout=15, follow_redirects=True)
        soup = BeautifulSoup(response.text, "lxml")

        for repo in soup.select("article.Box-row"):
            name_tag = repo.select_one("h2 a")
            if not name_tag:
                continue

            name = name_tag.get_text(strip=True).replace("\n", "").replace(" ", "")
            repo_url = "https://github.com" + name_tag.get("href", "")
            desc_tag = repo.select_one("p")
            description = desc_tag.get_text(strip=True) if desc_tag else ""

            if not _is_ai_relevant(name, description):
                continue

            stars_tag = repo.select_one("span[aria-label*='star']")
            stars_text = stars_tag.get_text(strip=True).replace(",", "") if stars_tag else "0"
            try:
                stars = int(stars_text.replace("k", "000").split(".")[0])
            except Exception:
                stars = 0

            stories.append({
                "title": f"{name} — {description}" if description else name,
                "url": repo_url,
                "source": "GitHub Trending",
                "bin": "tool_radar",
                "engagement": stars,
                "published_at": datetime.now(timezone.utc).isoformat(),
                "raw_text": f"{name}. {description}",
                "tags": [],
            })
    except Exception as e:
        print(f"  [GitHub] Failed scraping {url}: {e}")

    return stories


def scrape_github() -> list[dict]:
    stories = []

    # Scrape main trending page
    stories.extend(_scrape_trending_page(GITHUB_TRENDING_URL))

    # Scrape AI-specific topic pages
    for topic in AI_TOPICS[:3]:
        stories.extend(_scrape_trending_page(f"https://github.com/trending?q={topic}"))

    seen = set()
    unique = []
    for s in stories:
        if s["url"] not in seen:
            seen.add(s["url"])
            unique.append(s)

    print(f"[GitHub] Scraped {len(unique)} AI repositories")
    return unique


if __name__ == "__main__":
    results = scrape_github()
    for r in results[:5]:
        print(f"  [{r['engagement']} stars] {r['title'][:80]}")
