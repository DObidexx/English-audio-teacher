"use client";

import type { Correction } from "@/types/dialogue";
import { cn } from "@/lib/utils/cn";

interface CorrectionOverlayProps {
  corrections: Correction[];
  className?: string;
}

export function CorrectionOverlay({
  corrections,
  className,
}: CorrectionOverlayProps) {
  if (corrections.length === 0) return null;

  return (
    <div
      className={cn(
        "space-y-2 rounded-xl bg-amber-50 border border-amber-200 p-3",
        className
      )}
    >
      <p className="text-xs font-semibold text-amber-700">Corrections</p>
      {corrections.map((c, i) => (
        <div key={i} className="text-xs space-y-1">
          <div className="flex items-center gap-1.5">
            <span className="px-1.5 py-0.5 rounded-md bg-red-100 text-red-700 text-[11px] font-medium">
              {c.type}
            </span>
            <span className="text-red-600 line-through">{c.original}</span>
          </div>
          <div className="text-emerald-600 font-medium pl-1">
            → {c.correction}
          </div>
          {c.explanationCn && (
            <p className="text-zinc-500 text-[11px] pl-1">
              {c.explanationCn}
            </p>
          )}
        </div>
      ))}
    </div>
  );
}
