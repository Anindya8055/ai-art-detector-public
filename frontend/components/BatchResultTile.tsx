import { Bot, HelpCircle, PenTool, User } from "lucide-react";

import type { AnalysisResult } from "@/types/analysis";
import { historyImageUrl } from "@/services/api";

const PREDICTION_META: Record<AnalysisResult["prediction"], { label: string; icon: typeof Bot; color: string }> = {
  ai_generated: { label: "AI Generated", icon: Bot, color: "var(--color-error)" },
  human_created: { label: "Human", icon: User, color: "var(--color-success)" },
  ai_edited: { label: "AI Edited", icon: PenTool, color: "var(--color-warning)" },
  undetermined: { label: "Unclear", icon: HelpCircle, color: "var(--foreground)" },
};

export function BatchResultTile({ result }: { result: AnalysisResult }) {
  const meta = PREDICTION_META[result.prediction];
  const Icon = meta.icon;

  return (
    <div className="glass-panel overflow-hidden rounded-2xl">
      {result.thumbnail_url && (
        // eslint-disable-next-line @next/next/no-img-element
        <img
          src={historyImageUrl(result.thumbnail_url)}
          alt={result.file_name}
          className="h-40 w-full object-cover"
        />
      )}
      <div className="p-4">
        <p className="truncate text-xs text-[var(--foreground)]/50">{result.file_name}</p>
        <div className="mt-2 flex items-center justify-between">
          <span className="flex items-center gap-1.5 text-sm font-medium" style={{ color: meta.color }}>
            <Icon size={16} />
            {meta.label}
          </span>
          <span className="text-sm text-[var(--foreground)]/70">{result.confidence.toFixed(0)}%</span>
        </div>
      </div>
    </div>
  );
}
