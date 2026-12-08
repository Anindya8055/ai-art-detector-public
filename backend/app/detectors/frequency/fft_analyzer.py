"""Frequency-domain artifact detection.

Uses FFT spectral analysis and noise-residual statistics to look for
signals associated with GAN/diffusion synthesis: periodic upsampling
peaks in the spectrum, and unnaturally uniform or absent sensor noise.
These are heuristic signals, not proof — findings are only reported when
a threshold is actually crossed.
"""
from __future__ import annotations

import cv2
import numpy as np

from app.models.schemas import DetectorScore

MAX_ANALYSIS_DIM = 1024


def _resize_for_analysis(gray: np.ndarray) -> np.ndarray:
    h, w = gray.shape
    scale = min(1.0, MAX_ANALYSIS_DIM / max(h, w))
    if scale < 1.0:
        gray = cv2.resize(gray, (int(w * scale), int(h * scale)), interpolation=cv2.INTER_AREA)
    return gray


def _radial_profile(magnitude: np.ndarray) -> np.ndarray:
    h, w = magnitude.shape
    cy, cx = h // 2, w // 2
    y, x = np.indices((h, w))
    r = np.sqrt((x - cx) ** 2 + (y - cy) ** 2).astype(int)
    tbin = np.bincount(r.ravel(), magnitude.ravel())
    nr = np.bincount(r.ravel())
    nr[nr == 0] = 1
    return tbin / nr


def _spectral_periodicity_score(gray: np.ndarray) -> tuple[float, bool]:
    f = np.fft.fftshift(np.fft.fft2(gray.astype(np.float32)))
    magnitude = np.log1p(np.abs(f))
    profile = _radial_profile(magnitude)

    # Skip the DC/low-frequency region, focus on mid/high frequencies where
    # upsampling and GAN grid artifacts show up as unnatural periodic peaks.
    mid_high = profile[len(profile) // 8 :]
    if len(mid_high) < 8:
        return 0.0, False

    baseline = np.median(mid_high)
    peak = np.max(mid_high)
    spread = np.std(mid_high) + 1e-6
    prominence = (peak - baseline) / spread

    # Normalize into a rough 0-1 "unnatural periodicity" score.
    score = float(np.clip((prominence - 3.0) / 10.0, 0.0, 1.0))
    detected = prominence > 6.0
    return score, detected


def _noise_uniformity_score(gray: np.ndarray) -> tuple[float, bool]:
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    residual = gray.astype(np.float32) - blurred.astype(np.float32)

    tile = 32
    h, w = residual.shape
    variances = []
    for y in range(0, h - tile, tile):
        for x in range(0, w - tile, tile):
            patch = residual[y : y + tile, x : x + tile]
            variances.append(float(np.var(patch)))

    if len(variances) < 4:
        return 0.0, False

    variances = np.array(variances)
    mean_var = float(np.mean(variances))
    cv = float(np.std(variances) / (mean_var + 1e-6))

    # Real sensor noise varies across the frame (shadows vs highlights, texture
    # vs flat areas). Very low coefficient of variation + very low absolute
    # noise suggests synthetic origin (diffusion output denoised/smoothed).
    low_noise = mean_var < 2.0
    uniform = cv < 0.35
    detected = low_noise and uniform
    score = float(np.clip((0.35 - cv) / 0.35, 0.0, 1.0)) if uniform else 0.0
    if low_noise:
        score = max(score, 0.3)
    return float(np.clip(score, 0.0, 1.0)), detected


def analyze_frequency(bgr_image: np.ndarray) -> DetectorScore:
    gray = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2GRAY)
    gray = _resize_for_analysis(gray)

    periodicity_score, periodicity_detected = _spectral_periodicity_score(gray)
    noise_score, noise_detected = _noise_uniformity_score(gray)

    findings: list[str] = []
    if periodicity_detected:
        findings.append("Unnatural periodic peaks detected in the frequency spectrum (upsampling/GAN grid pattern)")
    if noise_detected:
        findings.append("Missing natural sensor noise; noise texture is unusually uniform across the image")

    # Both sub-scores only find POSITIVE evidence of AI artifacts; their absence is
    # not evidence of human origin. When nothing is found this detector has no
    # opinion and ABSTAINS, rather than voting a neutral 0.5 that would dilute the
    # far more reliable vision ensemble and pull confident AI calls below threshold.
    suspicion = float(np.clip(0.5 * periodicity_score + 0.5 * noise_score, 0.0, 1.0))
    if suspicion < 0.15:
        return DetectorScore(name="frequency", weight=0.0, ai_probability=None, available=False, findings=[])

    ai_probability = 0.5 + 0.5 * suspicion

    return DetectorScore(
        name="frequency",
        weight=0.0,
        ai_probability=ai_probability,
        available=True,
        findings=findings,
    )
