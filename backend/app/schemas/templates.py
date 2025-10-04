"""Template schemas."""
from __future__ import annotations

from typing import Optional

from .base import ORMModel, TimestampedModel


class TemplateBase(ORMModel):
    name: str
    description: Optional[str] = None
    phase_id: Optional[str] = None
    guidance: Optional[str] = None
    meta: Optional[dict] = None


class TemplateCreate(TemplateBase):
    pass


class TemplateUpdate(ORMModel):
    name: Optional[str] = None
    description: Optional[str] = None
    guidance: Optional[str] = None
    meta: Optional[dict] = None


class TemplateRead(TimestampedModel, TemplateBase):
    version: int


class TemplateSheetBase(ORMModel):
    template_id: str
    name: str
    order_index: int = 0
    schema: Optional[dict] = None
    instructions: Optional[str] = None


class TemplateSheetCreate(TemplateSheetBase):
    pass


class TemplateSheetRead(TimestampedModel, TemplateSheetBase):
    pass


class TemplateSheetMappingBase(ORMModel):
    sheet_id: str
    measurement_definition_id: str
    column_mappings: dict
    multi_value_mapping: Optional[dict] = None


class TemplateSheetMappingCreate(TemplateSheetMappingBase):
    pass


class TemplateSheetMappingRead(TimestampedModel, TemplateSheetMappingBase):
    pass


class TemplateWithSheets(TemplateRead):
    sheets: list[TemplateSheetRead]
