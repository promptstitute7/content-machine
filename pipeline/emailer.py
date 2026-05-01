import resend
import config
from datetime import datetime, timezone
from db.client import mark_email_sent

resend.api_key = config.RESEND_API_KEY

BIN_EMOJIS = {
    "official_drops":     "🏢",
    "insider_pulse":      "🐦",
    "community_reaction": "👥",
    "media_coverage":     "📰",
    "research_frontier":  "🔬",
    "tool_radar":         "🛠️",
    "curated_intel":      "📬",
    "search_trends":      "🔍",
    "video_pulse":        "📹",
}

BIN_LABELS = {
    "official_drops":     "OFFICIAL DROPS",
    "insider_pulse":      "INSIDER PULSE",
    "community_reaction": "COMMUNITY REACTION",
    "media_coverage":     "MEDIA COVERAGE",
    "research_frontier":  "RESEARCH FRONTIER",
    "tool_radar":         "TOOL RADAR",
    "curated_intel":      "CURATED INTEL",
    "search_trends":      "SEARCH TRENDS",
    "video_pulse":        "VIDEO PULSE",
}


def _story_html(story: dict, index: int) -> str:
    brief = story.get("brief", {})
    importance = brief.get("importance_score", "?")
    angle = brief.get("audience_angle", "")
    ideas = brief.get("shorts_ideas", [])
    source = story.get("source", "")
    url = story.get("url", "#")
    title = story.get("title", "")

    importance_color = "#e74c3c" if importance >= 8 else "#e67e22" if importance >= 6 else "#27ae60"

    ideas_html = ""
    for idea in ideas:
        ideas_html += f"""
        <div style="margin: 8px 0; padding: 10px 14px; background: #f8f9fa; border-left: 3px solid #6c63ff; border-radius: 4px;">
            <span style="font-size: 11px; font-weight: 700; color: #6c63ff; text-transform: uppercase; letter-spacing: 0.5px;">{idea.get('type', '')}</span><br>
            <span style="font-size: 14px; font-weight: 600; color: #1a1a2e;">Hook: </span>
            <span style="font-size: 14px; color: #2d3436; font-style: italic;">"{idea.get('hook', '')}"</span><br>
            <span style="font-size: 13px; color: #636e72; margin-top: 4px; display: block;">{idea.get('structure', '')}</span>
        </div>"""

    return f"""
    <div style="margin-bottom: 28px; padding: 20px; background: #ffffff; border: 1px solid #e8ecef; border-radius: 10px; box-shadow: 0 1px 4px rgba(0,0,0,0.06);">
        <div style="display: flex; align-items: flex-start; justify-content: space-between; margin-bottom: 10px;">
            <a href="{url}" style="font-size: 16px; font-weight: 700; color: #1a1a2e; text-decoration: none; line-height: 1.4; flex: 1;">{title}</a>
            <span style="margin-left: 12px; padding: 3px 10px; background: {importance_color}; color: white; font-size: 12px; font-weight: 700; border-radius: 20px; white-space: nowrap;">{importance}/10</span>
        </div>
        <div style="font-size: 12px; color: #868e96; margin-bottom: 10px;">📡 {source}</div>
        <div style="font-size: 14px; color: #495057; margin-bottom: 14px; padding: 10px; background: #f0f4ff; border-radius: 6px;">
            <strong>Why your audience cares:</strong> {angle}
        </div>
        <div style="font-size: 13px; font-weight: 600; color: #343a40; margin-bottom: 6px;">SHORTS IDEAS:</div>
        {ideas_html}
        <div style="margin-top: 12px; text-align: right;">
            <a href="{url}" style="font-size: 12px; color: #6c63ff; text-decoration: none;">Read original →</a>
        </div>
    </div>"""


def _bin_section_html(bin_name: str, stories: list[dict]) -> str:
    emoji = BIN_EMOJIS.get(bin_name, "📌")
    label = BIN_LABELS.get(bin_name, bin_name.upper())
    stories_html = "".join(_story_html(s, i) for i, s in enumerate(stories))

    return f"""
    <div style="margin-bottom: 36px;">
        <div style="padding: 10px 16px; background: #1a1a2e; border-radius: 8px; margin-bottom: 16px;">
            <span style="font-size: 18px;">{emoji}</span>
            <span style="font-size: 15px; font-weight: 700; color: #ffffff; margin-left: 8px; letter-spacing: 0.5px;">{label}</span>
        </div>
        {stories_html}
    </div>"""


def build_email_html(stories: list[dict], report_date: str) -> str:
    date_str = datetime.fromisoformat(report_date).strftime("%B %d, %Y") if report_date else datetime.now().strftime("%B %d, %Y")

    # Group stories by bin preserving bin order
    bin_order = list(BIN_LABELS.keys())
    grouped: dict[str, list] = {}
    for story in stories:
        bin_name = story.get("bin", "unknown")
        grouped.setdefault(bin_name, []).append(story)

    sections_html = ""
    for bin_name in bin_order:
        if bin_name in grouped:
            sections_html += _bin_section_html(bin_name, grouped[bin_name])

    total = sum(len(v) for v in grouped.items())

    return f"""
<!DOCTYPE html>
<html>
<head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"></head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background: #f4f6f9;">
    <div style="max-width: 680px; margin: 0 auto; padding: 24px 16px;">

        <!-- Header -->
        <div style="background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%); padding: 28px 32px; border-radius: 12px; margin-bottom: 24px; text-align: center;">
            <div style="font-size: 28px; margin-bottom: 6px;">🤖</div>
            <h1 style="margin: 0; font-size: 22px; color: #ffffff; font-weight: 800;">AK on AI — Daily Brief</h1>
            <p style="margin: 8px 0 0; font-size: 14px; color: #a0aec0;">{date_str} • {len(stories)} stories across {len(grouped)} bins</p>
        </div>

        <!-- Stories by bin -->
        {sections_html}

        <!-- Footer -->
        <div style="text-align: center; padding: 20px; border-top: 1px solid #e8ecef; margin-top: 8px;">
            <p style="margin: 0; font-size: 12px; color: #adb5bd;">AK on AI Content Engine • Daily at 7 AM</p>
        </div>
    </div>
</body>
</html>"""


def send_daily_email(stories: list[dict], report_date: str) -> bool:
    html = build_email_html(stories, report_date)
    date_str = datetime.now().strftime("%b %d, %Y")

    try:
        resend.Emails.send({
            "from": config.RESEND_FROM_EMAIL,
            "to": [config.RESEND_TO_EMAIL],
            "subject": f"🤖 AI Brief — {date_str} ({len(stories)} stories)",
            "html": html,
        })
        mark_email_sent(report_date)
        print(f"[Email] Sent to {config.RESEND_TO_EMAIL}")
        return True
    except Exception as e:
        print(f"[Email] Failed: {e}")
        return False


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from scrapers.rss_scraper import scrape_rss
    from scrapers.hackernews_scraper import scrape_hackernews
    from pipeline.scorer import deduplicate_and_score
    from pipeline.brief_generator import generate_all_briefs

    raw = scrape_rss() + scrape_hackernews()
    selected = deduplicate_and_score(raw)
    enriched = generate_all_briefs(selected)

    today = datetime.now(timezone.utc).date().isoformat()
    send_daily_email(enriched, today)
    print("[Email] Test complete — check your inbox")
