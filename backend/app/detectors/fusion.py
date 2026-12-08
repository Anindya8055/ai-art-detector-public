"""Combine individual detector scores into a single fused prediction.

Detectors that could not run (available=False) are excluded and their
weight is redistributed proportionally across the remaining detectors, so
the fused score is always a weighted average over detectors that actually
produced evidence.
"""
from __future__ import annotations

from app.config import Settings
from app.models.schemas import DetectorScore, Prediction

AI_THRESHOLD = 0.65
HUMAN_THRESHOLD = 0.35
EDITED_METADATA_AI_RANGE = (0.35, 0.65)


def fuse_scores(detectors: list[DetectorScore], settings: Settings) -> tuple[float, list[DetectorScore]]:
    base_weights = {
        "metadata": settings.fusion_weight_metadata,
        "frequency": settings.fusion_weight_frequency,
        "vision_model": settings.fusion_weight_vision,
        "texture": settings.fusion_weight_texture,
    }

    available = [d for d in detectors if d.available and d.ai_probability is not None]
    total_available_weight = sum(base_weights.get(d.name, 0.0) for d in available)

    weighted_detectors: list[DetectorScore] = []
    fused = 0.0

    for detector in detectors:
        base_weight = base_weights.get(detector.name, 0.0)
        if detector.available and detector.ai_probability is not None and total_available_weight > 0:
            normalized_weight = base_weight / total_available_weight
            fused += normalized_weight * detector.ai_probability
        else:
            normalized_weight = 0.0
        weighted_detectors.append(detector.model_copy(update={"weight": round(normalized_weight, 4)}))

    if not available:
        fused = 0.5  # no evidence at all

    return fused, weighted_detectors


def classify(ai_probability: float, detectors: list[DetectorScore]) -> tuple[Prediction, float]:
    metadata = next((d for d in detectors if d.name == "metadata"), None)
    has_editing_signal = metadata is not None and any(
        "editing with" in f for f in metadata.findings
    )

    n_available = sum(1 for d in detectors if d.available)

    if n_available == 0:
        return Prediction.UNDETERMINED, 0.0

    if has_editing_signal and EDITED_METADATA_AI_RANGE[0] <= ai_probability <= EDITED_METADATA_AI_RANGE[1]:
        prediction = Prediction.AI_EDITED
        confidence = 100 * (0.5 + abs(ai_probability - 0.5))
    elif ai_probability >= AI_THRESHOLD:
        prediction = Prediction.AI_GENERATED
        confidence = 100 * ai_probability
    elif ai_probability <= HUMAN_THRESHOLD:
        prediction = Prediction.HUMAN_CREATED
        confidence = 100 * (1 - ai_probability)
    else:
        prediction = Prediction.UNDETERMINED
        confidence = 100 * (1 - abs(ai_probability - 0.5) * 2)

    # Low detector coverage caps how confident we can honestly claim to be.
    if n_available < 2:
        confidence = min(confidence, 60.0)

    return prediction, round(confidence, 1)
