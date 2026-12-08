"""Orchestrates the full detection pipeline for a single image."""
from __future__ import annotations

import io
from datetime import datetime, timezone

import cv2
import numpy as np
from PIL import Image

from app.config import Settings, get_settings
from app.detectors.frequency.fft_analyzer import analyze_frequency
from app.detectors.fusion import classify, fuse_scores
from app.detectors.metadata.exif_analyzer import analyze_metadata
from app.detectors.texture.texture_analyzer import analyze_texture
from app.detectors.vision.clip_detector import analyze_with_vision_model
from app.detectors.vision.logo_detector import analyze_logo, is_graphic_or_logo
from app.models.schemas import AnalysisResult


def _pil_to_bgr(image: Image.Image) -> np.ndarray:
    rgb = np.array(image.convert("RGB"))
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)


def _build_explanation(prediction: str, detectors: list, metadata_findings) -> str:
    evidence: list[str] = []
    for detector in detectors:
        evidence.extend(detector.findings)

    if not evidence:
        return (
            "No conclusive evidence was found by any detector for this image, "
            "so the result is inconclusive."
        )

    return "We detected: " + "; ".join(evidence) + "."


def run_pipeline(file_name: str, file_bytes: bytes, settings: Settings | None = None) -> AnalysisResult:
    settings = settings or get_settings()

    image = Image.open(io.BytesIO(file_bytes))
    image.load()
    bgr = _pil_to_bgr(image)

    metadata_findings, metadata_score = analyze_metadata(image)
    frequency_score = analyze_frequency(bgr)
    texture_score = analyze_texture(bgr)

    # The primary vision model is trained on photorealistic diffusion output and is
    # unreliable on flat vector logos/graphic design - route those through a separate
    # CLIP zero-shot comparison instead of trusting the photo-tuned classifier.
    if is_graphic_or_logo(image):
        vision_score = analyze_logo(image)
    else:
        vision_score = analyze_with_vision_model(image)

    detectors = [metadata_score, frequency_score, vision_score, texture_score]
    ai_probability, weighted_detectors = fuse_scores(detectors, settings)
    prediction, confidence = classify(ai_probability, weighted_detectors)

    artifacts = [finding for d in weighted_detectors for finding in d.findings]
    explanation = _build_explanation(prediction, weighted_detectors, metadata_findings)

    return AnalysisResult(
        file_name=file_name,
        prediction=prediction,
        confidence=confidence,
        ai_probability=round(ai_probability, 4),
        human_probability=round(1 - ai_probability, 4),
        detectors=weighted_detectors,
        metadata=metadata_findings,
        explanation=explanation,
        artifacts_detected=artifacts,
        analyzed_at=datetime.now(timezone.utc).isoformat(),
    )
