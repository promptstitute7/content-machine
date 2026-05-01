import os
from typing import Optional
from supabase import create_client, Client
from datetime import datetime, timedelta, timezone
import config

_client: Client = None

def get_client() -> Client:
    global _client
    if _client is None:
        _client = create_client(config.SUPABASE_URL, config.SUPABASE_KEY)
    return _client


def story_exists(url: str) -> bool:
    client = get_client()
    result = client.table("stories").select("id").eq("url", url).execute()
    return len(result.data) > 0


def insert_story(story: dict) -> Optional[str]:
    client = get_client()
    try:
        result = client.table("stories").insert(story).execute()
        return result.data[0]["id"] if result.data else None
    except Exception:
        return None


def get_recent_tags(days: int = 7) -> list[str]:
    client = get_client()
    since = (datetime.now(timezone.utc) - timedelta(days=days)).isoformat()
    result = client.table("stories").select("tags").gte("scraped_at", since).execute()
    tags = []
    for row in result.data:
        tags.extend(row.get("tags") or [])
    return tags


def get_covered_urls(days: int = 14) -> list[str]:
    client = get_client()
    result = (
        client.table("coverage_log")
        .select("story_id, stories(url)")
        .in_("status", ["filmed", "skipped"])
        .execute()
    )
    return [row["stories"]["url"] for row in result.data if row.get("stories")]


def save_brief(brief: dict) -> None:
    client = get_client()
    client.table("content_briefs").insert(brief).execute()


def save_daily_report(report_date: str, story_ids: list[str]) -> None:
    client = get_client()
    client.table("daily_reports").upsert({
        "report_date": report_date,
        "story_ids": story_ids,
        "email_sent": False
    }, on_conflict="report_date").execute()


def mark_email_sent(report_date: str) -> None:
    client = get_client()
    client.table("daily_reports").update({
        "email_sent": True,
        "email_sent_at": datetime.now(timezone.utc).isoformat()
    }).eq("report_date", report_date).execute()


def get_top_stories_for_report(story_ids: list[str]) -> list[dict]:
    client = get_client()
    result = (
        client.table("stories")
        .select("*, content_briefs(*)")
        .in_("id", story_ids)
        .execute()
    )
    return result.data
