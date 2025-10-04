"""Data template related models."""
from __future__ import annotations

from sqlalchemy import ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from .mixins import AuditMixin, TimestampMixin, UUIDPrimaryKeyMixin


class Template(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "templates"

    phase_id: Mapped[str | None] = mapped_column(ForeignKey("phases.id", ondelete="SET NULL"), nullable=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
    version: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    guidance: Mapped[str | None] = mapped_column(Text(), nullable=True)
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    sheets: Mapped[list["TemplateSheet"]] = relationship(
        "TemplateSheet", back_populates="template", cascade="all, delete-orphan", order_by="TemplateSheet.order_index"
    )


class TemplateSheet(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "template_sheets"

    template_id: Mapped[str] = mapped_column(ForeignKey("templates.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    order_index: Mapped[int] = mapped_column(Integer, default=0)
    schema: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    instructions: Mapped[str | None] = mapped_column(Text(), nullable=True)

    template: Mapped[Template] = relationship("Template", back_populates="sheets")
    measurement_mappings: Mapped[list["TemplateSheetMapping"]] = relationship(
        "TemplateSheetMapping", back_populates="sheet", cascade="all, delete-orphan"
    )


class TemplateSheetMapping(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "template_sheet_mappings"

    sheet_id: Mapped[str] = mapped_column(ForeignKey("template_sheets.id", ondelete="CASCADE"), nullable=False)
    measurement_definition_id: Mapped[str] = mapped_column(
        ForeignKey("measurement_definitions.id", ondelete="CASCADE"), nullable=False
    )
    column_mappings: Mapped[dict] = mapped_column(JSON, nullable=False)
    multi_value_mapping: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    sheet: Mapped[TemplateSheet] = relationship("TemplateSheet", back_populates="measurement_mappings")
    measurement_definition: Mapped["MeasurementDefinition"] = relationship(
        "MeasurementDefinition", back_populates="template_mappings"
    )
