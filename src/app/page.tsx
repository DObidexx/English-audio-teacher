import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Mic, BarChart3, Sparkles, Globe } from "lucide-react";

export default function LandingPage() {
  return (
    <div className="min-h-svh flex flex-col">
      {/* Hero */}
      <section className="flex-1 flex flex-col items-center justify-center text-center px-6 py-16 max-w-lg mx-auto">
        <div className="w-16 h-16 bg-gradient-to-br from-primary-500 to-violet-600 rounded-2xl flex items-center justify-center mb-6 shadow-lg shadow-primary-200">
          <Mic size={28} className="text-white" />
        </div>

        <h1 className="text-4xl font-bold tracking-tight mb-3">
          Speak English
          <br />
          <span className="text-primary-600">with Confidence</span>
        </h1>
        <p className="text-zinc-500 text-base leading-relaxed mb-8 max-w-sm">
          Your AI-powered English speaking coach. Practice real conversations,
          get instant feedback, and improve naturally.
        </p>

        <div className="flex flex-col gap-3 w-full max-w-xs">
          <Button size="lg" asChild>
            <Link href="/register">Get Started Free</Link>
          </Button>
          <Button variant="outline" size="lg" asChild>
            <Link href="/login">I already have an account</Link>
          </Button>
        </div>
      </section>

      {/* Features */}
      <section className="px-6 py-12 bg-zinc-50">
        <div className="max-w-lg mx-auto space-y-6">
          <h2 className="text-xl font-bold text-center">Why dxx?</h2>
          <div className="grid gap-4">
            {[
              {
                icon: Sparkles,
                title: "Real-time AI Conversation",
                desc: "Talk naturally with an AI that adapts to your level and corrects you gently.",
              },
              {
                icon: Mic,
                title: "Pronunciation Feedback",
                desc: "Get detailed feedback on every sound you make, like having a personal coach.",
              },
              {
                icon: BarChart3,
                title: "Track Your Progress",
                desc: "See your improvement over time with detailed reports and learning streaks.",
              },
              {
                icon: Globe,
                title: "Practice Anywhere",
                desc: "Available on web and mobile. Practice on your commute, at home, or anywhere.",
              },
            ].map(({ icon: Icon, title, desc }) => (
              <div
                key={title}
                className="flex gap-4 bg-white rounded-2xl p-4 border"
              >
                <div className="w-10 h-10 rounded-xl bg-primary-50 flex items-center justify-center shrink-0">
                  <Icon size={20} className="text-primary-600" />
                </div>
                <div>
                  <h3 className="font-semibold text-sm">{title}</h3>
                  <p className="text-xs text-zinc-500 mt-1">{desc}</p>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="py-6 text-center text-xs text-zinc-400">
        <p>© 2026 dxx. All rights reserved.</p>
      </footer>
    </div>
  );
}
