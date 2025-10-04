"""Plugin registry models."""
from __future__ import annotations

from sqlalchemy import Boolean, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from ..db import Base
from .mixins import AuditMixin, TimestampMixin, UUIDPrimaryKeyMixin


class PluginRegistry(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "plugin_registry"

    name: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    module_path: Mapped[str] = mapped_column(String(255), nullable=False)
    version: Mapped[str] = mapped_column(String(50), nullable=False)
    manifest: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    enabled: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
