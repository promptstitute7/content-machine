import os
import httpx
from datetime import datetime, timezone
from dotenv import load_dotenv

load_dotenv()

YOUTUBE_API_URL = "https://www.googleapis.com/youtube/v3"

AI_SEARCH_QUERIES = [
    "artificial intelligence news",
    "ChatGPT new update",
    "Claude AI",
    "OpenAI news",
    "AI tools 2025",
    "machine learning breakthrough",
    "Gemini AI",
    "LLM news",
]

AI_CHANNELS = [
    "UCbmNph6atAoGfqLoCL_duAg",  # TwoMinutePapers
    "UCWX3yGbODI3HLqLolnhEBCg",  # AI Explained
    "UCnUYZLuoy1rq1aVMwx4aTzw",  # Andrej Karpathy
]


def _parse_date(date_str: str) -> str:
    try:
        dt = datetime.fromisoformat(date_str.replace("Z", "+00:00"))
        return dt.isoformat()
    except Exception:
        return datetime.now(timezone.utc).isoformat()


def _search_videos(query: str, api_key: str) -> list[dict]:
    stories = []
    try:
        response = httpx.get(f"{YOUTUBE_API_URL}/search", params={
            "part": "snippet",
            "q": query,
            "type": "video",
            "order": "viewCount",
            "maxResults": 5,
            "publishedAfter": "2024-01-01T00:00:00Z",
            "relevanceLanguage": "en",
            "regionCode": "US",
            "key": api_key,
        }, timeout=15)

        for item in response.json().get("items", []):
            snippet = item.get("snippet", {})
            video_id = item.get("id", {}).get("videoId", "")
            if not video_id:
                continue

            stories.append({
                "title": snippet.get("title", ""),
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "source": f"YouTube: {snippet.get('channelTitle', '')}",
                "bin": "video_pulse",
                "engagement": 0,
                "published_at": _parse_date(snippet.get("publishedAt", "")),
                "raw_text": snippet.get("description", "")[:500],
                "tags": [],
            })
    except Exception as e:
        print(f"  [YouTube] Search failed for '{query}': {e}")

    return stories


def _get_channel_videos(channel_id: str, api_key: str) -> list[dict]:
    stories = []
    try:
        response = httpx.get(f"{YOUTUBE_API_URL}/search", params={
            "part": "snippet",
            "channelId": channel_id,
            "type": "video",
            "order": "date",
            "maxResults": 3,
            "key": api_key,
        }, timeout=15)

        for item in response.json().get("items", []):
            snippet = item.get("snippet", {})
            video_id = item.get("id", {}).get("videoId", "")
            if not video_id:
                continue

            stories.append({
                "title": snippet.get("title", ""),
                "url": f"https://www.youtube.com/watch?v={video_id}",
                "source": f"YouTube: {snippet.get('channelTitle', '')}",
                "bin": "video_pulse",
                "engagement": 0,
                "published_at": _parse_date(snippet.get("publishedAt", "")),
                "raw_text": snippet.get("description", "")[:500],
                "tags": [],
            })
    except Exception as e:
        print(f"  [YouTube] Channel fetch failed {channel_id}: {e}")

    return stories


def scrape_youtube() -> list[dict]:
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        print("[YouTube] No API key found")
        return []

    stories = []

    for query in AI_SEARCH_QUERIES[:4]:
        stories.extend(_search_videos(query, api_key))

    for channel_id in AI_CHANNELS:
        stories.extend(_get_channel_videos(channel_id, api_key))

    seen = set()
    unique = []
    for s in stories:
        if s["url"] not in seen:
            seen.add(s["url"])
            unique.append(s)

    print(f"[YouTube] Scraped {len(unique)} unique videos")
    return unique


if __name__ == "__main__":
    results = scrape_youtube()
    for r in results[:5]:
        print(f"  {r['source']}: {r['title'][:80]}")
