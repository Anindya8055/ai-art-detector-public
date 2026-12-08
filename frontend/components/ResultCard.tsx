"use client";

import Image from "next/image";
import { motion } from "framer-motion";
import { Bot, HelpCircle, Info, PenTool, User } from "lucide-react";

import { ConfidenceMeter } from "@/components/ConfidenceMeter";
import { ProbabilityBar } from "@/components/ProbabilityBar";
import type { AnalysisResult } from "@/types/analysis";

const PREDICTION_META: Record<
  AnalysisResult["prediction"],
  { label: string; icon: typeof Bot; color: string }
> = {
  ai_generated: { label: "AI Generated", icon: Bot, color: "var(--color-error)" },
  human_created: { label: "Human Artwork", icon: User, color: "var(--color-success)" },
  ai_edited: { label: "AI Edited", icon: PenTool, color: "var(--color-warning)" },
  undetermined: { label: "Unable to Determine", icon: HelpCircle, color: "var(--foreground)" },
};

export function ResultCard({ result, previewUrl }: { result: AnalysisResult; previewUrl: string | null }) {
  const meta = PREDICTION_META[result.prediction];
  const Icon = meta.icon;

  return (
    <motion.div
      initial={{ opacity: 0, y: 16 }}
      animate={{ opacity: 1, y: 0 }}
      className="glass-panel grid gap-8 rounded-3xl p-8 md:grid-cols-[280px_1fr]"
    >
      <div className="space-y-4">
        {previewUrl && (
          <div className="relative aspect-square overflow-hidden rounded-2xl border border-[var(--border-glass)]">
            <Image src={previewUrl} alt={result.file_name} fill className="object-cover" unoptimized />
          </div>
        )}
        <p className="truncate text-xs text-[var(--foreground)]/50">{result.file_name}</p>
      </div>

      <div className="space-y-6">
        <div className="flex flex-wrap items-center justify-between gap-6">
          <div
            className="flex items-center gap-3 rounded-2xl px-5 py-3"
            style={{ backgroundColor: `${meta.color}1a`, color: meta.color }}
          >
            <Icon size={24} />
            <span className="text-xl font-bold">{meta.label}</span>
          </div>
          <ConfidenceMeter confidence={result.confidence} />
        </div>

        <ProbabilityBar humanProbability={result.human_probability} aiProbability={result.ai_probability} />

        {result.prediction === "undetermined" && (
          <div className="flex items-start gap-2 rounded-xl bg-[var(--border-glass)] p-3 text-xs text-[var(--foreground)]/70">
            <Info size={14} className="mt-0.5 flex-shrink-0" />
            <p>
              The lean is toward {result.ai_probability > result.human_probability ? "AI" : "Human"} (
              {Math.round(Math.max(result.ai_probability, result.human_probability) * 100)}%), but we only commit to
              a verdict above 65% - a slim lean isn&apos;t treated as proof. The confidence meter above reflects how
              close this result is to that 65% threshold, not how &quot;AI-like&quot; the image is.
            </p>
          </div>
        )}
      </div>
    </motion.div>
  );
}
