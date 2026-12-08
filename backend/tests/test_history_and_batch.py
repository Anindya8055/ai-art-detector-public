import io

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.config import get_settings
from app.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def isolated_history(tmp_path, monkeypatch):
    from app.detectors.vision import clip_detector, logo_detector

    monkeypatch.setattr(clip_detector, "_get_pipeline", lambda model_id: None)
    monkeypatch.setattr(logo_detector, "_get_clip_pipeline", lambda: None)

    settings = get_settings()
    monkeypatch.setattr(settings, "history_dir", str(tmp_path / "history"))
    monkeypatch.setattr(settings, "history_db_path", str(tmp_path / "history.db"))
    yield settings


def _png_bytes(color=(200, 100, 50)) -> bytes:
    img = Image.new("RGB", (32, 32), color=color)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_analyze_persists_to_history():
    response = client.post(
        "/api/analyze",
        files={"file": ("test.png", _png_bytes(), "image/png")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["id"] is not None

    history_response = client.get("/api/history")
    assert history_response.status_code == 200
    entries = history_response.json()
    assert any(e["id"] == body["id"] for e in entries)


def test_get_and_delete_history_entry():
    created = client.post(
        "/api/analyze",
        files={"file": ("test.png", _png_bytes(), "image/png")},
    ).json()
    entry_id = created["id"]

    get_response = client.get(f"/api/history/{entry_id}")
    assert get_response.status_code == 200

    thumb_response = client.get(f"/api/history/{entry_id}/thumbnail")
    assert thumb_response.status_code == 200

    delete_response = client.delete(f"/api/history/{entry_id}")
    assert delete_response.status_code == 200

    missing_response = client.get(f"/api/history/{entry_id}")
    assert missing_response.status_code == 404


def test_batch_analyze_returns_result_per_file():
    files = [
        ("files", ("a.png", _png_bytes((10, 10, 10)), "image/png")),
        ("files", ("b.png", _png_bytes((250, 250, 250)), "image/png")),
    ]
    response = client.post("/api/batch", files=files)
    assert response.status_code == 200
    body = response.json()
    assert len(body["results"]) == 2
    assert body["failed"] == []


def test_batch_analyze_reports_invalid_file_without_aborting():
    files = [
        ("files", ("good.png", _png_bytes(), "image/png")),
        ("files", ("bad.exe", b"not-an-image", "application/octet-stream")),
    ]
    response = client.post("/api/batch", files=files)
    assert response.status_code == 200
    body = response.json()
    assert len(body["results"]) == 1
    assert len(body["failed"]) == 1


def test_heatmap_overlay_endpoint():
    created = client.post(
        "/api/analyze",
        files={"file": ("test.png", _png_bytes(), "image/png")},
    ).json()
    entry_id = created["id"]

    response = client.get(f"/api/history/{entry_id}/heatmap", params={"opacity": 0.7})
    assert response.status_code == 200
    assert response.headers["content-type"] == "image/jpeg"
    assert len(response.content) > 0


def test_heatmap_missing_entry_404():
    response = client.get("/api/history/does-not-exist/heatmap")
    assert response.status_code == 404


def test_report_pdf_endpoint():
    created = client.post(
        "/api/analyze",
        files={"file": ("test.png", _png_bytes(), "image/png")},
    ).json()
    entry_id = created["id"]

    response = client.get(f"/api/history/{entry_id}/report.pdf")
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")
