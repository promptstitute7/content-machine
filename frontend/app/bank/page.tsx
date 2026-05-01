"use client";

import { useEffect, useState } from "react";
import { Story } from "@/lib/supabase";
import { getSavedStories } from "@/lib/queries";
import StoryCard from "@/components/StoryCard";
import { Bookmark } from "lucide-react";

export default function BankPage() {
  const [stories, setStories] = useState<Story[]>([]);
  const [loading, setLoading] = useState(true);

  const load = async () => {
    setLoading(true);
    const data = await getSavedStories();
    setStories(data);
    setLoading(false);
  };

  useEffect(() => {
    load();
  }, []);

  return (
    <div className="max-w-5xl mx-auto p-8">
      <header className="mb-8">
        <div className="flex items-center gap-3 mb-1">
          <Bookmark className="text-amber-400" size={28} />
          <h1 className="text-3xl font-bold">Idea Bank</h1>
        </div>
        <p className="text-zinc-400 text-sm">Stories you&apos;ve saved for later. Your content backlog.</p>
      </header>

      {loading ? (
        <div className="text-center py-20 text-zinc-500">Loading saved stories...</div>
      ) : stories.length === 0 ? (
        <div className="text-center py-20">
          <div className="text-5xl mb-4">🗂️</div>
          <h2 className="text-xl font-semibold mb-2">No saved stories yet</h2>
          <p className="text-zinc-500">Hit &quot;Save&quot; on any story in your daily brief to add it here.</p>
        </div>
      ) : (
        <div className="space-y-3">
          {stories.map((story) => (
            <StoryCard key={story.id} story={story} status="saved" onUpdate={load} />
          ))}
        </div>
      )}
    </div>
  );
}
