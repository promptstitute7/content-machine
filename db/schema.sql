-- Stories: raw scraped items from all sources
CREATE TABLE IF NOT EXISTS stories (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    title TEXT NOT NULL,
    url TEXT NOT NULL,
    source TEXT NOT NULL,
    bin TEXT NOT NULL,
    engagement INTEGER DEFAULT 0,
    score FLOAT DEFAULT 0,
    published_at TIMESTAMPTZ,
    scraped_at TIMESTAMPTZ DEFAULT NOW(),
    raw_text TEXT,
    tags TEXT[] DEFAULT '{}',
    is_duplicate BOOLEAN DEFAULT FALSE,
    UNIQUE(url)
);

-- Content briefs: AI-generated content ideas per story
CREATE TABLE IF NOT EXISTS content_briefs (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    story_id UUID REFERENCES stories(id) ON DELETE CASCADE,
    importance_score INTEGER,
    audience_angle TEXT,
    shorts_ideas JSONB,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Daily reports: each day's full email package
CREATE TABLE IF NOT EXISTS daily_reports (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    report_date DATE NOT NULL UNIQUE,
    story_ids UUID[],
    email_sent BOOLEAN DEFAULT FALSE,
    email_sent_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Coverage log: what you've filmed, skipped, or saved
CREATE TABLE IF NOT EXISTS coverage_log (
    id UUID DEFAULT gen_random_uuid() PRIMARY KEY,
    story_id UUID REFERENCES stories(id) ON DELETE CASCADE,
    status TEXT CHECK (status IN ('filming_today', 'filmed', 'saved', 'skipped')),
    logged_at TIMESTAMPTZ DEFAULT NOW()
);

-- Index for fast deduplication lookups
CREATE INDEX IF NOT EXISTS idx_stories_url ON stories(url);
CREATE INDEX IF NOT EXISTS idx_stories_scraped_at ON stories(scraped_at);
CREATE INDEX IF NOT EXISTS idx_stories_bin ON stories(bin);
CREATE INDEX IF NOT EXISTS idx_coverage_story_id ON coverage_log(story_id);
CREATE INDEX IF NOT EXISTS idx_coverage_status ON coverage_log(status);
