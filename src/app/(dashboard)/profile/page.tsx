"use client";

import { Button } from "@/components/ui/button";
import { useAuthStore } from "@/stores/auth.store";
import { useRouter } from "next/navigation";
import { Settings, LogOut, Award, Clock, Target, ChevronRight } from "lucide-react";

export default function ProfilePage() {
  const { user, logout } = useAuthStore();
  const router = useRouter();

  const handleLogout = () => {
    logout();
    router.push("/login");
  };

  return (
    <div className="max-w-lg mx-auto p-4 space-y-6">
      {/* Profile header */}
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-bold">Profile</h2>
        <Button variant="ghost" size="icon" onClick={() => router.push("/settings")}>
          <Settings size={20} />
        </Button>
      </div>

      {/* Avatar + Info */}
      <div className="flex items-center gap-4 bg-white rounded-2xl p-4 border">
        <div className="w-16 h-16 rounded-full bg-gradient-to-br from-primary-400 to-violet-500 flex items-center justify-center text-white text-2xl font-bold">
          {user?.displayName?.[0] || "?"}
        </div>
        <div>
          <p className="font-bold text-lg">{user?.displayName || "Learner"}</p>
          <p className="text-sm text-zinc-500">{user?.email || "No email"}</p>
        </div>
      </div>

      {/* Stats */}
      <div className="grid grid-cols-3 gap-3">
        <div className="bg-white rounded-2xl p-3 border text-center">
          <Target size={18} className="mx-auto text-primary-500 mb-1" />
          <p className="text-lg font-bold">B1</p>
          <p className="text-[10px] text-zinc-400">Level</p>
        </div>
        <div className="bg-white rounded-2xl p-3 border text-center">
          <Clock size={18} className="mx-auto text-emerald-500 mb-1" />
          <p className="text-lg font-bold">142</p>
          <p className="text-[10px] text-zinc-400">Minutes</p>
        </div>
        <div className="bg-white rounded-2xl p-3 border text-center">
          <Award size={18} className="mx-auto text-amber-500 mb-1" />
          <p className="text-lg font-bold">3</p>
          <p className="text-[10px] text-zinc-400">Badges</p>
        </div>
      </div>

      {/* Menu */}
      <div className="bg-white rounded-2xl border overflow-hidden">
        {[
          { label: "My Progress", path: "/profile/progress" },
          { label: "Subscription", path: "/subscription" },
          { label: "Learning History", path: "/profile/history" },
          { label: "Achievements", path: "/profile/achievements" },
        ].map(({ label, path }) => (
          <button
            key={label}
            onClick={() => router.push(path)}
            className="flex items-center justify-between w-full px-4 py-3 text-sm hover:bg-zinc-50 border-b last:border-b-0"
          >
            {label}
            <ChevronRight size={16} className="text-zinc-300" />
          </button>
        ))}
      </div>

      <Button
        variant="ghost"
        className="w-full text-red-500"
        onClick={handleLogout}
      >
        <LogOut size={16} />
        Sign Out
      </Button>
    </div>
  );
}
