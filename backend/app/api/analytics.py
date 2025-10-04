"""Analytics endpoints."""
from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core import analytics
from backend.app.schemas import (
    AnalyticsExecutionResponse,
    AnalyticsQueryCreate,
    AnalyticsQueryRead,
    AnalyticsQueryUpdate,
    PlotExportResponse,
)

from .deps import get_current_user, get_db

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.post("/queries", response_model=AnalyticsQueryRead, status_code=status.HTTP_201_CREATED)
def create_query(payload: AnalyticsQueryCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    query = analytics.create_query(session, data)
    return query


@router.patch("/queries/{query_id}", response_model=AnalyticsQueryRead)
def update_query(query_id: str, payload: AnalyticsQueryUpdate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    query = analytics.update_query(session, query_id, {**payload.model_dump(exclude_unset=True), "updated_by": user})
    if not query:
        raise HTTPException(status_code=404, detail="Query not found")
    return query


@router.post("/execute", response_model=AnalyticsExecutionResponse)
def execute_query(definition: dict[str, Any], session: Session = Depends(get_db)):
    data_rows, metrics, artifacts = analytics.execute_analytics(session, definition)
    return AnalyticsExecutionResponse(
        rows=data_rows,
        metrics=metrics,
        plot_artifacts=[PlotExportResponse(artifact_id=a.id, file_path=a.file_path, format=a.format) for a in artifacts],
    )
