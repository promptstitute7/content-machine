import os
import httpx
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

SUBREDDITS = [
    {"name": "ChatGPT",         "bin": "community_reaction"},
    {"name": "LocalLLaMA",      "bin": "community_reaction"},
    {"name": "MachineLearning", "bin": "community_reaction"},
    {"name": "artificial",      "bin": "community_reaction"},
    {"name": "singularity",     "bin": "community_reaction"},
    {"name": "StableDiffusion", "bin": "community_reaction"},
    {"name": "AIAssistants",    "bin": "community_reaction"},
    {"name": "midjourney",      "bin": "community_reaction"},
]


def scrape_reddit() -> list[dict]:
    api_token = os.getenv("APIFY_API_TOKEN")
    if not api_token:
        print("[Reddit] No Apify token — skipping")
        return []

    stories = []
    start_urls = [
        {"url": f"https://www.reddit.com/r/{sub['name']}/hot/"}
        for sub in SUBREDDITS
    ]

    try:
        response = httpx.post(
            "https://api.apify.com/v2/acts/trudax~reddit-scraper-lite/run-sync-get-dataset-items",
            params={"token": api_token, "timeout": 60},
            json={
                "startUrls": start_urls,
                "maxItems": 5 * len(SUBREDDITS),
                "proxy": {"useApifyProxy": True}
            },
            timeout=120
        )

        sub_map = {sub["name"].lower(): sub["bin"] for sub in SUBREDDITS}

        for item in response.json():
            title = item.get("title", "")
            url = item.get("url", "")
            subreddit = item.get("subreddit", "unknown")
            bin_name = sub_map.get(subreddit.lower(), "community_reaction")

            stories.append({
                "title": title,
                "url": url,
                "source": f"Reddit r/{subreddit}",
                "bin": bin_name,
                "engagement": item.get("upvotes", 0) + item.get("commentsCount", 0),
                "published_at": datetime.now(timezone.utc).isoformat(),
                "raw_text": title,
                "tags": [],
            })

    except Exception as e:
        print(f"  [Reddit/Apify] Failed: {e}")

    print(f"[Reddit] Scraped {len(stories)} posts via Apify")
    return stories


if __name__ == "__main__":
    results = scrape_reddit()
    for r in results[:5]:
        print(f"  [{r['engagement']}] {r['source']}: {r['title'][:70]}")
