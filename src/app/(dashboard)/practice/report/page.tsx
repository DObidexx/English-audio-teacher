"use client";

import { useRouter } from "next/navigation";
import { Button } from "@/components/ui/button";
import { ArrowLeft, TrendingUp, Mic, Book, Brain } from "lucide-react";

export default function ReportPage() {
  const router = useRouter();

  return (
    <div className="max-w-lg mx-auto p-4 space-y-6">
      <div className="flex items-center gap-3">
        <Button variant="ghost" size="icon" onClick={() => router.back()}>
          <ArrowLeft size={20} />
        </Button>
        <h2 className="text-xl font-bold">Learning Report</h2>
      </div>

      {/* Overall Score */}
      <div className="bg-gradient-to-br from-primary-500 to-violet-600 rounded-3xl p-6 text-white text-center">
        <p className="text-sm text-white/70">Overall Score</p>
        <p className="text-5xl font-bold mt-2">85</p>
        <p className="text-sm text-white/70 mt-1">Great job!</p>
      </div>

      {/* Detail Cards */}
      <div className="grid grid-cols-2 gap-3">
        <div className="bg-white rounded-2xl p-4 border">
          <Mic size={20} className="text-blue-500 mb-2" />
          <p className="text-xl font-bold">82</p>
          <p className="text-xs text-zinc-400">Pronunciation</p>
        </div>
        <div className="bg-white rounded-2xl p-4 border">
          <Book size={20} className="text-emerald-500 mb-2" />
          <p className="text-xl font-bold">88</p>
          <p className="text-xs text-zinc-400">Grammar</p>
        </div>
        <div className="bg-white rounded-2xl p-4 border">
          <Brain size={20} className="text-violet-500 mb-2" />
          <p className="text-xl font-bold">90</p>
          <p className="text-xs text-zinc-400">Vocabulary</p>
        </div>
        <div className="bg-white rounded-2xl p-4 border">
          <TrendingUp size={20} className="text-amber-500 mb-2" />
          <p className="text-xl font-bold">80</p>
          <p className="text-xs text-zinc-400">Fluency</p>
        </div>
      </div>

      {/* Pronunciation Details */}
      <section className="bg-white rounded-2xl p-4 border space-y-3">
        <h3 className="font-semibold">Pronunciation Focus</h3>
        <div className="space-y-2">
          {[
            { phoneme: "/θ/", word: "think", score: 65, tip: "Place tongue between teeth" },
            { phoneme: "/æ/", word: "cat", score: 72, tip: "Open mouth wider" },
            { phoneme: "/v/", word: "very", score: 78, tip: "Touch teeth to lower lip" },
          ].map((item) => (
            <div key={item.phoneme} className="flex items-center gap-3 text-sm">
              <span className="font-mono text-base font-bold text-primary-600 w-10">
                {item.phoneme}
              </span>
              <div className="flex-1">
                <div className="flex items-center justify-between">
                  <span className="font-medium">{item.word}</span>
                  <span className="text-xs text-zinc-400">{item.score}/100</span>
                </div>
                <div className="h-1.5 bg-zinc-100 rounded-full mt-1">
                  <div
                    className="h-full rounded-full bg-primary-500"
                    style={{ width: `${item.score}%` }}
                  />
                </div>
                <p className="text-xs text-zinc-400 mt-0.5">{item.tip}</p>
              </div>
            </div>
          ))}
        </div>
      </section>

      <Button className="w-full" onClick={() => router.push("/home")}>
        Continue Learning
      </Button>
    </div>
  );
}
