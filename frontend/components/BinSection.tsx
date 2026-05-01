"use client";

import { useState } from "react";
import { Story, BIN_META, Bin } from "@/lib/supabase";
import { ChevronDown, ChevronUp } from "lucide-react";
import StoryCard from "./StoryCard";

interface Props {
  bin: Bin;
  stories: Story[];
  coverageMap?: Record<string, "filming_today" | "filmed" | "saved" | "skipped">;
  onUpdate?: () => void;
  defaultOpen?: boolean;
}

export default function BinSection({ bin, stories, coverageMap, onUpdate, defaultOpen = true }: Props) {
  const [open, setOpen] = useState(defaultOpen);
  const meta = BIN_META[bin];
  if (!stories.length) return null;

  // Sort by published_at descending (newest first)
  const sorted = [...stories].sort((a, b) => {
    const aTime = new Date(a.published_at || a.scraped_at).getTime();
    const bTime = new Date(b.published_at || b.scraped_at).getTime();
    return bTime - aTime;
  });

  return (
    <section className="mb-6">
      <button
        onClick={() => setOpen(!open)}
        className="w-full flex items-center gap-3 px-5 py-3 bg-zinc-900 hover:bg-zinc-800/80 border border-zinc-800 rounded-xl transition-colors group"
      >
        <div className={`w-1 h-8 rounded-full bg-gradient-to-b ${meta.color}`} />
        <span className="text-2xl">{meta.emoji}</span>
        <h2 className="text-base font-bold tracking-wide text-white text-left flex-1">
          {meta.label}
        </h2>
        <span className="text-xs font-medium text-zinc-500 bg-zinc-800 px-2.5 py-1 rounded-full">
          {sorted.length}
        </span>
        {open ? (
          <ChevronUp size={18} className="text-zinc-500 group-hover:text-zinc-300" />
        ) : (
          <ChevronDown size={18} className="text-zinc-500 group-hover:text-zinc-300" />
        )}
      </button>

      {open && (
        <div className="mt-3 space-y-3 pl-2">
          {sorted.map((story) => (
            <StoryCard
              key={story.id}
              story={story}
              status={coverageMap?.[story.id]}
              onUpdate={onUpdate}
            />
          ))}
        </div>
      )}
    </section>
  );
}
