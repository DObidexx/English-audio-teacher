"use client";

import { useEffect, useRef } from "react";

interface VoiceWaveformProps {
  isActive: boolean;
  variant: "user" | "ai";
}

/** Animated voice waveform — CSS-only */
export function VoiceWaveform({ isActive, variant }: VoiceWaveformProps) {
  const barCount = variant === "user" ? 5 : 7;

  return (
    <div
      className={`flex items-center justify-center gap-[3px] ${
        isActive ? "opacity-100" : "opacity-30"
      }`}
    >
      {Array.from({ length: barCount }).map((_, i) => (
        <div
          key={i}
          className={`w-[3px] rounded-full ${
            variant === "user"
              ? "bg-primary-500"
              : "bg-gradient-to-t from-primary-400 to-violet-500"
          }`}
          style={{
            height: isActive ? `${16 + Math.random() * 24}px` : "8px",
            animation: isActive
              ? `wavebar ${0.4 + i * 0.08}s ease-in-out infinite alternate`
              : "none",
            animationDelay: `${i * 0.06}s`,
          }}
        />
      ))}
    </div>
  );
}
