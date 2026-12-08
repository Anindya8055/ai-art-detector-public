from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, Response

from app.config import Settings, get_settings
from app.models.schemas import AnalysisResult, HistoryEntry
from app.services import history_store

router = APIRouter(prefix="/api/history", tags=["history"])


@router.get("", response_model=list[HistoryEntry])
async def list_history(
    limit: int = 50,
    offset: int = 0,
    settings: Settings = Depends(get_settings),
) -> list[HistoryEntry]:
    return history_store.list_history(settings, limit=limit, offset=offset)


@router.get("/{entry_id}", response_model=AnalysisResult)
async def get_history_entry(entry_id: str, settings: Settings = Depends(get_settings)) -> AnalysisResult:
    result = history_store.get_full_result(settings, entry_id)
    if result is None:
        raise HTTPException(status_code=404, detail="History entry not found")
    return result


@router.get("/{entry_id}/thumbnail")
async def get_thumbnail(entry_id: str, settings: Settings = Depends(get_settings)) -> FileResponse:
    path = history_store.get_image_path(settings, entry_id, "thumbnail")
    if path is None:
        raise HTTPException(status_code=404, detail="Thumbnail not found")
    return FileResponse(path, media_type="image/jpeg")


@router.get("/{entry_id}/original")
async def get_original(entry_id: str, settings: Settings = Depends(get_settings)) -> FileResponse:
    path = history_store.get_image_path(settings, entry_id, "original")
    if path is None:
        raise HTTPException(status_code=404, detail="Original image not found")
    return FileResponse(path)


@router.get("/{entry_id}/heatmap")
async def get_heatmap_overlay(
    entry_id: str,
    opacity: float = Query(default=0.5, ge=0.0, le=1.0),
    settings: Settings = Depends(get_settings),
) -> Response:
    image_bytes = history_store.compose_heatmap_overlay(settings, entry_id, opacity)
    if image_bytes is None:
        raise HTTPException(status_code=404, detail="Heatmap not available for this entry")
    return Response(content=image_bytes, media_type="image/jpeg")


@router.delete("/{entry_id}")
async def delete_history_entry(entry_id: str, settings: Settings = Depends(get_settings)) -> dict:
    deleted = history_store.delete_history_entry(settings, entry_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="History entry not found")
    return {"deleted": True}


@router.get("/{entry_id}/report.pdf")
async def get_report_pdf(entry_id: str, settings: Settings = Depends(get_settings)) -> Response:
    from app.services.report_generator import build_pdf_report

    result = history_store.get_full_result(settings, entry_id)
    if result is None:
        raise HTTPException(status_code=404, detail="History entry not found")

    thumbnail_path = history_store.get_image_path(settings, entry_id, "thumbnail")
    pdf_bytes = build_pdf_report(result, str(thumbnail_path) if thumbnail_path else None)

    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="report-{entry_id}.pdf"'},
    )


@router.post("/{entry_id}/reanalyze", response_model=AnalysisResult)
async def reanalyze_history_entry(entry_id: str, settings: Settings = Depends(get_settings)) -> AnalysisResult:
    from app.services.pipeline import run_pipeline

    original = history_store.get_original_bytes(settings, entry_id)
    if original is None:
        raise HTTPException(status_code=404, detail="Original image not found")

    image_bytes, file_name = original
    result = run_pipeline(file_name, image_bytes, settings)
    return history_store.save_analysis(result, image_bytes, settings)
