# AK on AI — Content Engine

Daily AI trend scraping engine that turns raw signal into ready-to-film YouTube Shorts ideas.

## Structure

- `scrapers/` — 8 source scrapers (RSS, HN, YouTube, Reddit, GitHub, HTML, Apify, Google Trends)
- `pipeline/` — Scoring, deduplication, Claude brief generation, email
- `db/` — Supabase client
- `frontend/` — Next.js dashboard
- `main.py` — Backend orchestrator

## Run Backend

```bash
PYTHONPATH=. python3 main.py
```

## Run Frontend

```bash
cd frontend && npm run dev
```
