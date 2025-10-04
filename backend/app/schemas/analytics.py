"""Analytics schemas."""
from __future__ import annotations

from datetime import datetime
from typing import Optional

from .base import ORMModel, TimestampedModel


class AnalyticsQueryCreate(ORMModel):
    name: str
    definition: dict
    owner_id: Optional[str] = None


class AnalyticsQueryUpdate(ORMModel):
    name: Optional[str] = None
    definition: Optional[dict] = None


class AnalyticsQueryRead(TimestampedModel, AnalyticsQueryCreate):
    last_run_at: Optional[datetime] = None
    last_result: Optional[dict] = None


class DashboardCreate(ORMModel):
    name: str
    description: Optional[str] = None
    owner_id: Optional[str] = None
    layout: Optional[dict] = None


class DashboardRead(TimestampedModel, DashboardCreate):
    pass


class PlotExportResponse(ORMModel):
    artifact_id: str
    file_path: str
    format: str


class AnalyticsExecutionResponse(ORMModel):
    rows: list[dict]
    metrics: dict
    plot_artifacts: list[PlotExportResponse]
