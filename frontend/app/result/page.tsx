"use client";

import { useEffect } from "react";
import { useRouter } from "next/navigation";
import { RotateCcw } from "lucide-react";

import { ExplanationCard } from "@/components/ExplanationCard";
import { ExportButtons } from "@/components/ExportButtons";
import { Footer } from "@/components/Footer";
import { HeatmapViewer } from "@/components/HeatmapViewer";
import { MetadataPanel } from "@/components/MetadataPanel";
import { Navbar } from "@/components/Navbar";
import { ResultCard } from "@/components/ResultCard";
import { useAnalysisStore } from "@/store/analysisStore";

export default function ResultPage() {
  const router = useRouter();
  const { result, previewUrl, reset } = useAnalysisStore();

  useEffect(() => {
    if (!result) {
      router.replace("/");
    }
  }, [result, router]);

  if (!result) {
    return null;
  }

  return (
    <>
      <Navbar />
      <main className="mx-auto w-full max-w-5xl flex-1 px-6 py-12">
        <ResultCard result={result} previewUrl={previewUrl} />

        <div className="mt-8 grid gap-6 md:grid-cols-2">
          <ExplanationCard explanation={result.explanation} artifacts={result.artifacts_detected} />
          <MetadataPanel metadata={result.metadata} />
          {result.id && previewUrl && <HeatmapViewer entryId={result.id} previewUrl={previewUrl} />}
        </div>

        <div className="mt-8">
          <ExportButtons result={result} />
        </div>

        <button
          onClick={() => {
            reset();
            router.push("/");
          }}
          className="mt-10 flex items-center gap-2 rounded-full bg-gradient-to-r from-[var(--color-primary)] to-[var(--color-accent)] px-6 py-3 font-medium text-white transition-transform hover:scale-[1.02]"
        >
          <RotateCcw size={18} />
          Analyze another image
        </button>
      </main>
      <Footer />
    </>
  );
}
