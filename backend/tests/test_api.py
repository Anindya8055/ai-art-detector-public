import io

from fastapi.testclient import TestClient
from PIL import Image

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_analyze_rejects_non_image():
    response = client.post(
        "/api/analyze",
        files={"file": ("evil.exe", b"MZ\x90\x00fake-exe", "application/octet-stream")},
    )
    assert response.status_code == 400


def test_analyze_accepts_valid_png(monkeypatch):
    from app.detectors.vision import clip_detector, logo_detector

    monkeypatch.setattr(clip_detector, "_get_pipeline", lambda model_id: None)
    monkeypatch.setattr(logo_detector, "_get_clip_pipeline", lambda: None)

    img = Image.new("RGB", (64, 64), color=(200, 100, 50))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    buf.seek(0)

    response = client.post(
        "/api/analyze",
        files={"file": ("test.png", buf, "image/png")},
    )
    assert response.status_code == 200
    body = response.json()
    assert "prediction" in body
    assert 0.0 <= body["ai_probability"] <= 1.0
