import httpx
from bs4 import BeautifulSoup
from datetime import datetime, timezone

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

HTML_SOURCES = [
    {
        "name": "Anthropic",
        "url": "https://www.anthropic.com/news",
        "bin": "official_drops",
        "item_selector": "a[href*='/news/']",
        "title_selector": None,
        "base_url": "https://www.anthropic.com",
    },
    {
        "name": "Meta AI",
        "url": "https://ai.meta.com/blog/",
        "bin": "official_drops",
        "item_selector": "a[href*='/blog/']",
        "title_selector": None,
        "base_url": "https://ai.meta.com",
    },
    {
        "name": "Mistral AI",
        "url": "https://mistral.ai/news/",
        "bin": "official_drops",
        "item_selector": "a[href*='/news/']",
        "title_selector": None,
        "base_url": "https://mistral.ai",
    },
    {
        "name": "Cohere",
        "url": "https://cohere.com/blog",
        "bin": "official_drops",
        "item_selector": "a[href*='/blog/']",
        "title_selector": None,
        "base_url": "https://cohere.com",
    },
    {
        "name": "Stability AI",
        "url": "https://stability.ai/news",
        "bin": "official_drops",
        "item_selector": "a[href*='/news']",
        "title_selector": None,
        "base_url": "https://stability.ai",
    },
    {
        "name": "xAI",
        "url": "https://x.ai/news",
        "bin": "official_drops",
        "item_selector": "a[href*='/news']",
        "title_selector": None,
        "base_url": "https://x.ai",
    },
]


def _extract_stories(source: dict, html: str) -> list[dict]:
    stories = []
    soup = BeautifulSoup(html, "lxml")
    seen = set()

    links = soup.select(source["item_selector"])
    for link in links[:15]:
        title = link.get_text(strip=True)
        href = link.get("href", "")

        if not title or len(title) < 10:
            continue
        if href in seen:
            continue
        seen.add(href)

        if href.startswith("/"):
            href = source["base_url"] + href
        elif not href.startswith("http"):
            continue

        if href == source["url"]:
            continue

        stories.append({
            "title": title[:200],
            "url": href,
            "source": source["name"],
            "bin": source["bin"],
            "engagement": 0,
            "published_at": datetime.now(timezone.utc).isoformat(),
            "raw_text": title,
            "tags": [],
        })

    return stories[:5]


def scrape_html_sources() -> list[dict]:
    all_stories = []

    for source in HTML_SOURCES:
        try:
            response = httpx.get(
                source["url"],
                headers=HEADERS,
                timeout=15,
                follow_redirects=True
            )
            if response.status_code == 200:
                stories = _extract_stories(source, response.text)
                all_stories.extend(stories)
                print(f"  [HTML] {source['name']}: {len(stories)} stories")
            else:
                print(f"  [HTML] {source['name']}: HTTP {response.status_code}")
        except Exception as e:
            print(f"  [HTML] {source['name']}: Failed — {e}")

    print(f"[HTML] Scraped {len(all_stories)} stories total")
    return all_stories


if __name__ == "__main__":
    results = scrape_html_sources()
    for r in results[:5]:
        print(f"  [{r['source']}] {r['title'][:80]}")
