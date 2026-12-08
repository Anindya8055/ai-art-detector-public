"""Deep-learning AI-image detector ensemble.

Wraps multiple independently-trained open-source AI-image classifiers and
averages their opinions, rather than trusting a single model. A single
classifier (e.g. Organika/sdxl-detector, trained mainly on SDXL output)
generalizes poorly to other generators and styles (Midjourney, general
digital art, re-compressed web images); combining several models trained
on different datasets is more robust to any one model's blind spots.

Each model is lazy-loaded once per process. A model that fails to load or
run (no internet, unsupported platform, etc.) is dropped from the ensemble
rather than fabricating a score - the ensemble reports how many of its
models actually contributed.
"""
from __future__ import annotations

import logging
import threading

from PIL import Image

from app.config import get_settings
from app.models.schemas import DetectorScore

logger = logging.getLogger(__name__)

_pipelines: dict[str, object] = {}
_pipelines_lock = threading.Lock()
_failed_models: set[str] = set()

AI_LABEL_HINTS = ("artificial", "ai", "fake", "generated", "synthetic")
HUMAN_LABEL_HINTS = ("human", "real", "authentic", "natural")


def _get_pipeline(model_id: str):
    if not get_settings().vision_model_enabled or model_id in _failed_models:
        return None
    if model_id in _pipelines:
        return _pipelines[model_id]

    with _pipelines_lock:
        if model_id in _pipelines or model_id in _failed_models:
            return _pipelines.get(model_id)
        try:
            from transformers import pipeline

            _pipelines[model_id] = pipeline("image-classification", model=model_id)
        except Exception:
            logger.exception("Failed to load vision detection model '%s'", model_id)
            _failed_models.add(model_id)
            return None
    return _pipelines[model_id]


def _ai_probability_from_scores(scores: list[dict]) -> float | None:
    ai_score = None
    human_score = None
    for entry in scores:
        label = str(entry["label"]).lower()
        score = float(entry["score"])
        if any(hint in label for hint in AI_LABEL_HINTS):
            ai_score = score if ai_score is None else max(ai_score, score)
        elif any(hint in label for hint in HUMAN_LABEL_HINTS):
            human_score = score if human_score is None else max(human_score, score)

    if ai_score is not None:
        return ai_score
    if human_score is not None:
        return 1.0 - human_score
    return None


def _score_one_model(model_id: str, image: Image.Image) -> float | None:
    clf = _get_pipeline(model_id)
    if clf is None:
        return None
    try:
        results = clf(image)
    except Exception:
        logger.exception("Vision model '%s' inference failed", model_id)
        return None
    return _ai_probability_from_scores(results)


def analyze_with_vision_model(image: Image.Image) -> DetectorScore:
    settings = get_settings()
    rgb = image.convert("RGB")

    per_model_scores: dict[str, float] = {}
    for model_id in settings.vision_model_ids:
        score = _score_one_model(model_id, rgb)
        if score is not None:
            per_model_scores[model_id] = score

    if not per_model_scores:
        return DetectorScore(name="vision_model", weight=0.0, ai_probability=None, available=False, findings=[])

    ai_probability = sum(per_model_scores.values()) / len(per_model_scores)
    n_models = len(per_model_scores)
    n_total = len(settings.vision_model_ids)

    findings: list[str] = []
    agreement = "all" if n_models == n_total else f"{n_models}/{n_total}"
    if ai_probability >= 0.7:
        findings.append(
            f"Vision model ensemble ({agreement} models) classified image texture/structure as consistent with AI generation"
        )
    elif ai_probability <= 0.3:
        findings.append(
            f"Vision model ensemble ({agreement} models) classified image texture/structure as consistent with human-made origin"
        )
    else:
        findings.append(f"Vision model ensemble ({agreement} models) disagreed / gave an inconclusive signal")

    return DetectorScore(
        name="vision_model",
        weight=0.0,
        ai_probability=float(ai_probability),
        available=True,
        findings=findings,
    )
