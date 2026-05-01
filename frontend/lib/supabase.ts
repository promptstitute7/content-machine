import { createClient } from "@supabase/supabase-js";

export const supabase = createClient(
  process.env.NEXT_PUBLIC_SUPABASE_URL!,
  process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY!
);

export type Bin =
  | "official_drops"
  | "insider_pulse"
  | "community_reaction"
  | "media_coverage"
  | "research_frontier"
  | "tool_radar"
  | "curated_intel"
  | "search_trends"
  | "video_pulse";

export interface ShortIdea {
  type: string;
  hook: string;
  structure: string;
}

export interface ContentBrief {
  id: string;
  story_id: string;
  importance_score: number;
  audience_angle: string;
  shorts_ideas: ShortIdea[];
  created_at: string;
}

export interface Story {
  id: string;
  title: string;
  url: string;
  source: string;
  bin: Bin;
  engagement: number;
  score: number;
  published_at: string;
  scraped_at: string;
  raw_text: string;
  tags: string[];
  content_briefs?: ContentBrief[];
}

export interface CoverageEntry {
  id: string;
  story_id: string;
  status: "filming_today" | "filmed" | "saved" | "skipped";
  logged_at: string;
}

export const BIN_META: Record<Bin, { label: string; emoji: string; color: string }> = {
  official_drops:     { label: "Official Drops",     emoji: "🏢", color: "from-blue-500 to-blue-600" },
  insider_pulse:      { label: "Insider Pulse",      emoji: "🐦", color: "from-sky-500 to-sky-600" },
  community_reaction: { label: "Community Reaction", emoji: "👥", color: "from-orange-500 to-orange-600" },
  media_coverage:     { label: "Media Coverage",     emoji: "📰", color: "from-rose-500 to-rose-600" },
  research_frontier:  { label: "Research Frontier",  emoji: "🔬", color: "from-purple-500 to-purple-600" },
  tool_radar:         { label: "Tool Radar",         emoji: "🛠️", color: "from-emerald-500 to-emerald-600" },
  curated_intel:      { label: "Curated Intel",      emoji: "📬", color: "from-amber-500 to-amber-600" },
  search_trends:      { label: "Search Trends",      emoji: "🔍", color: "from-pink-500 to-pink-600" },
  video_pulse:        { label: "Video Pulse",        emoji: "📹", color: "from-red-500 to-red-600" },
};
