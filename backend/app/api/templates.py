"""Template endpoints."""
from __future__ import annotations

from pathlib import Path

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.core import templates
from backend.app.core.exceptions import NotFoundError, ValidationError
from backend.app.schemas import (
    TemplateCreate,
    TemplateRead,
    TemplateSheetCreate,
    TemplateSheetMappingCreate,
    TemplateSheetMappingRead,
    TemplateSheetRead,
    TemplateUpdate,
    TemplateWithSheets,
)

from .deps import get_current_user, get_db

router = APIRouter(prefix="/templates", tags=["templates"])
settings = get_settings()


@router.post("", response_model=TemplateRead, status_code=status.HTTP_201_CREATED)
def create_template(payload: TemplateCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    template = templates.create_template(session, data)
    return template


@router.get("", response_model=list[TemplateRead])
def list_templates(session: Session = Depends(get_db)):
    return templates.list_templates(session)


@router.get("/{template_id}", response_model=TemplateWithSheets)
def get_template(template_id: str, session: Session = Depends(get_db)):
    template = templates.template_repo.get(session, template_id)  # type: ignore[attr-defined]
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")
    return template


@router.patch("/{template_id}", response_model=TemplateRead)
def update_template(template_id: str, payload: TemplateUpdate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump(exclude_unset=True)
    if data:
        data["updated_by"] = user
    try:
        return templates.update_template(session, template_id, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/{template_id}/sheets", response_model=TemplateSheetRead, status_code=status.HTTP_201_CREATED)
def add_sheet(template_id: str, payload: TemplateSheetCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"template_id": template_id, "created_by": user, "updated_by": user})
    try:
        return templates.add_sheet(session, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/sheets/{sheet_id}/mappings", response_model=TemplateSheetMappingRead, status_code=status.HTTP_201_CREATED)
def add_sheet_mapping(sheet_id: str, payload: TemplateSheetMappingCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"sheet_id": sheet_id, "created_by": user, "updated_by": user})
    try:
        return templates.add_sheet_mapping(session, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.get("/{template_id}/export.xlsx")
def export_template_xlsx(template_id: str, session: Session = Depends(get_db)):
    try:
        file_path = templates.export_template(session, template_id, settings.plot_dir)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return FileResponse(file_path, filename=Path(file_path).name, media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")


@router.get("/{template_id}/export.csv")
def export_template_csv(template_id: str, session: Session = Depends(get_db)):
    try:
        exports = templates.export_template_csv(session, template_id, settings.plot_dir)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    summary = templates.summarise_exports(exports)
    return {"exports": summary}


@router.post("/{template_id}/ingest", status_code=status.HTTP_202_ACCEPTED)
def ingest_template(template_id: str, file: UploadFile = File(...), session: Session = Depends(get_db)):
    temp_path = settings.ingest_dir / file.filename
    with temp_path.open("wb") as buffer:
        buffer.write(file.file.read())
    try:
        run = templates.ingest(session, template_id, temp_path)
    except (NotFoundError, ValidationError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        temp_path.unlink(missing_ok=True)
    return {"ingestion_run_id": run.id, "status": run.status.value, "errors": run.error_rows}
