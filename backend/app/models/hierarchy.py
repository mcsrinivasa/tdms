"""Hierarchy-related ORM models."""
from __future__ import annotations

from datetime import date

from sqlalchemy import Enum, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from .enums import EntityType, PhaseStatus
from .mixins import AuditMixin, TimestampMixin, UUIDPrimaryKeyMixin


class Group(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "groups"

    name: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)

    programs: Mapped[list["Program"]] = relationship(back_populates="group", cascade="all, delete-orphan")


class Program(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "programs"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
    group_id: Mapped[str] = mapped_column(ForeignKey("groups.id", ondelete="CASCADE"), nullable=False)

    group: Mapped[Group] = relationship(back_populates="programs")
    subsystems: Mapped[list["Subsystem"]] = relationship(back_populates="program", cascade="all, delete-orphan")


class Subsystem(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "subsystems"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
    program_id: Mapped[str] = mapped_column(ForeignKey("programs.id", ondelete="CASCADE"), nullable=False)

    program: Mapped[Program] = relationship(back_populates="subsystems")
    components: Mapped[list["Component"]] = relationship(back_populates="subsystem", cascade="all, delete-orphan")


class Component(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "components"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
    subsystem_id: Mapped[str] = mapped_column(ForeignKey("subsystems.id", ondelete="CASCADE"), nullable=False)

    subsystem: Mapped[Subsystem] = relationship(back_populates="components")


class Phase(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "phases"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[PhaseStatus] = mapped_column(Enum(PhaseStatus), default=PhaseStatus.DRAFT, nullable=False)
    entity_type: Mapped[EntityType] = mapped_column(Enum(EntityType), nullable=False)
    entity_id: Mapped[str] = mapped_column(String(36), nullable=False)
    start_date: Mapped[date | None]
    end_date: Mapped[date | None]
    notes: Mapped[str | None] = mapped_column(Text(), nullable=True)

    test_plans: Mapped[list["TestPlan"]] = relationship("TestPlan", back_populates="phase", cascade="all, delete-orphan")
    evaluation_groups: Mapped[list["EvaluationGroup"]] = relationship(
        "EvaluationGroup", back_populates="phase", cascade="all, delete-orphan"
    )
    measurement_definitions: Mapped[list["MeasurementDefinition"]] = relationship(
        "MeasurementDefinition", back_populates="phase", cascade="all, delete-orphan"
    )
    instructions: Mapped[list["Instruction"]] = relationship(
        "Instruction", back_populates="phase", cascade="all, delete-orphan"
    )
