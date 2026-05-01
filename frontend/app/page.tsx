"use client";

import { useEffect, useState } from "react";
import { Story, Bin } from "@/lib/supabase";
import { getTodayStories, getCoverageMap } from "@/lib/queries";
import BinSection from "@/components/BinSection";
import { RefreshCw, Calendar } from "lucide-react";

const BIN_ORDER: Bin[] = [
  "official_drops",
  "insider_pulse",
  "community_reaction",
  "media_coverage",
  "research_frontier",
  "tool_radar",
  "curated_intel",
  "search_trends",
  "video_pulse",
];

export default function HomePage() {
  const [stories, setStories] = useState<Story[]>([]);
  const [coverageMap, setCoverageMap] = useState<Record<string, "filming_today" | "filmed" | "saved" | "skipped">>({});
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    try {
      const [s, c] = await Promise.all([getTodayStories(), getCoverageMap()]);
      setStories(s);
      setCoverageMap(c);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const filtered = stories.filter((s) => coverageMap[s.id] !== "skipped");
  const grouped: Record<string, Story[]> = {};
  for (const story of filtered) {
    grouped[story.bin] = grouped[story.bin] || [];
    grouped[story.bin].push(story);
  }

  const today = new Date().toLocaleDateString("en-US", {
    weekday: "long",
    month: "long",
    day: "numeric",
    year: "numeric",
  });

  return (
    <div className="max-w-5xl mx-auto p-8">
      <header className="mb-8">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold mb-1">Today&apos;s Brief</h1>
            <div className="flex items-center gap-2 text-zinc-400 text-sm">
              <Calendar size={14} />
              {today}
            </div>
          </div>
          <button
            onClick={load}
            disabled={loading}
            className="flex items-center gap-2 px-4 py-2 rounded-lg bg-zinc-900 hover:bg-zinc-800 border border-zinc-800 text-sm font-medium transition-colors disabled:opacity-50"
          >
            <RefreshCw size={14} className={loading ? "animate-spin" : ""} />
            Refresh
          </button>
        </div>

        <div className="mt-4 flex items-center gap-4 text-sm">
          <div className="px-3 py-1.5 bg-zinc-900 rounded-lg border border-zinc-800">
            <span className="text-zinc-500">Stories:</span>{" "}
            <span className="font-semibold">{filtered.length}</span>
          </div>
          <div className="px-3 py-1.5 bg-zinc-900 rounded-lg border border-zinc-800">
            <span className="text-zinc-500">Bins active:</span>{" "}
            <span className="font-semibold">{Object.keys(grouped).length}</span>
          </div>
        </div>
      </header>

      {loading ? (
        <div className="text-center py-20 text-zinc-500">Loading today&apos;s brief...</div>
      ) : filtered.length === 0 ? (
        <div className="text-center py-20">
          <div className="text-5xl mb-4">📭</div>
          <h2 className="text-xl font-semibold mb-2">No stories today</h2>
          <p className="text-zinc-500">Run the scraper to pull today&apos;s AI trends.</p>
          <code className="mt-4 inline-block px-3 py-1.5 bg-zinc-900 rounded-lg text-xs">
            python3 main.py
          </code>
        </div>
      ) : (
        BIN_ORDER.map((bin) =>
          grouped[bin] ? (
            <BinSection
              key={bin}
              bin={bin}
              stories={grouped[bin]}
              coverageMap={coverageMap}
              onUpdate={load}
            />
          ) : null
        )
      )}
    </div>
  );
}
