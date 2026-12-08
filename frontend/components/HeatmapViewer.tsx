"use client";

import { useState } from "react";
import { Flame } from "lucide-react";

import { historyImageUrl } from "@/services/api";

export function HeatmapViewer({ entryId, previewUrl }: { entryId: string; previewUrl: string }) {
  const [enabled, setEnabled] = useState(false);
  const [opacity, setOpacity] = useState(0.5);

  const heatmapUrl = historyImageUrl(`/api/history/${entryId}/heatmap?opacity=${opacity}`);

  return (
    <div className="glass-panel rounded-2xl p-6">
      <div className="flex items-center justify-between">
        <h3 className="flex items-center gap-2 font-semibold">
          <Flame size={18} className="text-[var(--color-warning)]" />
          Heatmap Overlay
        </h3>
        <button
          onClick={() => setEnabled((prev) => !prev)}
          role="switch"
          aria-checked={enabled}
          className={`relative h-6 w-11 rounded-full transition-colors ${
            enabled ? "bg-[var(--color-primary)]" : "bg-[var(--border-glass)]"
          }`}
        >
          <span
            className={`absolute top-0.5 h-5 w-5 rounded-full bg-white transition-transform ${
              enabled ? "translate-x-5" : "translate-x-0.5"
            }`}
          />
        </button>
      </div>

      <div className="relative mt-4 aspect-square overflow-hidden rounded-xl border border-[var(--border-glass)]">
        {/* eslint-disable-next-line @next/next/no-img-element */}
        <img src={previewUrl} alt="Original" className="absolute inset-0 h-full w-full object-cover" />
        {enabled && (
          // eslint-disable-next-line @next/next/no-img-element
          <img
            src={heatmapUrl}
            alt="Suspicion heatmap"
            className="absolute inset-0 h-full w-full object-cover"
          />
        )}
      </div>

      {enabled && (
        <div className="mt-4">
          <label className="flex items-center justify-between text-xs text-[var(--foreground)]/60">
            Opacity
            <span>{Math.round(opacity * 100)}%</span>
          </label>
          <input
            type="range"
            min={0}
            max={1}
            step={0.05}
            value={opacity}
            onChange={(e) => setOpacity(Number(e.target.value))}
            className="mt-1 w-full accent-[var(--color-primary)]"
          />
        </div>
      )}
    </div>
  );
}
