from PIL import Image

from app.detectors.vision import clip_detector


def _fake_pipeline(ai_score: float):
    def clf(image):
        return [
            {"label": "artificial", "score": ai_score},
            {"label": "human", "score": 1 - ai_score},
        ]

    return clf


def test_ensemble_averages_multiple_models(monkeypatch):
    settings_models = {
        "model-a": 0.9,
        "model-b": 0.7,
        "model-c": 0.5,
    }

    def fake_get_pipeline(model_id):
        return _fake_pipeline(settings_models[model_id])

    monkeypatch.setattr(clip_detector, "_get_pipeline", fake_get_pipeline)

    from app.config import get_settings

    settings = get_settings()
    monkeypatch.setattr(settings, "vision_model_ids", list(settings_models.keys()))

    img = Image.new("RGB", (32, 32), color=(10, 20, 30))
    score = clip_detector.analyze_with_vision_model(img)

    assert score.available is True
    assert abs(score.ai_probability - 0.7) < 1e-6
    assert "all models" in score.findings[0]


def test_ensemble_drops_failed_models(monkeypatch):
    def fake_get_pipeline(model_id):
        if model_id == "broken-model":
            return None
        return _fake_pipeline(0.8)

    monkeypatch.setattr(clip_detector, "_get_pipeline", fake_get_pipeline)

    from app.config import get_settings

    settings = get_settings()
    monkeypatch.setattr(settings, "vision_model_ids", ["broken-model", "working-model"])

    img = Image.new("RGB", (32, 32), color=(10, 20, 30))
    score = clip_detector.analyze_with_vision_model(img)

    assert score.available is True
    assert score.ai_probability == 0.8
    assert "1/2" in score.findings[0]


def test_ensemble_unavailable_when_all_models_fail(monkeypatch):
    monkeypatch.setattr(clip_detector, "_get_pipeline", lambda model_id: None)

    from app.config import get_settings

    settings = get_settings()
    monkeypatch.setattr(settings, "vision_model_ids", ["a", "b"])

    img = Image.new("RGB", (32, 32), color=(10, 20, 30))
    score = clip_detector.analyze_with_vision_model(img)

    assert score.available is False
    assert score.ai_probability is None
