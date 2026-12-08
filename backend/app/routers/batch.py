from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request, UploadFile

from app.config import Settings, get_settings
from app.models.schemas import BatchAnalysisResult
from app.routers.analyze import _check_rate_limit
from app.services import history_store
from app.services.pipeline import run_pipeline
from app.utils.file_validation import FileValidationError, validate_upload

router = APIRouter(prefix="/api", tags=["batch"])


@router.post("/batch", response_model=BatchAnalysisResult)
async def analyze_batch(
    request: Request,
    files: list[UploadFile],
    settings: Settings = Depends(get_settings),
) -> BatchAnalysisResult:
    client_ip = request.client.host if request.client else "unknown"
    _check_rate_limit(client_ip, settings)

    if len(files) == 0:
        raise HTTPException(status_code=400, detail="No files provided")
    if len(files) > settings.max_batch_files:
        raise HTTPException(
            status_code=400, detail=f"Batch limited to {settings.max_batch_files} files"
        )

    results = []
    failed = []

    for file in files:
        try:
            validated = await validate_upload(file, settings)
        except FileValidationError as exc:
            failed.append({"file_name": file.filename, "reason": str(exc)})
            continue

        try:
            result = run_pipeline(validated.file_name, validated.content, settings)
            result = history_store.save_analysis(result, validated.content, settings)
            results.append(result)
        except Exception as exc:  # noqa: BLE001 - one failure shouldn't abort the batch
            failed.append({"file_name": validated.file_name, "reason": str(exc)})

    return BatchAnalysisResult(results=results, failed=failed)
