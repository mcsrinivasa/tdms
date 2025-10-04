"""Usage model ORM definitions."""
from __future__ import annotations

from sqlalchemy import Enum, ForeignKey, JSON, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from .enums import DistributionType, UsageScopeType, UsageVariableKind
from .mixins import AuditMixin, TimestampMixin, UUIDPrimaryKeyMixin


class UsageModel(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "usage_models"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    variables: Mapped[list["UsageVariable"]] = relationship(
        "UsageVariable", back_populates="usage_model", cascade="all, delete-orphan"
    )
    profiles: Mapped[list["UsageProfile"]] = relationship(
        "UsageProfile", back_populates="usage_model", cascade="all, delete-orphan"
    )


class UsageVariable(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "usage_variables"

    usage_model_id: Mapped[str] = mapped_column(ForeignKey("usage_models.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    kind: Mapped[UsageVariableKind] = mapped_column(Enum(UsageVariableKind), nullable=False)
    distribution: Mapped[DistributionType | None] = mapped_column(Enum(DistributionType), nullable=True)
    parameters: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    units: Mapped[str | None] = mapped_column(String(64), nullable=True)

    usage_model: Mapped[UsageModel] = relationship("UsageModel", back_populates="variables")
    empirical_samples: Mapped[list["UsageEmpiricalSample"]] = relationship(
        "UsageEmpiricalSample", back_populates="variable", cascade="all, delete-orphan"
    )
    bindings: Mapped[list["UsageBinding"]] = relationship(
        "UsageBinding", back_populates="variable", cascade="all, delete-orphan"
    )


class UsageEmpiricalSample(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "usage_empirical_samples"

    variable_id: Mapped[str] = mapped_column(ForeignKey("usage_variables.id", ondelete="CASCADE"), nullable=False)
    value: Mapped[float] = mapped_column(Numeric(16, 6), nullable=False)
    probability: Mapped[float] = mapped_column(Numeric(12, 6), nullable=False)

    variable: Mapped[UsageVariable] = relationship("UsageVariable", back_populates="empirical_samples")


class UsageProfile(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "usage_profiles"

    usage_model_id: Mapped[str] = mapped_column(ForeignKey("usage_models.id", ondelete="CASCADE"), nullable=False)
    scope_type: Mapped[UsageScopeType] = mapped_column(Enum(UsageScopeType), nullable=False)
    scope_id: Mapped[str] = mapped_column(String(36), nullable=False)
    mission_profile: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    usage_model: Mapped[UsageModel] = relationship("UsageModel", back_populates="profiles")
    bindings: Mapped[list["UsageBinding"]] = relationship(
        "UsageBinding", back_populates="profile", cascade="all, delete-orphan"
    )


class UsageBinding(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "usage_bindings"

    profile_id: Mapped[str] = mapped_column(ForeignKey("usage_profiles.id", ondelete="CASCADE"), nullable=False)
    variable_id: Mapped[str] = mapped_column(ForeignKey("usage_variables.id", ondelete="CASCADE"), nullable=False)
    acceleration_input: Mapped[str] = mapped_column(String(100), nullable=False)
    meta: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    profile: Mapped[UsageProfile] = relationship("UsageProfile", back_populates="bindings")
    variable: Mapped[UsageVariable] = relationship("UsageVariable", back_populates="bindings")
