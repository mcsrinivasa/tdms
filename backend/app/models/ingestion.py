"""Data ingestion logging models."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from .enums import IngestionStatus
from .mixins import AuditMixin, TimestampMixin, UUIDPrimaryKeyMixin


class IngestionRun(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "ingestion_runs"

    template_id: Mapped[str | None] = mapped_column(ForeignKey("templates.id", ondelete="SET NULL"), nullable=True)
    phase_id: Mapped[str | None] = mapped_column(ForeignKey("phases.id", ondelete="SET NULL"), nullable=True)
    status: Mapped[IngestionStatus] = mapped_column(Enum(IngestionStatus), default=IngestionStatus.PENDING, nullable=False)
    total_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    success_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    error_rows: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    schema_snapshot: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    source_filename: Mapped[str | None] = mapped_column(String(255), nullable=True)

    errors: Mapped[list["IngestionError"]] = relationship(
        "IngestionError", back_populates="ingestion_run", cascade="all, delete-orphan"
    )


class IngestionError(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "ingestion_errors"

    ingestion_run_id: Mapped[str] = mapped_column(ForeignKey("ingestion_runs.id", ondelete="CASCADE"), nullable=False)
    sheet_name: Mapped[str] = mapped_column(String(255), nullable=False)
    row_index: Mapped[int] = mapped_column(Integer, nullable=False)
    errors: Mapped[dict] = mapped_column(JSON, nullable=False)
    raw_row: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    ingestion_run: Mapped[IngestionRun] = relationship("IngestionRun", back_populates="errors")
