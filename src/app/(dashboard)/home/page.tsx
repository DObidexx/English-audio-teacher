"use client";

import Link from "next/link";
import { Sparkles, TrendingUp, Target, Clock, Zap } from "lucide-react";
import { Button } from "@/components/ui/button";

const quickScenarios = [
  {
    id: "daily-chat",
    title: "Daily Chat",
    titleCn: "日常闲聊",
    emoji: "💬",
    color: "bg-blue-50 text-blue-700",
    level: "A2",
  },
  {
    id: "restaurant",
    title: "At Restaurant",
    titleCn: "餐厅点餐",
    emoji: "🍽️",
    color: "bg-amber-50 text-amber-700",
    level: "A2",
  },
  {
    id: "travel",
    title: "Travel",
    titleCn: "旅行出行",
    emoji: "✈️",
    color: "bg-emerald-50 text-emerald-700",
    level: "B1",
  },
  {
    id: "interview",
    title: "Job Interview",
    titleCn: "工作面试",
    emoji: "💼",
    color: "bg-violet-50 text-violet-700",
    level: "B2",
  },
  {
    id: "intro-self",
    title: "Self Intro",
    titleCn: "自我介绍",
    emoji: "👋",
    color: "bg-rose-50 text-rose-700",
    level: "A1",
  },
];

export default function HomePage() {
  return (
    <div className="max-w-lg mx-auto p-4 space-y-6 pb-8">
      {/* Greeting + Stats */}
      <section className="space-y-1">
        <p className="text-sm text-zinc-500">Good afternoon</p>
        <h2 className="text-2xl font-bold">Ready to practice?</h2>
        <div className="flex gap-4 mt-3">
          <div className="flex items-center gap-1.5 text-sm text-zinc-500">
            <Clock size={14} />
            <span className="font-semibold text-zinc-700">12</span> min today
          </div>
          <div className="flex items-center gap-1.5 text-sm text-zinc-500">
            <Zap size={14} />
            <span className="font-semibold text-zinc-700">5</span> day streak
          </div>
        </div>
      </section>

      {/* Quick Start */}
      <section>
        <Link href="/practice/quick">
          <div className="relative overflow-hidden rounded-2xl bg-gradient-to-br from-primary-500 to-violet-600 p-5 text-white">
            <div className="relative z-10">
              <div className="flex items-center gap-2 mb-2">
                <Sparkles size={18} />
                <span className="font-semibold">Free Talk</span>
              </div>
              <p className="text-sm text-white/80">
                Start an open conversation with your AI coach
              </p>
            </div>
            <div className="absolute right-3 top-1/2 -translate-y-1/2 text-5xl opacity-20">
              🎙️
            </div>
          </div>
        </Link>
      </section>

      {/* Stats Cards */}
      <section className="grid grid-cols-2 gap-3">
        <div className="bg-white rounded-2xl p-4 border">
          <Target size={20} className="text-amber-500 mb-2" />
          <p className="text-2xl font-bold">B1</p>
          <p className="text-xs text-zinc-400">Current Level</p>
        </div>
        <div className="bg-white rounded-2xl p-4 border">
          <TrendingUp size={20} className="text-emerald-500 mb-2" />
          <p className="text-2xl font-bold">85%</p>
          <p className="text-xs text-zinc-400">Pronunciation</p>
        </div>
      </section>

      {/* Scenarios */}
      <section>
        <div className="flex items-center justify-between mb-3">
          <h3 className="font-semibold">Scenarios</h3>
          <Button variant="ghost" size="sm" asChild>
            <Link href="/scenarios">See all</Link>
          </Button>
        </div>
        <div className="grid grid-cols-2 gap-2">
          {quickScenarios.map((s) => (
            <Link key={s.id} href={`/practice/${s.id}`}>
              <div className={`rounded-2xl p-4 border bg-white hover:shadow-sm transition-shadow ${s.color} bg-opacity-5`}>
                <span className="text-2xl">{s.emoji}</span>
                <p className="text-sm font-semibold mt-2 text-zinc-800">
                  {s.title}
                </p>
                <p className="text-[11px] text-zinc-400">{s.titleCn}</p>
                <span className="inline-block mt-2 text-[10px] px-2 py-0.5 rounded-full bg-zinc-100 text-zinc-500 font-medium">
                  {s.level}
                </span>
              </div>
            </Link>
          ))}
        </div>
      </section>
    </div>
  );
}
