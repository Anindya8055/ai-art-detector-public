import type { AnalysisResult, BatchAnalysisResult, HistoryEntry } from "@/types/analysis";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";

export class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

export async function analyzeImage(file: File): Promise<AnalysisResult> {
  const formData = new FormData();
  formData.append("file", file);

  const response = await fetch(`${API_BASE_URL}/api/analyze`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: response.statusText }));
    throw new ApiError(body.detail ?? "Analysis failed", response.status);
  }

  return response.json();
}

export async function analyzeBatch(files: File[]): Promise<BatchAnalysisResult> {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));

  const response = await fetch(`${API_BASE_URL}/api/batch`, {
    method: "POST",
    body: formData,
  });

  if (!response.ok) {
    const body = await response.json().catch(() => ({ detail: response.statusText }));
    throw new ApiError(body.detail ?? "Batch analysis failed", response.status);
  }

  return response.json();
}

export async function fetchHistory(): Promise<HistoryEntry[]> {
  const response = await fetch(`${API_BASE_URL}/api/history`);
  if (!response.ok) throw new ApiError("Failed to load history", response.status);
  return response.json();
}

export async function deleteHistoryEntry(id: string): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/history/${id}`, { method: "DELETE" });
  if (!response.ok) throw new ApiError("Failed to delete history entry", response.status);
}

export async function reanalyzeHistoryEntry(id: string): Promise<AnalysisResult> {
  const response = await fetch(`${API_BASE_URL}/api/history/${id}/reanalyze`, { method: "POST" });
  if (!response.ok) throw new ApiError("Failed to re-analyze", response.status);
  return response.json();
}

export function historyImageUrl(path: string): string {
  return `${API_BASE_URL}${path}`;
}
