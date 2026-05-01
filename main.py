import sys
import traceback
from datetime import datetime, timezone

from scrapers.rss_scraper import scrape_rss
from scrapers.hackernews_scraper import scrape_hackernews
from scrapers.youtube_scraper import scrape_youtube
from scrapers.github_scraper import scrape_github
from scrapers.html_scraper import scrape_html_sources
from scrapers.apify_scraper import scrape_apify_sources
from scrapers.trends_scraper import scrape_trends_sources
from scrapers.reddit_scraper import scrape_reddit
from pipeline.scorer import deduplicate_and_score
from pipeline.brief_generator import generate_all_briefs
from pipeline.emailer import send_daily_email
from db.client import save_daily_report


def run():
    start = datetime.now(timezone.utc)
    today = start.date().isoformat()
    print(f"\n{'='*60}")
    print(f"  AK on AI — Daily Scrape Run")
    print(f"  {start.strftime('%Y-%m-%d %H:%M UTC')}")
    print(f"{'='*60}\n")

    # ── Stage 1: Scrape all sources ─────────────────────────────
    print("[ STAGE 1 ] Scraping all sources...\n")
    all_stories = []

    scrapers = [
        ("RSS Feeds",       scrape_rss),
        ("Hacker News",     scrape_hackernews),
        ("YouTube",         scrape_youtube),
        ("GitHub Trending", scrape_github),
        ("HTML Sources",    scrape_html_sources),
        ("Google Trends",   scrape_trends_sources),
        ("Reddit",          scrape_reddit),
        ("Twitter/LinkedIn",scrape_apify_sources),
    ]

    for name, scraper_fn in scrapers:
        try:
            results = scraper_fn()
            all_stories.extend(results)
        except Exception as e:
            print(f"  [ERROR] {name} scraper failed: {e}")
            traceback.print_exc()

    print(f"\n  Total raw stories collected: {len(all_stories)}")

    if not all_stories:
        print("  No stories collected — aborting.")
        return

    # ── Stage 2: Score & Deduplicate ────────────────────────────
    print(f"\n[ STAGE 2 ] Scoring and deduplicating...\n")
    selected = deduplicate_and_score(all_stories)

    if not selected:
        print("  No stories passed deduplication — aborting.")
        return

    # ── Stage 3: Generate Content Briefs ────────────────────────
    print(f"\n[ STAGE 3 ] Generating content briefs via Claude...\n")
    enriched = generate_all_briefs(selected)

    if not enriched:
        print("  Brief generation failed — aborting.")
        return

    # ── Stage 4: Save report & Send Email ───────────────────────
    print(f"\n[ STAGE 4 ] Sending daily brief email...\n")
    story_ids = [s["id"] for s in enriched if s.get("id")]
    save_daily_report(today, story_ids)
    send_daily_email(enriched, today)

    elapsed = (datetime.now(timezone.utc) - start).seconds
    print(f"\n{'='*60}")
    print(f"  Run complete in {elapsed}s — {len(enriched)} stories in today's brief")
    print(f"{'='*60}\n")


if __name__ == "__main__":
    run()
