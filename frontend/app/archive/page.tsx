"use client";

import { useEffect, useState } from "react";
import { Story } from "@/lib/supabase";
import { getArchiveStories, getCoverageMap } from "@/lib/queries";
import StoryCard from "@/components/StoryCard";
import { Archive, Search } from "lucide-react";

type Filter = "all" | "filmed" | "skipped" | "saved";

export default function ArchivePage() {
  const [stories, setStories] = useState<Story[]>([]);
  const [coverageMap, setCoverageMap] = useState<Record<string, "filming_today" | "filmed" | "saved" | "skipped">>({});
  const [filter, setFilter] = useState<Filter>("all");
  const [search, setSearch] = useState("");
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    const [s, c] = await Promise.all([getArchiveStories(filter), getCoverageMap()]);
    setStories(s);
    setCoverageMap(c);
    setLoading(false);
  };

  useEffect(() => {
    load();
  }, [filter]);

  const filtered = search
    ? stories.filter((s) =>
        s.title.toLowerCase().includes(search.toLowerCase()) ||
        s.source.toLowerCase().includes(search.toLowerCase())
      )
    : stories;

  return (
    <div className="max-w-5xl mx-auto p-8">
      <header className="mb-6">
        <div className="flex items-center gap-3 mb-1">
          <Archive className="text-zinc-400" size={28} />
          <h1 className="text-3xl font-bold">Archive</h1>
        </div>
        <p className="text-zinc-400 text-sm">Every story the engine has ever surfaced.</p>
      </header>

      <div className="flex items-center gap-3 mb-6">
        <div className="relative flex-1">
          <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-zinc-500" />
          <input
            type="text"
            placeholder="Search by title or source..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full pl-10 pr-4 py-2.5 bg-zinc-900 border border-zinc-800 rounded-lg text-sm focus:outline-none focus:border-violet-500"
          />
        </div>
        <div className="flex gap-1 bg-zinc-900 border border-zinc-800 rounded-lg p-1">
          {(["all", "filmed", "saved", "skipped"] as Filter[]).map((f) => (
            <button
              key={f}
              onClick={() => setFilter(f)}
              className={`px-3 py-1.5 rounded-md text-xs font-medium transition-colors capitalize ${
                filter === f ? "bg-violet-500 text-white" : "text-zinc-400 hover:text-zinc-200"
              }`}
            >
              {f}
            </button>
          ))}
        </div>
      </div>

      {loading ? (
        <div className="text-center py-20 text-zinc-500">Loading archive...</div>
      ) : filtered.length === 0 ? (
        <div className="text-center py-20">
          <div className="text-5xl mb-4">📚</div>
          <p className="text-zinc-500">No stories match your filters.</p>
        </div>
      ) : (
        <div className="space-y-3">
          <div className="text-xs text-zinc-500 mb-2">{filtered.length} stories</div>
          {filtered.map((story) => (
            <StoryCard
              key={story.id}
              story={story}
              status={coverageMap[story.id]}
              onUpdate={load}
            />
          ))}
        </div>
      )}
    </div>
  );
}
