"use client";

import Link from "next/link";
import { useState } from "react";
import { cn } from "@/lib/utils/cn";
import type { ScenarioCategory, CefrLevel } from "@/types/dialogue";

const categories: { key: ScenarioCategory | "all"; label: string }[] = [
  { key: "all", label: "All" },
  { key: "daily", label: "Daily" },
  { key: "business", label: "Business" },
  { key: "travel", label: "Travel" },
  { key: "interview", label: "Interview" },
];

const allScenarios = [
  { id: "daily-chat", title: "Daily Chat", category: "daily" as const, emoji: "💬", level: "A2" as CefrLevel, isPremium: false },
  { id: "restaurant", title: "At Restaurant", category: "daily" as const, emoji: "🍽️", level: "A2" as CefrLevel, isPremium: false },
  { id: "shopping", title: "Shopping", category: "daily" as const, emoji: "🛍️", level: "A2" as CefrLevel, isPremium: false },
  { id: "travel-checkin", title: "Hotel Check-in", category: "travel" as const, emoji: "🏨", level: "B1" as CefrLevel, isPremium: false },
  { id: "airport", title: "At Airport", category: "travel" as const, emoji: "✈️", level: "B1" as CefrLevel, isPremium: false },
  { id: "interview", title: "Job Interview", category: "interview" as const, emoji: "💼", level: "B2" as CefrLevel, isPremium: true },
  { id: "meeting", title: "Business Meeting", category: "business" as const, emoji: "📊", level: "B2" as CefrLevel, isPremium: true },
  { id: "intro-self", title: "Self Introduction", category: "daily" as const, emoji: "👋", level: "A1" as CefrLevel, isPremium: false },
];

export default function ScenariosPage() {
  const [activeCategory, setActiveCategory] = useState<ScenarioCategory | "all">("all");

  const filtered = activeCategory === "all"
    ? allScenarios
    : allScenarios.filter((s) => s.category === activeCategory);

  return (
    <div className="max-w-lg mx-auto p-4 space-y-4">
      <h2 className="text-xl font-bold">Scenarios</h2>

      {/* Category filter */}
      <div className="flex gap-2 overflow-x-auto pb-1">
        {categories.map(({ key, label }) => (
          <button
            key={key}
            onClick={() => setActiveCategory(key)}
            className={cn(
              "px-4 py-1.5 rounded-full text-sm font-medium whitespace-nowrap transition-colors",
              activeCategory === key
                ? "bg-primary-600 text-white"
                : "bg-zinc-100 text-zinc-600 hover:bg-zinc-200"
            )}
          >
            {label}
          </button>
        ))}
      </div>

      {/* Scenario grid */}
      <div className="grid gap-3">
        {filtered.map((s) => (
          <Link key={s.id} href={`/practice/${s.id}`}>
            <div className="flex items-center gap-3 bg-white rounded-2xl p-4 border hover:shadow-sm transition-shadow">
              <span className="text-3xl">{s.emoji}</span>
              <div className="flex-1 min-w-0">
                <div className="flex items-center gap-2">
                  <p className="font-semibold text-sm">{s.title}</p>
                  {s.isPremium && (
                    <span className="text-[10px] px-1.5 py-0.5 rounded-full bg-amber-100 text-amber-700 font-medium">
                      PRO
                    </span>
                  )}
                </div>
                <p className="text-xs text-zinc-400 capitalize">{s.category}</p>
              </div>
              <span className="text-xs px-2 py-1 rounded-full bg-zinc-100 text-zinc-500 font-medium">
                {s.level}
              </span>
            </div>
          </Link>
        ))}
      </div>
    </div>
  );
}
