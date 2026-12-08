"use client";

import { useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";

const STAGES = [
  "Analyzing metadata...",
  "Inspecting textures...",
  "Checking diffusion fingerprints...",
  "Running AI models...",
  "Generating report...",
];

function ProgressModalContent() {
  const [stageIndex, setStageIndex] = useState(0);

  useEffect(() => {
    const interval = setInterval(() => {
      setStageIndex((prev) => Math.min(prev + 1, STAGES.length - 1));
    }, 1100);
    return () => clearInterval(interval);
  }, []);

  return (
    <motion.div
      initial={{ scale: 0.9, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      className="glass-panel relative w-full max-w-sm overflow-hidden rounded-2xl p-8 text-center"
    >
      <div className="relative mx-auto mb-6 h-40 w-40 overflow-hidden rounded-xl border border-[var(--border-glass)]">
        <div className="absolute inset-0 bg-gradient-to-br from-[var(--color-primary)]/20 to-[var(--color-accent)]/20" />
        <div className="animate-scan-beam absolute left-0 right-0 h-1 bg-gradient-to-r from-transparent via-[var(--color-primary)] to-transparent" />
      </div>
      <p className="font-medium">{STAGES[stageIndex]}</p>
      <div className="mt-4 h-1.5 w-full overflow-hidden rounded-full bg-[var(--border-glass)]">
        <motion.div
          className="h-full bg-gradient-to-r from-[var(--color-primary)] to-[var(--color-accent)]"
          animate={{ width: `${((stageIndex + 1) / STAGES.length) * 100}%` }}
          transition={{ ease: "easeOut" }}
        />
      </div>
    </motion.div>
  );
}

export function ProgressModal({ open }: { open: boolean }) {
  return (
    <AnimatePresence>
      {open && (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
          className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-sm"
        >
          <ProgressModalContent />
        </motion.div>
      )}
    </AnimatePresence>
  );
}
