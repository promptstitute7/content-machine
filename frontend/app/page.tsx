"use client";

import { useEffect, useState } from "react";
import { Story, Bin, BIN_META } from "@/lib/supabase";
import { getTodayStories, getCoverageMap } from "@/lib/queries";
import BinSection from "@/components/BinSection";
import { RefreshCw, Calendar, Sparkles } from "lucide-react";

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
  const [activeBin, setActiveBin] = useState<Bin | "all">("all");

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

  const visibleBins = BIN_ORDER.filter((b) => grouped[b]);
  const showingBins = activeBin === "all" ? visibleBins : visibleBins.filter((b) => b === activeBin);

  return (
    <div className="max-w-5xl mx-auto p-8">
      {/* Header */}
      <header className="mb-6">
        <div className="flex items-start justify-between">
          <div>
            <h1 className="text-3xl font-bold mb-1.5 flex items-center gap-2">
              <Sparkles className="text-violet-400" size={26} />
              Today&apos;s Brief
            </h1>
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
      </header>

      {/* Bin filter chips */}
      {!loading && filtered.length > 0 && (
        <div className="flex items-center gap-2 mb-6 flex-wrap">
          <button
            onClick={() => setActiveBin("all")}
            className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors flex items-center gap-1.5 ${
              activeBin === "all"
                ? "bg-violet-500 text-white"
                : "bg-zinc-900 border border-zinc-800 text-zinc-400 hover:text-zinc-100"
            }`}
          >
            All
            <span className="bg-black/20 px-1.5 rounded text-[10px]">{filtered.length}</span>
          </button>
          {visibleBins.map((bin) => {
            const meta = BIN_META[bin];
            const count = grouped[bin]?.length || 0;
            return (
              <button
                key={bin}
                onClick={() => setActiveBin(bin)}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium transition-colors flex items-center gap-1.5 ${
                  activeBin === bin
                    ? "bg-violet-500 text-white"
                    : "bg-zinc-900 border border-zinc-800 text-zinc-400 hover:text-zinc-100"
                }`}
              >
                <span>{meta.emoji}</span>
                {meta.label}
                <span className="bg-black/20 px-1.5 rounded text-[10px]">{count}</span>
              </button>
            );
          })}
        </div>
      )}

      {/* Content */}
      {loading ? (
        <div className="text-center py-20 text-zinc-500">
          <RefreshCw size={24} className="animate-spin mx-auto mb-3 text-zinc-600" />
          Loading today&apos;s brief...
        </div>
      ) : filtered.length === 0 ? (
        <div className="text-center py-20">
          <div className="text-5xl mb-4">📭</div>
          <h2 className="text-xl font-semibold mb-2">No stories today</h2>
          <p className="text-zinc-500 mb-3">Run the scraper to pull today&apos;s AI trends.</p>
          <code className="inline-block px-3 py-1.5 bg-zinc-900 rounded-lg text-xs text-violet-300">
            python3 main.py
          </code>
        </div>
      ) : (
        <div>
          {showingBins.map((bin) => (
            <BinSection
              key={bin}
              bin={bin}
              stories={grouped[bin]}
              coverageMap={coverageMap}
              onUpdate={load}
            />
          ))}
        </div>
      )}
    </div>
  );
}
