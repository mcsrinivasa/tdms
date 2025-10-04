"""Analytics persistence models."""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from .mixins import AuditMixin, TimestampMixin, UUIDPrimaryKeyMixin


class AnalyticsQuery(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "analytics_queries"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    owner_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    definition: Mapped[dict] = mapped_column(JSON, nullable=False)
    last_run_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    last_result: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    tiles: Mapped[list["DashboardTile"]] = relationship("DashboardTile", back_populates="query")


class SavedDashboard(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "saved_dashboards"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
    owner_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    layout: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    tiles: Mapped[list["DashboardTile"]] = relationship(
        "DashboardTile", back_populates="dashboard", cascade="all, delete-orphan"
    )


class DashboardTile(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "dashboard_tiles"

    dashboard_id: Mapped[str] = mapped_column(ForeignKey("saved_dashboards.id", ondelete="CASCADE"), nullable=False)
    query_id: Mapped[str] = mapped_column(ForeignKey("analytics_queries.id", ondelete="SET NULL"), nullable=True)
    visualization: Mapped[str] = mapped_column(String(100), nullable=False)
    options: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    dashboard: Mapped[SavedDashboard] = relationship("SavedDashboard", back_populates="tiles")
    query: Mapped[AnalyticsQuery | None] = relationship("AnalyticsQuery", back_populates="tiles")


class PlotArtifact(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "plot_artifacts"

    query_id: Mapped[str | None] = mapped_column(ForeignKey("analytics_queries.id", ondelete="SET NULL"), nullable=True)
    produced_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    plot_type: Mapped[str] = mapped_column(String(100), nullable=False)
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    format: Mapped[str] = mapped_column(String(10), nullable=False)
    details: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    query: Mapped[AnalyticsQuery | None] = relationship("AnalyticsQuery")
