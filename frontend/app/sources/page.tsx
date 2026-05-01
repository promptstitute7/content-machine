"use client";

import { Database, Activity } from "lucide-react";

const SOURCES = [
  { name: "OpenAI Blog",         bin: "official_drops",     method: "RSS",   status: "live" },
  { name: "Anthropic",           bin: "official_drops",     method: "HTML",  status: "live" },
  { name: "Google DeepMind",     bin: "official_drops",     method: "RSS",   status: "live" },
  { name: "Meta AI",             bin: "official_drops",     method: "HTML",  status: "error" },
  { name: "NVIDIA AI",           bin: "official_drops",     method: "RSS",   status: "live" },
  { name: "Hugging Face",        bin: "official_drops",     method: "RSS",   status: "live" },
  { name: "Mistral AI",          bin: "official_drops",     method: "HTML",  status: "live" },
  { name: "xAI",                 bin: "official_drops",     method: "HTML",  status: "live" },
  { name: "Cohere",              bin: "official_drops",     method: "HTML",  status: "warning" },
  { name: "Stability AI",        bin: "official_drops",     method: "HTML",  status: "live" },
  { name: "AWS ML Blog",         bin: "official_drops",     method: "RSS",   status: "live" },
  { name: "Microsoft Research",  bin: "official_drops",     method: "RSS",   status: "live" },
  { name: "Twitter/X (Apify)",   bin: "insider_pulse",      method: "Apify", status: "warning" },
  { name: "LinkedIn (Apify)",    bin: "insider_pulse",      method: "Apify", status: "warning" },
  { name: "Reddit (Apify)",      bin: "community_reaction", method: "Apify", status: "live" },
  { name: "Hacker News",         bin: "community_reaction", method: "API",   status: "live" },
  { name: "The Decoder",         bin: "media_coverage",     method: "RSS",   status: "live" },
  { name: "VentureBeat",         bin: "media_coverage",     method: "RSS",   status: "live" },
  { name: "TechCrunch AI",       bin: "media_coverage",     method: "RSS",   status: "live" },
  { name: "MIT Tech Review",     bin: "media_coverage",     method: "RSS",   status: "live" },
  { name: "The Verge AI",        bin: "media_coverage",     method: "RSS",   status: "live" },
  { name: "Ars Technica",        bin: "media_coverage",     method: "RSS",   status: "live" },
  { name: "Wired AI",            bin: "media_coverage",     method: "RSS",   status: "live" },
  { name: "ArXiv cs.AI",         bin: "research_frontier",  method: "RSS",   status: "live" },
  { name: "ArXiv cs.LG",         bin: "research_frontier",  method: "RSS",   status: "live" },
  { name: "ArXiv cs.CL",         bin: "research_frontier",  method: "RSS",   status: "live" },
  { name: "GitHub Trending",     bin: "tool_radar",         method: "Scrape",status: "live" },
  { name: "Product Hunt",        bin: "tool_radar",         method: "RSS",   status: "live" },
  { name: "TLDR AI",             bin: "curated_intel",      method: "RSS",   status: "live" },
  { name: "The Rundown AI",      bin: "curated_intel",      method: "RSS",   status: "live" },
  { name: "Ben's Bites",         bin: "curated_intel",      method: "RSS",   status: "live" },
  { name: "Import AI",           bin: "curated_intel",      method: "RSS",   status: "live" },
  { name: "Google Trends",       bin: "search_trends",      method: "API",   status: "live" },
  { name: "YouTube",             bin: "video_pulse",        method: "API",   status: "live" },
];

const STATUS_COLOR: Record<string, string> = {
  live:    "bg-emerald-500/10 text-emerald-400 border-emerald-500/20",
  warning: "bg-amber-500/10 text-amber-400 border-amber-500/20",
  error:   "bg-rose-500/10 text-rose-400 border-rose-500/20",
};

export default function SourcesPage() {
  const liveCount = SOURCES.filter((s) => s.status === "live").length;

  return (
    <div className="max-w-5xl mx-auto p-8">
      <header className="mb-8">
        <div className="flex items-center gap-3 mb-1">
          <Database className="text-blue-400" size={28} />
          <h1 className="text-3xl font-bold">Sources</h1>
        </div>
        <p className="text-zinc-400 text-sm">{SOURCES.length} sources configured · {liveCount} live</p>
      </header>

      <div className="bg-zinc-900 border border-zinc-800 rounded-xl overflow-hidden">
        <table className="w-full">
          <thead className="bg-zinc-950 text-xs uppercase text-zinc-500">
            <tr>
              <th className="px-4 py-3 text-left">Source</th>
              <th className="px-4 py-3 text-left">Bin</th>
              <th className="px-4 py-3 text-left">Method</th>
              <th className="px-4 py-3 text-left">Status</th>
            </tr>
          </thead>
          <tbody>
            {SOURCES.map((s) => (
              <tr key={s.name} className="border-t border-zinc-800 text-sm hover:bg-zinc-800/30">
                <td className="px-4 py-3 font-medium">{s.name}</td>
                <td className="px-4 py-3 text-zinc-400 capitalize">{s.bin.replace("_", " ")}</td>
                <td className="px-4 py-3">
                  <span className="px-2 py-0.5 rounded-md bg-zinc-800 text-zinc-400 text-xs font-mono">
                    {s.method}
                  </span>
                </td>
                <td className="px-4 py-3">
                  <span className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full border text-xs font-medium ${STATUS_COLOR[s.status]}`}>
                    <Activity size={10} />
                    {s.status}
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
