import feedparser
import httpx
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

RSS_SOURCES = [
    # Bin 1 - Official Drops
    {"url": "https://openai.com/blog/rss.xml",                              "source": "OpenAI Blog",           "bin": "official_drops"},
    {"url": "https://deepmind.google/blog/rss.xml",                         "source": "Google DeepMind",       "bin": "official_drops"},
    {"url": "https://blogs.nvidia.com/feed/",                               "source": "NVIDIA AI",             "bin": "official_drops"},
    {"url": "https://huggingface.co/blog/feed.xml",                         "source": "Hugging Face",          "bin": "official_drops"},
    {"url": "https://aws.amazon.com/blogs/machine-learning/feed/",          "source": "AWS ML Blog",           "bin": "official_drops"},
    {"url": "https://www.microsoft.com/en-us/research/feed/",               "source": "Microsoft Research",    "bin": "official_drops"},

    # Bin 4 - Media Coverage
    {"url": "https://the-decoder.com/feed/",                                "source": "The Decoder",           "bin": "media_coverage"},
    {"url": "https://venturebeat.com/feed/",                                "source": "VentureBeat",           "bin": "media_coverage"},
    {"url": "https://techcrunch.com/category/artificial-intelligence/feed/","source": "TechCrunch AI",         "bin": "media_coverage"},
    {"url": "https://www.technologyreview.com/feed/",                       "source": "MIT Tech Review",       "bin": "media_coverage"},
    {"url": "https://www.theverge.com/rss/ai-artificial-intelligence/index.xml", "source": "The Verge AI",    "bin": "media_coverage"},
    {"url": "https://arstechnica.com/ai/feed/",                             "source": "Ars Technica AI",       "bin": "media_coverage"},
    {"url": "https://www.wired.com/feed/tag/artificial-intelligence/latest/rss", "source": "Wired AI",        "bin": "media_coverage"},

    # Bin 5 - Research Frontier
    {"url": "https://export.arxiv.org/rss/cs.AI",                          "source": "ArXiv cs.AI",           "bin": "research_frontier"},
    {"url": "https://export.arxiv.org/rss/cs.LG",                          "source": "ArXiv cs.LG",           "bin": "research_frontier"},
    {"url": "https://export.arxiv.org/rss/cs.CL",                          "source": "ArXiv cs.CL",           "bin": "research_frontier"},

    # Bin 7 - Curated Intel
    {"url": "https://tldr.tech/api/rss/ai",                                "source": "TLDR AI",               "bin": "curated_intel"},
    {"url": "https://rss.beehiiv.com/feeds/2R3C6Bt5wj.xml",               "source": "The Rundown AI",        "bin": "curated_intel"},
    {"url": "https://www.bensbites.com/feed",                               "source": "Ben's Bites",           "bin": "curated_intel"},
    {"url": "https://importai.substack.com/feed",                           "source": "Import AI",             "bin": "curated_intel"},
]

AI_KEYWORDS = [
    "ai", "artificial intelligence", "machine learning", "llm", "gpt", "claude",
    "gemini", "openai", "anthropic", "deepmind", "neural", "model", "chatgpt",
    "mistral", "llama", "agent", "copilot", "diffusion", "transformer", "benchmark",
    "inference", "training", "fine-tuning", "multimodal", "robotics", "automation"
]


def _parse_date(entry) -> datetime:
    for attr in ["published_parsed", "updated_parsed"]:
        val = getattr(entry, attr, None)
        if val:
            try:
                return datetime(*val[:6], tzinfo=timezone.utc)
            except Exception:
                pass
    return datetime.now(timezone.utc)


def _is_ai_relevant(title: str, summary: str) -> bool:
    text = (title + " " + summary).lower()
    return any(kw in text for kw in AI_KEYWORDS)


def _normalize(entry, source: str, bin_name: str) -> dict:
    title = entry.get("title", "").strip()
    url = entry.get("link", "").strip()
    summary = entry.get("summary", "")
    published_at = _parse_date(entry)

    return {
        "title": title,
        "url": url,
        "source": source,
        "bin": bin_name,
        "engagement": 0,
        "published_at": published_at.isoformat(),
        "raw_text": f"{title}. {summary}"[:2000],
        "tags": [],
    }


def scrape_rss() -> list[dict]:
    stories = []
    headers = {"User-Agent": "AI-Trend-Engine/1.0 (RSS Reader)"}

    for feed_config in RSS_SOURCES:
        url = feed_config["url"]
        source = feed_config["source"]
        bin_name = feed_config["bin"]

        try:
            response = httpx.get(url, headers=headers, timeout=15, follow_redirects=True)
            feed = feedparser.parse(response.text)

            for entry in feed.entries[:10]:
                title = entry.get("title", "")
                summary = entry.get("summary", "")

                # For non-AI-specific sources, filter by keyword
                if bin_name in ["media_coverage", "official_drops"]:
                    if not _is_ai_relevant(title, summary):
                        continue

                story = _normalize(entry, source, bin_name)
                if story["title"] and story["url"]:
                    stories.append(story)

        except Exception as e:
            print(f"  [RSS] Failed {source}: {e}")

    print(f"[RSS] Scraped {len(stories)} stories from {len(RSS_SOURCES)} feeds")
    return stories


if __name__ == "__main__":
    results = scrape_rss()
    for r in results[:5]:
        print(f"[{r['bin']}] {r['source']}: {r['title'][:80]}")
