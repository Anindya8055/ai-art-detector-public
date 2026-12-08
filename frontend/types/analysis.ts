export type Prediction = "ai_generated" | "human_created" | "ai_edited" | "undetermined";

export interface DetectorScore {
  name: string;
  weight: number;
  ai_probability: number | null;
  available: boolean;
  findings: string[];
}

export interface MetadataFindings {
  has_exif: boolean;
  software_tag: string | null;
  generator_detected: string | null;
  editing_software_detected: string | null;
  raw_tags: Record<string, string>;
}

export interface AnalysisResult {
  id: string | null;
  file_name: string;
  prediction: Prediction;
  confidence: number;
  ai_probability: number;
  human_probability: number;
  detectors: DetectorScore[];
  metadata: MetadataFindings;
  explanation: string;
  artifacts_detected: string[];
  analyzed_at: string;
  thumbnail_url: string | null;
}

export interface HistoryEntry {
  id: string;
  file_name: string;
  prediction: Prediction;
  confidence: number;
  ai_probability: number;
  analyzed_at: string;
  thumbnail_url: string;
}

export interface BatchAnalysisResult {
  results: AnalysisResult[];
  failed: { file_name: string; reason: string }[];
}
