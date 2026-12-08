"use client";

import { Download, FileJson, FileSpreadsheet, FileText } from "lucide-react";

import { historyImageUrl } from "@/services/api";
import type { AnalysisResult } from "@/types/analysis";

function downloadBlob(content: BlobPart, fileName: string, mimeType: string) {
  const blob = new Blob([content], { type: mimeType });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = fileName;
  link.click();
  URL.revokeObjectURL(url);
}

function toCsv(result: AnalysisResult): string {
  const rows = [
    ["field", "value"],
    ["file_name", result.file_name],
    ["prediction", result.prediction],
    ["confidence", result.confidence.toString()],
    ["ai_probability", result.ai_probability.toString()],
    ["human_probability", result.human_probability.toString()],
    ["analyzed_at", result.analyzed_at],
    ["explanation", result.explanation.replaceAll(",", ";")],
    ...result.detectors.map((d) => [`detector:${d.name}`, d.ai_probability?.toString() ?? "n/a"]),
  ];
  return rows.map((row) => row.map((cell) => `"${cell.replaceAll('"', '""')}"`).join(",")).join("\n");
}

export function ExportButtons({ result }: { result: AnalysisResult }) {
  const baseName = result.file_name.replace(/\.[^/.]+$/, "");

  return (
    <div className="flex flex-wrap gap-3">
      <button
        onClick={() => downloadBlob(JSON.stringify(result, null, 2), `${baseName}-report.json`, "application/json")}
        className="flex items-center gap-2 rounded-full border border-[var(--border-glass)] px-4 py-2 text-sm hover:bg-[var(--border-glass)]"
      >
        <FileJson size={16} />
        JSON
      </button>
      <button
        onClick={() => downloadBlob(toCsv(result), `${baseName}-report.csv`, "text/csv")}
        className="flex items-center gap-2 rounded-full border border-[var(--border-glass)] px-4 py-2 text-sm hover:bg-[var(--border-glass)]"
      >
        <FileSpreadsheet size={16} />
        CSV
      </button>
      {result.id && (
        <a
          href={historyImageUrl(`/api/history/${result.id}/report.pdf`)}
          className="flex items-center gap-2 rounded-full border border-[var(--border-glass)] px-4 py-2 text-sm hover:bg-[var(--border-glass)]"
        >
          <FileText size={16} />
          PDF
        </a>
      )}
      <span className="flex items-center gap-1 pl-1 text-xs text-[var(--foreground)]/40">
        <Download size={12} /> Export report
      </span>
    </div>
  );
}
