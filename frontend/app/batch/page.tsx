"use client";

import { useState } from "react";
import { motion } from "framer-motion";

import { BatchDropzone } from "@/components/BatchDropzone";
import { BatchResultTile } from "@/components/BatchResultTile";
import { Footer } from "@/components/Footer";
import { Navbar } from "@/components/Navbar";
import { ProgressModal } from "@/components/ProgressModal";
import { analyzeBatch, ApiError } from "@/services/api";
import type { BatchAnalysisResult } from "@/types/analysis";

export default function BatchPage() {
  const [isAnalyzing, setAnalyzing] = useState(false);
  const [batchResult, setBatchResult] = useState<BatchAnalysisResult | null>(null);
  const [error, setError] = useState<string | null>(null);

  async function handleFiles(files: File[]) {
    setAnalyzing(true);
    setError(null);
    setBatchResult(null);
    try {
      const result = await analyzeBatch(files);
      setBatchResult(result);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Batch analysis failed.");
    } finally {
      setAnalyzing(false);
    }
  }

  return (
    <>
      <Navbar />
      <main className="mx-auto w-full max-w-6xl flex-1 px-6 py-12">
        <h1 className="text-3xl font-bold">Batch Detection</h1>
        <p className="mt-2 text-[var(--foreground)]/70">
          Analyze up to 100 images at once. Each result is scored independently.
        </p>

        <div className="mt-8">
          <BatchDropzone onFilesAccepted={handleFiles} />
        </div>

        {error && <p className="mt-4 text-sm text-[var(--color-error)]">{error}</p>}

        {batchResult && (
          <motion.div initial={{ opacity: 0 }} animate={{ opacity: 1 }} className="mt-10">
            <p className="mb-4 text-sm text-[var(--foreground)]/70">
              {batchResult.results.length} analyzed
              {batchResult.failed.length > 0 && `, ${batchResult.failed.length} failed`}
            </p>
            <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
              {batchResult.results.map((result) => (
                <BatchResultTile key={result.id ?? result.file_name} result={result} />
              ))}
            </div>
            {batchResult.failed.length > 0 && (
              <div className="mt-6 space-y-1 text-sm text-[var(--color-error)]">
                {batchResult.failed.map((f, i) => (
                  <p key={i}>
                    {f.file_name}: {f.reason}
                  </p>
                ))}
              </div>
            )}
          </motion.div>
        )}
      </main>
      <Footer />
      <ProgressModal open={isAnalyzing} />
    </>
  );
}
