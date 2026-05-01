import os
import httpx
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

APIFY_BASE = "https://api.apify.com/v2"

TWITTER_HANDLES = [
    "sama", "gdb", "karpathy", "ylecun", "demishassabis",
    "DarioAmodei", "DanielaAmodei", "jensenhuang", "DrJimFan",
    "emollick", "rohanpaul_ai", "AIExplainedYT",
    "OpenAI", "AnthropicAI", "GoogleDeepMind", "MistralAI", "huggingface"
]

LINKEDIN_PAGES = [
    "https://www.linkedin.com/company/openai",
    "https://www.linkedin.com/company/anthropicresearch",
    "https://www.linkedin.com/company/googledeepmind",
    "https://www.linkedin.com/in/samaltman",
    "https://www.linkedin.com/in/andrej-karpathy-9a650716",
    "https://www.linkedin.com/in/yann-lecun",
]

AI_KEYWORDS = [
    "ai", "llm", "gpt", "model", "claude", "gemini", "openai", "anthropic",
    "machine learning", "neural", "agent", "copilot", "chatgpt", "mistral",
    "launch", "release", "update", "new", "breakthrough", "benchmark"
]


def _is_ai_relevant(text: str) -> bool:
    return any(kw in text.lower() for kw in AI_KEYWORDS)


def _run_apify_actor(actor_id: str, input_data: dict, api_token: str, timeout: int = 120) -> list:
    try:
        response = httpx.post(
            f"{APIFY_BASE}/acts/{actor_id}/run-sync-get-dataset-items",
            params={"token": api_token},
            json=input_data,
            timeout=timeout
        )
        if response.status_code == 200:
            return response.json()
        else:
            print(f"  [Apify] Actor {actor_id} returned {response.status_code}")
            return []
    except Exception as e:
        print(f"  [Apify] Actor {actor_id} failed: {e}")
        return []


def scrape_twitter(api_token: str) -> list[dict]:
    stories = []

    items = _run_apify_actor(
        "apidojo~tweet-scraper",
        {
            "twitterHandles": TWITTER_HANDLES,
            "maxTweets": 5,
            "onlyVerifiedUsers": False,
        },
        api_token
    )

    for item in items:
        text = item.get("text") or item.get("full_text", "")
        if not text or not _is_ai_relevant(text):
            continue

        author = item.get("author", {}).get("userName", "unknown")
        tweet_id = item.get("id", "")
        url = f"https://twitter.com/{author}/status/{tweet_id}" if tweet_id else ""
        likes = item.get("likeCount", 0)
        retweets = item.get("retweetCount", 0)
        created_at = item.get("createdAt", "")

        try:
            published_at = datetime.fromisoformat(created_at.replace("Z", "+00:00")).isoformat()
        except Exception:
            published_at = datetime.now(timezone.utc).isoformat()

        stories.append({
            "title": f"@{author}: {text[:150]}",
            "url": url,
            "source": f"Twitter @{author}",
            "bin": "insider_pulse",
            "engagement": likes + retweets,
            "published_at": published_at,
            "raw_text": text[:1000],
            "tags": [],
        })

    print(f"[Twitter] Scraped {len(stories)} AI tweets")
    return stories


def scrape_linkedin(api_token: str) -> list[dict]:
    stories = []

    items = _run_apify_actor(
        "curious_coder~linkedin-post-search-scraper",
        {
            "profileUrls": LINKEDIN_PAGES,
            "maxPosts": 3,
        },
        api_token
    )

    for item in items:
        text = item.get("text", "")
        if not text or not _is_ai_relevant(text):
            continue

        author = item.get("authorName", "Unknown")
        url = item.get("postUrl", "")
        likes = item.get("numLikes", 0)

        stories.append({
            "title": f"{author}: {text[:150]}",
            "url": url,
            "source": f"LinkedIn: {author}",
            "bin": "insider_pulse",
            "engagement": likes,
            "published_at": datetime.now(timezone.utc).isoformat(),
            "raw_text": text[:1000],
            "tags": [],
        })

    print(f"[LinkedIn] Scraped {len(stories)} AI posts")
    return stories


def scrape_apify_sources() -> list[dict]:
    api_token = os.getenv("APIFY_API_TOKEN")
    if not api_token:
        print("[Apify] No token — skipping Twitter/LinkedIn")
        return []

    stories = []
    stories.extend(scrape_twitter(api_token))
    stories.extend(scrape_linkedin(api_token))
    return stories


if __name__ == "__main__":
    results = scrape_apify_sources()
    for r in results[:5]:
        print(f"  [{r['bin']}] {r['source']}: {r['title'][:70]}")
