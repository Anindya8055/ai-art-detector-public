from __future__ import annotations

import time
from collections import defaultdict, deque

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile

from app.config import Settings, get_settings
from app.models.schemas import AnalysisResult
from app.services import history_store
from app.services.pipeline import run_pipeline
from app.utils.file_validation import FileValidationError, validate_upload

router = APIRouter(prefix="/api", tags=["analyze"])

_request_log: dict[str, deque] = defaultdict(deque)


def _check_rate_limit(client_ip: str, settings: Settings) -> None:
    now = time.time()
    window = _request_log[client_ip]
    while window and now - window[0] > 60:
        window.popleft()
    if len(window) >= settings.rate_limit_per_minute:
        raise HTTPException(status_code=429, detail="Rate limit exceeded, please slow down")
    window.append(now)


@router.post("/analyze", response_model=AnalysisResult)
async def analyze_image(
    request: Request,
    file: UploadFile,
    settings: Settings = Depends(get_settings),
) -> AnalysisResult:
    client_ip = request.client.host if request.client else "unknown"
    _check_rate_limit(client_ip, settings)

    try:
        validated = await validate_upload(file, settings)
    except FileValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        result = run_pipeline(validated.file_name, validated.content, settings)
        result = history_store.save_analysis(result, validated.content, settings)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail="Failed to analyze image") from exc

    return result
