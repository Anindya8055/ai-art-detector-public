"""Spatial suspicion map for the heatmap overlay.

Produces a grayscale map (same size as the input image) where brighter
pixels indicate regions more consistent with AI synthesis, based on the
same block-level noise-uniformity and texture-smoothness heuristics used
by the frequency/texture detectors, just computed per-block instead of
image-wide so they can be visualized spatially.
"""
from __future__ import annotations

import cv2
import numpy as np

BLOCK_SIZE = 24


def generate_suspicion_map(bgr_image: np.ndarray) -> np.ndarray:
    gray = cv2.cvtColor(bgr_image, cv2.COLOR_BGR2GRAY)
    h, w = gray.shape

    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    residual = gray.astype(np.float32) - blurred.astype(np.float32)
    laplacian = cv2.Laplacian(gray, cv2.CV_64F)

    grid_h = max(1, h // BLOCK_SIZE)
    grid_w = max(1, w // BLOCK_SIZE)
    score_grid = np.zeros((grid_h, grid_w), dtype=np.float32)

    for gy in range(grid_h):
        for gx in range(grid_w):
            y0, y1 = gy * BLOCK_SIZE, min((gy + 1) * BLOCK_SIZE, h)
            x0, x1 = gx * BLOCK_SIZE, min((gx + 1) * BLOCK_SIZE, w)

            noise_var = float(np.var(residual[y0:y1, x0:x1]))
            texture_var = float(np.var(laplacian[y0:y1, x0:x1]))

            # Low noise + low texture variance in a block => more "suspicious" (over-smooth).
            noise_score = np.clip((2.0 - noise_var) / 2.0, 0.0, 1.0)
            texture_score = np.clip((150.0 - texture_var) / 150.0, 0.0, 1.0)
            score_grid[gy, gx] = 0.5 * noise_score + 0.5 * texture_score

    suspicion = cv2.resize(score_grid, (w, h), interpolation=cv2.INTER_CUBIC)
    suspicion = cv2.GaussianBlur(suspicion, (31, 31), 0)
    suspicion = np.clip(suspicion, 0.0, 1.0)

    return (suspicion * 255).astype(np.uint8)


def compose_overlay(bgr_image: np.ndarray, suspicion_map: np.ndarray, opacity: float) -> np.ndarray:
    opacity = float(np.clip(opacity, 0.0, 1.0))
    colored = cv2.applyColorMap(suspicion_map, cv2.COLORMAP_JET)
    return cv2.addWeighted(colored, opacity, bgr_image, 1 - opacity, 0)
