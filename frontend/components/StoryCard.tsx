"use client";

import { useState } from "react";
import { Story, BIN_META } from "@/lib/supabase";
import { Bookmark, X, Video, Copy, ExternalLink, Check } from "lucide-react";
import { setCoverageStatus } from "@/lib/queries";

interface Props {
  story: Story;
  status?: "filming_today" | "filmed" | "saved" | "skipped";
  onUpdate?: () => void;
}

export default function StoryCard({ story, status, onUpdate }: Props) {
  const brief = story.content_briefs?.[0];
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null);
  const [actionLoading, setActionLoading] = useState<string | null>(null);

  const importance = brief?.importance_score ?? 0;
  const importanceColor =
    importance >= 8 ? "bg-rose-500" : importance >= 6 ? "bg-amber-500" : "bg-emerald-500";

  const handleAction = async (newStatus: "filming_today" | "filmed" | "saved" | "skipped") => {
    setActionLoading(newStatus);
    try {
      await setCoverageStatus(story.id, newStatus);
      onUpdate?.();
    } finally {
      setActionLoading(null);
    }
  };

  const copyHook = (hook: string, idx: number) => {
    navigator.clipboard.writeText(hook);
    setCopiedIdx(idx);
    setTimeout(() => setCopiedIdx(null), 1500);
  };

  return (
    <div className="bg-zinc-900 border border-zinc-800 rounded-xl p-5 hover:border-zinc-700 transition-colors">
      {/* Header */}
      <div className="flex items-start gap-3 mb-3">
        <div className="flex-1">
          <a
            href={story.url}
            target="_blank"
            rel="noopener noreferrer"
            className="text-base font-semibold leading-snug hover:text-violet-300 transition-colors block"
          >
            {story.title}
          </a>
          <div className="flex items-center gap-3 mt-2 text-xs text-zinc-500">
            <span>📡 {story.source}</span>
            {story.engagement > 0 && <span>🔥 {story.engagement.toLocaleString()}</span>}
            {status && (
              <span className="px-2 py-0.5 rounded-full bg-violet-500/10 text-violet-300 border border-violet-500/20">
                {status.replace("_", " ")}
              </span>
            )}
          </div>
        </div>
        {brief && (
          <div className={`${importanceColor} text-white text-xs font-bold px-2.5 py-1 rounded-full whitespace-nowrap`}>
            {importance}/10
          </div>
        )}
      </div>

      {brief?.audience_angle && (
        <div className="mb-4 p-3 bg-violet-500/5 border border-violet-500/10 rounded-lg">
          <p className="text-sm text-zinc-300">
            <span className="text-violet-300 font-medium">Why your audience cares: </span>
            {brief.audience_angle}
          </p>
        </div>
      )}

      {/* Shorts ideas */}
      {brief?.shorts_ideas && brief.shorts_ideas.length > 0 && (
        <div className="space-y-2 mb-4">
          {brief.shorts_ideas.map((idea, idx) => (
            <div key={idx} className="bg-zinc-950/50 border-l-2 border-violet-500 rounded-r-lg p-3">
              <div className="flex items-start justify-between gap-2 mb-1">
                <span className="text-xs font-bold uppercase tracking-wider text-violet-400">
                  {idea.type}
                </span>
                <button
                  onClick={() => copyHook(idea.hook, idx)}
                  className="text-xs text-zinc-500 hover:text-zinc-300 flex items-center gap-1 transition-colors"
                >
                  {copiedIdx === idx ? <Check size={12} /> : <Copy size={12} />}
                  {copiedIdx === idx ? "Copied" : "Copy hook"}
                </button>
              </div>
              <p className="text-sm font-medium text-zinc-100 italic mb-1">"{idea.hook}"</p>
              <p className="text-xs text-zinc-400 leading-relaxed">{idea.structure}</p>
            </div>
          ))}
        </div>
      )}

      {/* Actions */}
      <div className="flex items-center gap-2 pt-3 border-t border-zinc-800">
        <button
          onClick={() => handleAction("filming_today")}
          disabled={!!actionLoading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-violet-500 hover:bg-violet-600 text-white text-xs font-medium transition-colors disabled:opacity-50"
        >
          <Video size={14} />
          Film Today
        </button>
        <button
          onClick={() => handleAction("saved")}
          disabled={!!actionLoading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-zinc-300 text-xs font-medium transition-colors"
        >
          <Bookmark size={14} />
          Save
        </button>
        <button
          onClick={() => handleAction("skipped")}
          disabled={!!actionLoading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-zinc-400 text-xs font-medium transition-colors"
        >
          <X size={14} />
          Skip
        </button>
        <a
          href={story.url}
          target="_blank"
          rel="noopener noreferrer"
          className="ml-auto flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-zinc-500 hover:text-zinc-300 text-xs font-medium transition-colors"
        >
          <ExternalLink size={14} />
          Source
        </a>
      </div>
    </div>
  );
}
