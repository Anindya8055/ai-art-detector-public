import numpy as np
from PIL import Image

from app.detectors.vision import logo_detector


def _flat_logo_image() -> Image.Image:
    # A handful of solid-color blocks: few distinct colors, like a flat vector logo.
    arr = np.zeros((256, 256, 3), dtype=np.uint8)
    arr[:128, :128] = (20, 30, 90)
    arr[:128, 128:] = (240, 235, 220)
    arr[128:, :128] = (90, 140, 60)
    arr[128:, 128:] = (240, 235, 220)
    return Image.fromarray(arr)


def _photo_like_image() -> Image.Image:
    rng = np.random.default_rng(42)
    # Smooth gradient plus per-pixel noise -> thousands of distinct colors, like a photo.
    x = np.linspace(0, 255, 256)
    gradient = np.tile(x, (256, 1)).astype(np.uint8)
    arr = np.stack([gradient, gradient.T, (gradient + gradient.T) // 2], axis=-1).astype(np.int16)
    arr += rng.integers(-20, 20, size=arr.shape)
    arr = np.clip(arr, 0, 255).astype(np.uint8)
    return Image.fromarray(arr)


def test_is_graphic_or_logo_true_for_flat_color_image():
    assert logo_detector.is_graphic_or_logo(_flat_logo_image()) is True


def test_is_graphic_or_logo_false_for_photo_like_image():
    assert logo_detector.is_graphic_or_logo(_photo_like_image()) is False


def test_analyze_logo_high_ai_score_flags_ai_leaning():
    def fake_pipeline(image, candidate_labels):
        return [
            {"label": logo_detector.AI_LOGO_LABEL, "score": 0.8},
            {"label": logo_detector.HUMAN_LOGO_LABEL, "score": 0.2},
        ]

    import app.detectors.vision.logo_detector as module

    original = module._get_clip_pipeline
    module._get_clip_pipeline = lambda: fake_pipeline
    try:
        img = Image.new("RGB", (32, 32), color=(255, 255, 255))
        score = logo_detector.analyze_logo(img)
        assert score.available is True
        assert score.ai_probability == 0.8
        assert "AI-generated" in score.findings[0]
    finally:
        module._get_clip_pipeline = original


def test_analyze_logo_unavailable_when_model_fails():
    import app.detectors.vision.logo_detector as module

    original = module._get_clip_pipeline
    module._get_clip_pipeline = lambda: None
    try:
        img = Image.new("RGB", (32, 32), color=(255, 255, 255))
        score = logo_detector.analyze_logo(img)
        assert score.available is False
        assert score.ai_probability is None
    finally:
        module._get_clip_pipeline = original
