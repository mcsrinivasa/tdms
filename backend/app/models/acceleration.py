"""Acceleration configuration models."""
from __future__ import annotations

from sqlalchemy import Enum, ForeignKey, JSON, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from .enums import AccelerationModelType, AccelerationScopeType
from .mixins import AuditMixin, TimestampMixin, UUIDPrimaryKeyMixin


class AccelerationConfig(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "acceleration_configs"

    scope_type: Mapped[AccelerationScopeType] = mapped_column(Enum(AccelerationScopeType), nullable=False)
    scope_id: Mapped[str] = mapped_column(String(36), nullable=False)
    model_type: Mapped[AccelerationModelType] = mapped_column(Enum(AccelerationModelType), nullable=False)
    config_metadata: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    parameters: Mapped[list["AccelerationParameter"]] = relationship(
        "AccelerationParameter", back_populates="config", cascade="all, delete-orphan"
    )
    overrides: Mapped[list["AccelerationOverride"]] = relationship(
        "AccelerationOverride", back_populates="config", cascade="all, delete-orphan"
    )


class AccelerationParameter(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "acceleration_parameters"

    config_id: Mapped[str] = mapped_column(ForeignKey("acceleration_configs.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    value: Mapped[float] = mapped_column(Numeric(16, 8), nullable=False)
    units: Mapped[str | None] = mapped_column(String(32), nullable=True)

    config: Mapped[AccelerationConfig] = relationship("AccelerationConfig", back_populates="parameters")


class AccelerationOverride(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "acceleration_overrides"

    config_id: Mapped[str] = mapped_column(ForeignKey("acceleration_configs.id", ondelete="CASCADE"), nullable=False)
    applied_scope_type: Mapped[AccelerationScopeType] = mapped_column(Enum(AccelerationScopeType), nullable=False)
    applied_scope_id: Mapped[str] = mapped_column(String(36), nullable=False)
    acceleration_factor: Mapped[float] = mapped_column(Numeric(16, 8), nullable=False)
    reason: Mapped[str | None] = mapped_column(String(255), nullable=True)

    config: Mapped[AccelerationConfig] = relationship("AccelerationConfig", back_populates="overrides")
