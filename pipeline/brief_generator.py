import json
import anthropic
import config
from db.client import save_brief

BRIEF_PROMPT = """You are a content strategist for an AI YouTube channel called "AK on AI". The channel teaches regular people about AI — new tools, models, features, and industry news. The audience ranges from curious beginners to tech-savvy professionals.

Given this story, generate a content brief for a YouTube Short (under 60 seconds).

STORY:
Title: {title}
Source: {source}
Context: {raw_text}

Return a JSON object with exactly this structure:
{{
  "importance_score": <integer 1-10>,
  "audience_angle": "<one sentence: why YOUR audience specifically cares about this>",
  "tags": ["<topic1>", "<topic2>", "<topic3>"],
  "shorts_ideas": [
    {{
      "type": "NEWS",
      "hook": "<opening line — first 3 seconds of the short, must be punchy and curiosity-driven>",
      "structure": "<what happened> → <why it matters to viewer> → <what they should do/know>"
    }},
    {{
      "type": "DEMO/REACTION",
      "hook": "<opening line>",
      "structure": "<personal take or demo angle>"
    }},
    {{
      "type": "COMPARISON/EXPLAINER",
      "hook": "<opening line>",
      "structure": "<compare or explain angle>"
    }}
  ]
}}

Rules:
- Hooks must be conversational, not clickbait. Think: what would make someone stop scrolling?
- Importance score 8-10 = must cover today. 5-7 = worth covering. Below 5 = skip.
- Tags should be 2-4 specific topics (e.g. "claude", "memory", "anthropic", not "ai")
- Keep audience_angle focused on practical impact for the viewer
- Return only valid JSON, no other text"""


def generate_brief(story: dict) -> dict:
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)

    prompt = BRIEF_PROMPT.format(
        title=story.get("title", ""),
        source=story.get("source", ""),
        raw_text=story.get("raw_text", "")[:800],
    )

    try:
        message = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}]
        )

        raw = message.content[0].text.strip()
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        data = json.loads(raw)

        brief = {
            "story_id": story.get("id"),
            "importance_score": data.get("importance_score", 5),
            "audience_angle": data.get("audience_angle", ""),
            "shorts_ideas": data.get("shorts_ideas", []),
        }

        if story.get("id"):
            save_brief(brief)

        story["tags"] = data.get("tags", [])
        story["brief"] = brief
        return brief

    except Exception as e:
        print(f"  [Brief] Failed for '{story.get('title', '')[:50]}': {e}")
        return {}


def generate_all_briefs(stories: list[dict]) -> list[dict]:
    print(f"\n[Brief] Generating briefs for {len(stories)} stories...")
    enriched = []

    for story in stories:
        brief = generate_brief(story)
        if brief:
            story["brief"] = brief
            enriched.append(story)
            print(f"  ✓ [{story['bin']}] {story['title'][:55]} — Importance: {brief.get('importance_score')}/10")

    print(f"[Brief] Generated {len(enriched)} briefs")
    return enriched


if __name__ == "__main__":
    import sys
    sys.path.insert(0, ".")
    from scrapers.rss_scraper import scrape_rss
    from pipeline.scorer import deduplicate_and_score

    raw = scrape_rss()
    selected = deduplicate_and_score(raw)
    enriched = generate_all_briefs(selected[:3])

    for s in enriched:
        b = s["brief"]
        print(f"\n{'='*60}")
        print(f"[{s['bin'].upper()}] {s['title'][:70]}")
        print(f"Importance: {b['importance_score']}/10")
        print(f"Angle: {b['audience_angle']}")
        for idea in b.get("shorts_ideas", []):
            print(f"\n  [{idea['type']}]")
            print(f"  Hook: {idea['hook']}")
            print(f"  Structure: {idea['structure']}")
