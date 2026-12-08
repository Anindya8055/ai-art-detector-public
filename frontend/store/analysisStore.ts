import { create } from "zustand";

import type { AnalysisResult } from "@/types/analysis";

interface AnalysisState {
  currentFile: File | null;
  previewUrl: string | null;
  result: AnalysisResult | null;
  isAnalyzing: boolean;
  error: string | null;
  setFile: (file: File | null) => void;
  setResult: (result: AnalysisResult | null) => void;
  setResultWithExternalPreview: (result: AnalysisResult, previewUrl: string) => void;
  setAnalyzing: (isAnalyzing: boolean) => void;
  setError: (error: string | null) => void;
  reset: () => void;
}

export const useAnalysisStore = create<AnalysisState>((set, get) => ({
  currentFile: null,
  previewUrl: null,
  result: null,
  isAnalyzing: false,
  error: null,
  setFile: (file) => {
    const prev = get().previewUrl;
    if (prev) URL.revokeObjectURL(prev);
    set({
      currentFile: file,
      previewUrl: file ? URL.createObjectURL(file) : null,
      result: null,
      error: null,
    });
  },
  setResult: (result) => set({ result }),
  setResultWithExternalPreview: (result, previewUrl) => {
    const prev = get().previewUrl;
    if (prev && prev.startsWith("blob:")) URL.revokeObjectURL(prev);
    set({ currentFile: null, previewUrl, result, error: null });
  },
  setAnalyzing: (isAnalyzing) => set({ isAnalyzing }),
  setError: (error) => set({ error }),
  reset: () => {
    const prev = get().previewUrl;
    if (prev) URL.revokeObjectURL(prev);
    set({ currentFile: null, previewUrl: null, result: null, error: null, isAnalyzing: false });
  },
}));
