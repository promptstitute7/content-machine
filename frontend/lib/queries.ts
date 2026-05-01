import { supabase, Story, CoverageEntry } from "./supabase";

export async function getTodayStories(): Promise<Story[]> {
  const today = new Date().toISOString().slice(0, 10);
  const startOfDay = `${today}T00:00:00.000Z`;

  const { data, error } = await supabase
    .from("stories")
    .select("*, content_briefs(*)")
    .gte("scraped_at", startOfDay)
    .order("published_at", { ascending: false });

  if (error) throw error;
  return data as Story[];
}

export async function getCoverageMap(): Promise<Record<string, CoverageEntry["status"]>> {
  const { data, error } = await supabase
    .from("coverage_log")
    .select("story_id, status")
    .order("logged_at", { ascending: false });

  if (error) throw error;
  const map: Record<string, CoverageEntry["status"]> = {};
  for (const entry of data || []) {
    if (!map[entry.story_id]) {
      map[entry.story_id] = entry.status;
    }
  }
  return map;
}

export async function setCoverageStatus(
  storyId: string,
  status: CoverageEntry["status"]
): Promise<void> {
  const { error } = await supabase
    .from("coverage_log")
    .insert({ story_id: storyId, status });
  if (error) throw error;
}

export async function getSavedStories(): Promise<Story[]> {
  const { data: coverage, error: covErr } = await supabase
    .from("coverage_log")
    .select("story_id")
    .eq("status", "saved");
  if (covErr) throw covErr;

  const storyIds = (coverage || []).map((c) => c.story_id);
  if (storyIds.length === 0) return [];

  const { data, error } = await supabase
    .from("stories")
    .select("*, content_briefs(*)")
    .in("id", storyIds)
    .order("scraped_at", { ascending: false });

  if (error) throw error;
  return data as Story[];
}

export async function getArchiveStories(
  filter: "all" | "filmed" | "skipped" | "saved" = "all"
): Promise<Story[]> {
  if (filter === "all") {
    const { data, error } = await supabase
      .from("stories")
      .select("*, content_briefs(*)")
      .order("scraped_at", { ascending: false })
      .limit(200);
    if (error) throw error;
    return data as Story[];
  }

  const { data: coverage, error: covErr } = await supabase
    .from("coverage_log")
    .select("story_id")
    .eq("status", filter);
  if (covErr) throw covErr;

  const storyIds = (coverage || []).map((c) => c.story_id);
  if (storyIds.length === 0) return [];

  const { data, error } = await supabase
    .from("stories")
    .select("*, content_briefs(*)")
    .in("id", storyIds)
    .order("scraped_at", { ascending: false });

  if (error) throw error;
  return data as Story[];
}

export async function getTagFrequency(days: number = 30): Promise<{ tag: string; count: number }[]> {
  const since = new Date();
  since.setDate(since.getDate() - days);

  const { data, error } = await supabase
    .from("stories")
    .select("tags")
    .gte("scraped_at", since.toISOString());
  if (error) throw error;

  const counts: Record<string, number> = {};
  for (const row of data || []) {
    for (const tag of row.tags || []) {
      counts[tag] = (counts[tag] || 0) + 1;
    }
  }

  return Object.entries(counts)
    .map(([tag, count]) => ({ tag, count }))
    .sort((a, b) => b.count - a.count)
    .slice(0, 20);
}

export async function getBinDistribution(): Promise<{ bin: string; count: number }[]> {
  const today = new Date().toISOString().slice(0, 10);
  const startOfDay = `${today}T00:00:00.000Z`;

  const { data, error } = await supabase
    .from("stories")
    .select("bin")
    .gte("scraped_at", startOfDay);
  if (error) throw error;

  const counts: Record<string, number> = {};
  for (const row of data || []) {
    counts[row.bin] = (counts[row.bin] || 0) + 1;
  }
  return Object.entries(counts).map(([bin, count]) => ({ bin, count }));
}
