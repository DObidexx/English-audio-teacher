"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils/cn";
import {
  Home,
  BookOpen,
  MessageCircle,
  User,
  BarChart3,
} from "lucide-react";

const navItems = [
  { href: "/home", label: "Home", icon: Home },
  { href: "/scenarios", label: "Scenarios", icon: BookOpen },
  { href: "/practice", label: "Practice", icon: MessageCircle },
  { href: "/profile", label: "Profile", icon: User },
];

export default function DashboardLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  const pathname = usePathname();

  // Full-screen for practice page
  if (pathname?.startsWith("/practice/")) {
    return (
      <div className="h-svh flex flex-col bg-white">{children}</div>
    );
  }

  return (
    <div className="h-svh flex flex-col bg-zinc-50">
      {/* Header */}
      <header className="sticky top-0 z-10 bg-white/80 backdrop-blur-sm border-b px-4 py-3">
        <h1 className="text-lg font-bold text-zinc-900">dxx</h1>
      </header>

      {/* Content */}
      <main className="flex-1 overflow-y-auto">{children}</main>

      {/* Bottom Nav */}
      <nav className="sticky bottom-0 bg-white border-t px-2 py-1 safe-area-bottom">
        <div className="flex items-center justify-around max-w-lg mx-auto">
          {navItems.map(({ href, label, icon: Icon }) => {
            const isActive =
              pathname === href || pathname?.startsWith(href + "/");
            return (
              <Link
                key={href}
                href={href}
                className={cn(
                  "flex flex-col items-center gap-0.5 py-1.5 px-3 rounded-xl transition-colors",
                  isActive
                    ? "text-primary-600"
                    : "text-zinc-400 hover:text-zinc-600"
                )}
              >
                <Icon size={22} strokeWidth={isActive ? 2.5 : 2} />
                <span className="text-[10px] font-medium">{label}</span>
              </Link>
            );
          })}
        </div>
      </nav>
    </div>
  );
}
