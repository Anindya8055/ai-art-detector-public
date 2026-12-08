"""Texture/feature-based heuristics.

Looks at edge density and local texture variance. Diffusion/GAN output
frequently over-smooths fine texture (skin pores, fabric weave, foliage)
relative to genuine photographs and traditional paintings, which tends to
show up as unusually low edge density combined with low local variance.
"""
from __future__ import annotations

import cv2
import numpy as np

from app.models.schemas import DetectorScore


def analyze_texture(bgr_image: np.ndarray) -> DetectorScore:
    gray = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2GRAY)

    laplacian_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
    edges = cv2.Canny(gray, 100, 200)
    edge_density = float(np.count_nonzero(edges)) / edges.size

    findings: list[str] = []

    # Low Laplacian variance + low edge density => overly smooth/synthetic texture.
    # This heuristic can only ever find positive evidence of over-smoothing; the
    # absence of that cue is not evidence of human origin, so the score is anchored
    # at neutral (0.5) and only pushed toward "AI" when suspicion is found - it
    # never argues for "human" on its own.
    smoothness_score = float(np.clip((300.0 - laplacian_var) / 300.0, 0.0, 1.0))
    edge_score = float(np.clip((0.03 - edge_density) / 0.03, 0.0, 1.0))

    suspicion = float(np.clip(0.6 * smoothness_score + 0.4 * edge_score, 0.0, 1.0))

    # This heuristic only ever produces POSITIVE evidence of AI over-smoothing.
    # When it finds none, it has no opinion - and a detector with no opinion must
    # ABSTAIN rather than vote a neutral 0.5, which would only dilute the far more
    # reliable vision-model ensemble and drag confident AI calls below threshold.
    if suspicion < 0.15:
        return DetectorScore(name="texture", weight=0.0, ai_probability=None, available=False, findings=[])

    ai_probability = 0.5 + 0.5 * suspicion
    if smoothness_score > 0.6 and edge_score > 0.4:
        findings.append("Fine texture detail is unusually smooth/absent (low local variance and edge density)")

    return DetectorScore(
        name="texture",
        weight=0.0,
        ai_probability=ai_probability,
        available=True,
        findings=findings,
    )
