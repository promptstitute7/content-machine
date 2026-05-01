"use client";

import { useEffect, useState } from "react";
import { getTagFrequency, getBinDistribution } from "@/lib/queries";
import { BIN_META, Bin } from "@/lib/supabase";
import { TrendingUp, BarChart3 } from "lucide-react";

export default function TrendsPage() {
  const [tags, setTags] = useState<{ tag: string; count: number }[]>([]);
  const [binDist, setBinDist] = useState<{ bin: string; count: number }[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      const [t, b] = await Promise.all([getTagFrequency(30), getBinDistribution()]);
      setTags(t);
      setBinDist(b.sort((a, b) => b.count - a.count));
      setLoading(false);
    })();
  }, []);

  const maxTag = Math.max(...tags.map((t) => t.count), 1);
  const maxBin = Math.max(...binDist.map((b) => b.count), 1);

  return (
    <div className="max-w-5xl mx-auto p-8">
      <header className="mb-8">
        <div className="flex items-center gap-3 mb-1">
          <TrendingUp className="text-emerald-400" size={28} />
          <h1 className="text-3xl font-bold">Trends</h1>
        </div>
        <p className="text-zinc-400 text-sm">Topic frequency and bin distribution over the last 30 days.</p>
      </header>

      {loading ? (
        <div className="text-center py-20 text-zinc-500">Loading trends...</div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <section className="bg-zinc-900 border border-zinc-800 rounded-xl p-6">
            <div className="flex items-center gap-2 mb-4">
              <BarChart3 size={18} className="text-violet-400" />
              <h2 className="text-lg font-semibold">Top Topics (30 days)</h2>
            </div>
            {tags.length === 0 ? (
              <p className="text-sm text-zinc-500">No topic data yet.</p>
            ) : (
              <div className="space-y-2">
                {tags.map(({ tag, count }) => (
                  <div key={tag} className="flex items-center gap-3">
                    <div className="w-32 text-xs text-zinc-300 truncate">{tag}</div>
                    <div className="flex-1 h-6 bg-zinc-950 rounded-md overflow-hidden">
                      <div
                        className="h-full bg-gradient-to-r from-violet-500 to-violet-400 rounded-md transition-all"
                        style={{ width: `${(count / maxTag) * 100}%` }}
                      />
                    </div>
                    <div className="w-8 text-right text-xs text-zinc-500">{count}</div>
                  </div>
                ))}
              </div>
            )}
          </section>

          <section className="bg-zinc-900 border border-zinc-800 rounded-xl p-6">
            <div className="flex items-center gap-2 mb-4">
              <BarChart3 size={18} className="text-amber-400" />
              <h2 className="text-lg font-semibold">Today&apos;s Bin Distribution</h2>
            </div>
            {binDist.length === 0 ? (
              <p className="text-sm text-zinc-500">No data for today.</p>
            ) : (
              <div className="space-y-2">
                {binDist.map(({ bin, count }) => {
                  const meta = BIN_META[bin as Bin];
                  return (
                    <div key={bin} className="flex items-center gap-3">
                      <div className="w-40 text-xs text-zinc-300 flex items-center gap-2">
                        <span>{meta?.emoji || "📌"}</span>
                        <span className="truncate">{meta?.label || bin}</span>
                      </div>
                      <div className="flex-1 h-6 bg-zinc-950 rounded-md overflow-hidden">
                        <div
                          className={`h-full bg-gradient-to-r ${meta?.color || "from-zinc-600 to-zinc-500"} rounded-md transition-all`}
                          style={{ width: `${(count / maxBin) * 100}%` }}
                        />
                      </div>
                      <div className="w-8 text-right text-xs text-zinc-500">{count}</div>
                    </div>
                  );
                })}
              </div>
            )}
          </section>
        </div>
      )}
    </div>
  );
}
