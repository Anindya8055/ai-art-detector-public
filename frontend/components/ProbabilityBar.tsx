"use client";

import { motion } from "framer-motion";

export function ProbabilityBar({ humanProbability, aiProbability }: { humanProbability: number; aiProbability: number }) {
  const humanPct = Math.round(humanProbability * 100);
  const aiPct = Math.round(aiProbability * 100);

  return (
    <div>
      <div className="mb-2 flex justify-between text-sm">
        <span>Human {humanPct}%</span>
        <span>AI {aiPct}%</span>
      </div>
      <div className="flex h-3 w-full overflow-hidden rounded-full bg-[var(--border-glass)]">
        <motion.div
          className="h-full bg-[var(--color-success)]"
          initial={{ width: 0 }}
          animate={{ width: `${humanPct}%` }}
          transition={{ duration: 0.8, ease: "easeOut" }}
        />
        <motion.div
          className="h-full bg-gradient-to-r from-[var(--color-primary)] to-[var(--color-accent)]"
          initial={{ width: 0 }}
          animate={{ width: `${aiPct}%` }}
          transition={{ duration: 0.8, ease: "easeOut" }}
        />
      </div>
    </div>
  );
}
