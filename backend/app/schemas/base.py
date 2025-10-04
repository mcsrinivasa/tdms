"""Common Pydantic schema utilities."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ORMModel(BaseModel):
    """Base schema enabling ORM mode."""

    model_config = ConfigDict(from_attributes=True)


class TimestampedModel(ORMModel):
    """Schema including created/updated timestamps."""

    id: str
    created_at: datetime
    updated_at: datetime


class Message(ORMModel):
    message: str


class Pagination(ORMModel):
    total: int
    items: list[object]
