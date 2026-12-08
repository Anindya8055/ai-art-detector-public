"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

import { Footer } from "@/components/Footer";
import { HistoryCard } from "@/components/HistoryCard";
import { Navbar } from "@/components/Navbar";
import { deleteHistoryEntry, fetchHistory, historyImageUrl, reanalyzeHistoryEntry } from "@/services/api";
import { useAnalysisStore } from "@/store/analysisStore";
import type { HistoryEntry } from "@/types/analysis";

export default function HistoryPage() {
  const router = useRouter();
  const { setResultWithExternalPreview } = useAnalysisStore();
  const [entries, setEntries] = useState<HistoryEntry[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetchHistory()
      .then(setEntries)
      .catch(() => setError("Failed to load history"))
      .finally(() => setLoading(false));
  }, []);

  async function handleDelete(id: string) {
    await deleteHistoryEntry(id);
    setEntries((prev) => prev.filter((e) => e.id !== id));
  }

  async function handleReanalyze(id: string) {
    const result = await reanalyzeHistoryEntry(id);
    setResultWithExternalPreview(result, historyImageUrl(`/api/history/${result.id}/original`));
    router.push("/result");
  }

  return (
    <>
      <Navbar />
      <main className="mx-auto w-full max-w-6xl flex-1 px-6 py-12">
        <h1 className="text-3xl font-bold">History</h1>
        <p className="mt-2 text-[var(--foreground)]/70">Your previous analyses, stored locally on this server.</p>

        {loading && <p className="mt-8 text-sm text-[var(--foreground)]/60">Loading...</p>}
        {error && <p className="mt-8 text-sm text-[var(--color-error)]">{error}</p>}
        {!loading && !error && entries.length === 0 && (
          <p className="mt-8 text-sm text-[var(--foreground)]/60">No analyses yet.</p>
        )}

        <div className="mt-8 grid grid-cols-2 gap-4 sm:grid-cols-3 md:grid-cols-4 lg:grid-cols-5">
          {entries.map((entry) => (
            <HistoryCard key={entry.id} entry={entry} onDelete={handleDelete} onReanalyze={handleReanalyze} />
          ))}
        </div>
      </main>
      <Footer />
    </>
  );
}
