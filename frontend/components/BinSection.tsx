import { Story, BIN_META, Bin } from "@/lib/supabase";
import StoryCard from "./StoryCard";

interface Props {
  bin: Bin;
  stories: Story[];
  coverageMap?: Record<string, "filming_today" | "filmed" | "saved" | "skipped">;
  onUpdate?: () => void;
}

export default function BinSection({ bin, stories, coverageMap, onUpdate }: Props) {
  const meta = BIN_META[bin];
  if (!stories.length) return null;

  return (
    <section className="mb-8">
      <div className={`bg-gradient-to-r ${meta.color} px-4 py-2.5 rounded-lg mb-4 flex items-center gap-2`}>
        <span className="text-xl">{meta.emoji}</span>
        <h2 className="text-sm font-bold tracking-wider uppercase text-white">{meta.label}</h2>
        <span className="ml-auto text-xs text-white/70">{stories.length} {stories.length === 1 ? "story" : "stories"}</span>
      </div>
      <div className="space-y-3">
        {stories.map((story) => (
          <StoryCard
            key={story.id}
            story={story}
            status={coverageMap?.[story.id]}
            onUpdate={onUpdate}
          />
        ))}
      </div>
    </section>
  );
}
