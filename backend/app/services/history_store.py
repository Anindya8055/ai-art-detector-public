"""SQLite-backed persistence for previous analyses.

Each saved analysis keeps the full AnalysisResult JSON (for re-display and
export), a generated thumbnail for the history sidebar, and the original
image bytes (so "re-analyze" can re-run the pipeline on the same file).
"""
from __future__ import annotations

import sqlite3
import uuid
from contextlib import contextmanager
from io import BytesIO
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

from app.config import Settings
from app.detectors.heatmap import generate_suspicion_map
from app.models.schemas import AnalysisResult, HistoryEntry

THUMBNAIL_SIZE = (160, 160)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS history (
    id TEXT PRIMARY KEY,
    file_name TEXT NOT NULL,
    prediction TEXT NOT NULL,
    confidence REAL NOT NULL,
    ai_probability REAL NOT NULL,
    analyzed_at TEXT NOT NULL,
    result_json TEXT NOT NULL,
    original_path TEXT NOT NULL,
    thumbnail_path TEXT NOT NULL,
    heatmap_path TEXT
);
"""


def _ensure_schema(conn: sqlite3.Connection) -> None:
    conn.execute(_SCHEMA)
    columns = {row[1] for row in conn.execute("PRAGMA table_info(history)").fetchall()}
    if "heatmap_path" not in columns:
        conn.execute("ALTER TABLE history ADD COLUMN heatmap_path TEXT")


def _db_path(settings: Settings) -> Path:
    path = Path(settings.history_db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


@contextmanager
def _connect(settings: Settings):
    conn = sqlite3.connect(_db_path(settings))
    conn.row_factory = sqlite3.Row
    try:
        _ensure_schema(conn)
        yield conn
        conn.commit()
    finally:
        conn.close()


def _history_dir(settings: Settings) -> Path:
    path = Path(settings.history_dir)
    path.mkdir(parents=True, exist_ok=True)
    return path


def save_analysis(result: AnalysisResult, image_bytes: bytes, settings: Settings) -> AnalysisResult:
    entry_id = str(uuid.uuid4())
    history_dir = _history_dir(settings)

    suffix = Path(result.file_name).suffix or ".jpg"
    original_path = history_dir / f"{entry_id}_original{suffix}"
    thumbnail_path = history_dir / f"{entry_id}_thumb.jpg"
    heatmap_path = history_dir / f"{entry_id}_heatmap.png"

    original_path.write_bytes(image_bytes)

    image = Image.open(BytesIO(image_bytes)).convert("RGB")
    image.thumbnail(THUMBNAIL_SIZE)
    image.save(thumbnail_path, format="JPEG", quality=85)

    full_image = Image.open(BytesIO(image_bytes)).convert("RGB")
    bgr = cv2.cvtColor(np.array(full_image), cv2.COLOR_RGB2BGR)
    suspicion_map = generate_suspicion_map(bgr)
    cv2.imwrite(str(heatmap_path), suspicion_map)

    result = result.model_copy(update={"id": entry_id, "thumbnail_url": f"/api/history/{entry_id}/thumbnail"})

    with _connect(settings) as conn:
        conn.execute(
            """INSERT INTO history
               (id, file_name, prediction, confidence, ai_probability, analyzed_at, result_json, original_path, thumbnail_path, heatmap_path)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                entry_id,
                result.file_name,
                result.prediction.value,
                result.confidence,
                result.ai_probability,
                result.analyzed_at,
                result.model_dump_json(),
                str(original_path),
                str(thumbnail_path),
                str(heatmap_path),
            ),
        )

    return result


def list_history(settings: Settings, limit: int = 50, offset: int = 0) -> list[HistoryEntry]:
    with _connect(settings) as conn:
        rows = conn.execute(
            "SELECT * FROM history ORDER BY analyzed_at DESC LIMIT ? OFFSET ?",
            (limit, offset),
        ).fetchall()

    return [
        HistoryEntry(
            id=row["id"],
            file_name=row["file_name"],
            prediction=row["prediction"],
            confidence=row["confidence"],
            ai_probability=row["ai_probability"],
            analyzed_at=row["analyzed_at"],
            thumbnail_url=f"/api/history/{row['id']}/thumbnail",
        )
        for row in rows
    ]


def get_full_result(settings: Settings, entry_id: str) -> AnalysisResult | None:
    with _connect(settings) as conn:
        row = conn.execute("SELECT result_json FROM history WHERE id = ?", (entry_id,)).fetchone()
    if row is None:
        return None
    return AnalysisResult.model_validate_json(row["result_json"])


_VARIANT_COLUMNS = {
    "thumbnail": "thumbnail_path",
    "original": "original_path",
    "heatmap": "heatmap_path",
}


def get_image_path(settings: Settings, entry_id: str, variant: str) -> Path | None:
    column = _VARIANT_COLUMNS.get(variant, "original_path")
    with _connect(settings) as conn:
        row = conn.execute(f"SELECT {column} FROM history WHERE id = ?", (entry_id,)).fetchone()
    if row is None or row[column] is None:
        return None
    path = Path(row[column])
    return path if path.exists() else None


def compose_heatmap_overlay(settings: Settings, entry_id: str, opacity: float) -> bytes | None:
    from app.detectors.heatmap import compose_overlay

    original_path = get_image_path(settings, entry_id, "original")
    heatmap_path = get_image_path(settings, entry_id, "heatmap")
    if original_path is None or heatmap_path is None:
        return None

    original = cv2.imread(str(original_path))
    suspicion_map = cv2.imread(str(heatmap_path), cv2.IMREAD_GRAYSCALE)
    if original is None or suspicion_map is None:
        return None

    if suspicion_map.shape[:2] != original.shape[:2]:
        suspicion_map = cv2.resize(suspicion_map, (original.shape[1], original.shape[0]))

    overlay = compose_overlay(original, suspicion_map, opacity)
    success, encoded = cv2.imencode(".jpg", overlay, [cv2.IMWRITE_JPEG_QUALITY, 88])
    if not success:
        return None
    return encoded.tobytes()


def get_original_bytes(settings: Settings, entry_id: str) -> tuple[bytes, str] | None:
    path = get_image_path(settings, entry_id, "original")
    if path is None:
        return None
    with _connect(settings) as conn:
        row = conn.execute("SELECT file_name FROM history WHERE id = ?", (entry_id,)).fetchone()
    file_name = row["file_name"] if row else path.name
    return path.read_bytes(), file_name


def delete_history_entry(settings: Settings, entry_id: str) -> bool:
    with _connect(settings) as conn:
        row = conn.execute(
            "SELECT original_path, thumbnail_path, heatmap_path FROM history WHERE id = ?", (entry_id,)
        ).fetchone()
        if row is None:
            return False
        conn.execute("DELETE FROM history WHERE id = ?", (entry_id,))

    for path_str in (row["original_path"], row["thumbnail_path"], row["heatmap_path"]):
        if not path_str:
            continue
        path = Path(path_str)
        if path.exists():
            path.unlink()

    return True
