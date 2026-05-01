"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { Home, Bookmark, Archive, TrendingUp, Settings, Database } from "lucide-react";

const NAV = [
  { href: "/",         label: "Today's Brief", icon: Home },
  { href: "/bank",     label: "Idea Bank",     icon: Bookmark },
  { href: "/archive",  label: "Archive",       icon: Archive },
  { href: "/trends",   label: "Trends",        icon: TrendingUp },
  { href: "/sources",  label: "Sources",       icon: Database },
  { href: "/settings", label: "Settings",      icon: Settings },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed left-0 top-0 h-screen w-64 bg-zinc-900 border-r border-zinc-800 flex flex-col">
      <div className="p-6 border-b border-zinc-800">
        <h1 className="text-lg font-bold tracking-tight">
          <span className="text-violet-400">AK</span> on AI
        </h1>
        <p className="text-xs text-zinc-500 mt-1">Content Engine</p>
      </div>

      <nav className="flex-1 p-4 space-y-1">
        {NAV.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
                active
                  ? "bg-violet-500/10 text-violet-300 border border-violet-500/20"
                  : "text-zinc-400 hover:text-zinc-100 hover:bg-zinc-800/50"
              }`}
            >
              <Icon size={16} />
              {item.label}
            </Link>
          );
        })}
      </nav>

      <div className="p-4 border-t border-zinc-800">
        <div className="text-xs text-zinc-500">
          Last scrape: <span className="text-zinc-300">today</span>
        </div>
      </div>
    </aside>
  );
}
