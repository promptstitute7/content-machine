from datetime import datetime, timezone, timedelta
from db.client import story_exists, get_recent_tags, get_covered_urls, insert_story

BIN_WEIGHTS = {
    "official_drops":    1.4,
    "insider_pulse":     1.3,
    "community_reaction":1.2,
    "media_coverage":    1.1,
    "research_frontier": 0.9,
    "tool_radar":        1.0,
    "curated_intel":     1.0,
    "search_trends":     0.9,
    "video_pulse":       0.9,
}

MAX_STORIES_PER_BIN = 2


def _recency_score(published_at: str) -> float:
    try:
        pub = datetime.fromisoformat(published_at)
        if pub.tzinfo is None:
            pub = pub.replace(tzinfo=timezone.utc)
        age_hours = (datetime.now(timezone.utc) - pub).total_seconds() / 3600
        if age_hours <= 6:
            return 30.0
        elif age_hours <= 24:
            return 20.0
        elif age_hours <= 72:
            return 10.0
        else:
            return 2.0
    except Exception:
        return 5.0


def _engagement_score(engagement: int, bin_name: str) -> float:
    if bin_name in ["community_reaction"]:
        if engagement > 5000:
            return 30.0
        elif engagement > 1000:
            return 20.0
        elif engagement > 100:
            return 10.0
        return 2.0
    elif bin_name in ["video_pulse"]:
        if engagement > 100000:
            return 30.0
        elif engagement > 10000:
            return 20.0
        return 5.0
    else:
        if engagement > 100:
            return 20.0
        elif engagement > 10:
            return 10.0
        return 5.0


def _topic_overlap_penalty(tags: list[str], recent_tags: list[str]) -> float:
    if not tags or not recent_tags:
        return 0.0
    overlap = len(set(tags) & set(recent_tags))
    return min(overlap * 5.0, 20.0)


def _compute_score(story: dict, recent_tags: list[str]) -> float:
    recency = _recency_score(story.get("published_at", ""))
    engagement = _engagement_score(story.get("engagement", 0), story.get("bin", ""))
    bin_weight = BIN_WEIGHTS.get(story.get("bin", ""), 1.0)
    overlap_penalty = _topic_overlap_penalty(story.get("tags", []), recent_tags)
    raw = (recency + engagement) * bin_weight - overlap_penalty
    return round(max(raw, 0), 2)


def deduplicate_and_score(stories: list[dict]) -> list[dict]:
    print(f"\n[Scorer] Processing {len(stories)} raw stories...")

    recent_tags = get_recent_tags(days=7)
    covered_urls = set(get_covered_urls(days=14))

    seen_urls = set()
    unique_stories = []

    for story in stories:
        url = story.get("url", "")
        if not url or url in seen_urls:
            continue
        seen_urls.add(url)

        if url in covered_urls:
            continue

        if story_exists(url):
            continue

        unique_stories.append(story)

    print(f"[Scorer] {len(unique_stories)} stories after deduplication")

    for story in unique_stories:
        story["score"] = _compute_score(story, recent_tags)

    # Group by bin, take top 2 per bin by score
    bins: dict[str, list] = {}
    for story in unique_stories:
        bin_name = story.get("bin", "unknown")
        bins.setdefault(bin_name, []).append(story)

    selected = []
    for bin_name, bin_stories in bins.items():
        top = sorted(bin_stories, key=lambda s: s["score"], reverse=True)[:MAX_STORIES_PER_BIN]
        selected.extend(top)

    # Save all selected stories to DB
    saved_ids = []
    for story in selected:
        story_id = insert_story({
            "title": story["title"],
            "url": story["url"],
            "source": story["source"],
            "bin": story["bin"],
            "engagement": story.get("engagement", 0),
            "score": story["score"],
            "published_at": story.get("published_at"),
            "raw_text": story.get("raw_text", "")[:2000],
            "tags": story.get("tags", []),
        })
        if story_id:
            story["id"] = story_id
            saved_ids.append(story_id)

    print(f"[Scorer] Selected {len(selected)} stories across {len(bins)} bins")
    return selected


if __name__ == "__main__":
    from scrapers.rss_scraper import scrape_rss
    from scrapers.hackernews_scraper import scrape_hackernews

    raw = scrape_rss() + scrape_hackernews()
    selected = deduplicate_and_score(raw)

    for s in selected:
        print(f"  [{s['bin']}] Score {s['score']} | {s['source']}: {s['title'][:60]}")
