"use client";

import { useState } from "react";
import { Bot, HelpCircle, PenTool, RefreshCw, Trash2, User } from "lucide-react";

import { historyImageUrl } from "@/services/api";
import type { HistoryEntry, Prediction } from "@/types/analysis";

const PREDICTION_META: Record<Prediction, { label: string; icon: typeof Bot; color: string }> = {
  ai_generated: { label: "AI Generated", icon: Bot, color: "var(--color-error)" },
  human_created: { label: "Human", icon: User, color: "var(--color-success)" },
  ai_edited: { label: "AI Edited", icon: PenTool, color: "var(--color-warning)" },
  undetermined: { label: "Unclear", icon: HelpCircle, color: "var(--foreground)" },
};

interface HistoryCardProps {
  entry: HistoryEntry;
  onDelete: (id: string) => void;
  onReanalyze: (id: string) => void;
}

export function HistoryCard({ entry, onDelete, onReanalyze }: HistoryCardProps) {
  const [busy, setBusy] = useState(false);
  const meta = PREDICTION_META[entry.prediction];
  const Icon = meta.icon;

  return (
    <div className="glass-panel overflow-hidden rounded-2xl">
      {/* eslint-disable-next-line @next/next/no-img-element */}
      <img src={historyImageUrl(entry.thumbnail_url)} alt={entry.file_name} className="h-40 w-full object-cover" />
      <div className="p-4">
        <p className="truncate text-xs text-[var(--foreground)]/50">{entry.file_name}</p>
        <p className="mt-1 text-xs text-[var(--foreground)]/40">
          {new Date(entry.analyzed_at).toLocaleString()}
        </p>
        <div className="mt-2 flex items-center justify-between">
          <span className="flex items-center gap-1.5 text-sm font-medium" style={{ color: meta.color }}>
            <Icon size={16} />
            {meta.label}
          </span>
          <span className="text-sm text-[var(--foreground)]/70">{entry.confidence.toFixed(0)}%</span>
        </div>
        <div className="mt-3 flex gap-2">
          <button
            disabled={busy}
            onClick={async () => {
              setBusy(true);
              await onReanalyze(entry.id);
              setBusy(false);
            }}
            className="flex flex-1 items-center justify-center gap-1.5 rounded-full border border-[var(--border-glass)] py-1.5 text-xs hover:bg-[var(--border-glass)] disabled:opacity-50"
          >
            <RefreshCw size={13} />
            Re-analyze
          </button>
          <button
            disabled={busy}
            onClick={async () => {
              setBusy(true);
              await onDelete(entry.id);
            }}
            className="flex items-center justify-center rounded-full border border-[var(--border-glass)] p-1.5 text-[var(--color-error)] hover:bg-[var(--color-error)]/10 disabled:opacity-50"
            aria-label="Delete"
          >
            <Trash2 size={13} />
          </button>
        </div>
      </div>
    </div>
  );
}
