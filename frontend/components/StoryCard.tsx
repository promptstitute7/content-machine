"use client";

import { useState } from "react";
import { Story } from "@/lib/supabase";
import { Bookmark, X, Video, Copy, ExternalLink, Check, ChevronDown, ChevronUp, Clock } from "lucide-react";
import { setCoverageStatus } from "@/lib/queries";

interface Props {
  story: Story;
  status?: "filming_today" | "filmed" | "saved" | "skipped";
  onUpdate?: () => void;
}

function timeAgo(date: string): string {
  const diff = Date.now() - new Date(date).getTime();
  const hours = Math.floor(diff / 3600000);
  const days = Math.floor(hours / 24);
  if (days > 0) return `${days}d ago`;
  if (hours > 0) return `${hours}h ago`;
  const mins = Math.floor(diff / 60000);
  return `${Math.max(mins, 1)}m ago`;
}

export default function StoryCard({ story, status, onUpdate }: Props) {
  const brief = story.content_briefs?.[0];
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null);
  const [actionLoading, setActionLoading] = useState<string | null>(null);
  const [expanded, setExpanded] = useState(false);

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
    <div className="bg-zinc-900 border border-zinc-800 rounded-xl overflow-hidden hover:border-zinc-700 transition-colors">
      {/* Compact header — always visible */}
      <div className="p-4">
        <div className="flex items-start gap-3">
          {brief && (
            <div className={`${importanceColor} text-white text-xs font-bold w-10 h-10 rounded-lg flex items-center justify-center flex-shrink-0`}>
              {importance}
            </div>
          )}
          <div className="flex-1 min-w-0">
            <a
              href={story.url}
              target="_blank"
              rel="noopener noreferrer"
              className="text-[15px] font-semibold leading-snug hover:text-violet-300 transition-colors block mb-1.5"
            >
              {story.title}
            </a>
            <div className="flex items-center gap-3 text-xs text-zinc-500 flex-wrap">
              <span className="text-zinc-400 font-medium">{story.source}</span>
              <span className="flex items-center gap-1">
                <Clock size={11} />
                {timeAgo(story.published_at || story.scraped_at)}
              </span>
              {story.engagement > 0 && <span>🔥 {story.engagement.toLocaleString()}</span>}
              {status && (
                <span className="px-2 py-0.5 rounded-full bg-violet-500/10 text-violet-300 border border-violet-500/20 capitalize">
                  {status.replace("_", " ")}
                </span>
              )}
            </div>
          </div>
        </div>

        {brief?.audience_angle && (
          <div className="mt-3 pl-[52px]">
            <p className="text-sm text-zinc-300 leading-relaxed">
              <span className="text-violet-400 font-semibold">Why it matters: </span>
              {brief.audience_angle}
            </p>
          </div>
        )}
      </div>

      {/* Expandable shorts ideas */}
      {brief?.shorts_ideas && brief.shorts_ideas.length > 0 && (
        <>
          <button
            onClick={() => setExpanded(!expanded)}
            className="w-full px-4 py-2 bg-zinc-950/50 hover:bg-zinc-950 border-t border-zinc-800 text-xs font-medium text-zinc-400 flex items-center justify-center gap-1.5 transition-colors"
          >
            {expanded ? <ChevronUp size={14} /> : <ChevronDown size={14} />}
            {expanded ? "Hide" : "Show"} {brief.shorts_ideas.length} content angle{brief.shorts_ideas.length === 1 ? "" : "s"}
          </button>
          {expanded && (
            <div className="px-4 py-3 bg-zinc-950/30 border-t border-zinc-800 space-y-2">
              {brief.shorts_ideas.map((idea, idx) => (
                <div key={idx} className="bg-zinc-900 border border-zinc-800 rounded-lg p-3">
                  <div className="flex items-start justify-between gap-2 mb-2">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-violet-400 bg-violet-500/10 px-2 py-0.5 rounded">
                      {idea.type}
                    </span>
                    <button
                      onClick={() => copyHook(idea.hook, idx)}
                      className="text-xs text-zinc-500 hover:text-zinc-200 flex items-center gap-1 transition-colors"
                    >
                      {copiedIdx === idx ? <Check size={12} /> : <Copy size={12} />}
                      {copiedIdx === idx ? "Copied" : "Copy"}
                    </button>
                  </div>
                  <p className="text-sm font-medium text-zinc-100 italic mb-1.5">&ldquo;{idea.hook}&rdquo;</p>
                  <p className="text-xs text-zinc-500 leading-relaxed">{idea.structure}</p>
                </div>
              ))}
            </div>
          )}
        </>
      )}

      {/* Action bar */}
      <div className="flex items-center gap-1.5 px-4 py-2.5 bg-zinc-950/40 border-t border-zinc-800">
        <button
          onClick={() => handleAction("filming_today")}
          disabled={!!actionLoading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-violet-500 hover:bg-violet-600 text-white text-xs font-medium transition-colors disabled:opacity-50"
        >
          <Video size={13} />
          Film
        </button>
        <button
          onClick={() => handleAction("saved")}
          disabled={!!actionLoading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-zinc-300 text-xs font-medium transition-colors"
        >
          <Bookmark size={13} />
          Save
        </button>
        <button
          onClick={() => handleAction("skipped")}
          disabled={!!actionLoading}
          className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-zinc-800 hover:bg-zinc-700 text-zinc-400 text-xs font-medium transition-colors"
        >
          <X size={13} />
          Skip
        </button>
        <a
          href={story.url}
          target="_blank"
          rel="noopener noreferrer"
          className="ml-auto flex items-center gap-1 px-2 py-1.5 rounded-lg text-zinc-500 hover:text-zinc-200 text-xs font-medium transition-colors"
        >
          <ExternalLink size={12} />
          Source
        </a>
      </div>
    </div>
  );
}
