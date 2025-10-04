"""Planning-related ORM models."""
from __future__ import annotations

from datetime import date, datetime

from sqlalchemy import DateTime, Enum, ForeignKey, JSON, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from .enums import MeasurementMethod, TestPlanStatus
from .mixins import AuditMixin, TimestampMixin, UUIDPrimaryKeyMixin


class TestPlan(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "test_plans"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[TestPlanStatus] = mapped_column(Enum(TestPlanStatus), default=TestPlanStatus.DRAFT, nullable=False)
    objective: Mapped[str | None] = mapped_column(Text(), nullable=True)
    phase_id: Mapped[str] = mapped_column(ForeignKey("phases.id", ondelete="CASCADE"), nullable=False)
    start_date: Mapped[date | None]
    end_date: Mapped[date | None]
    tags: Mapped[list[str] | None] = mapped_column(JSON, nullable=True)

    phase: Mapped["Phase"] = relationship("Phase", back_populates="test_plans")
    device_allocations: Mapped[list["DeviceAllocation"]] = relationship(
        "DeviceAllocation", back_populates="test_plan", cascade="all, delete-orphan"
    )
    measurements: Mapped[list["MeasurementRecord"]] = relationship(
        "MeasurementRecord", back_populates="test_plan", cascade="all, delete-orphan"
    )


class Device(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "devices"

    serial_number: Mapped[str] = mapped_column(String(100), unique=True, nullable=False)
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)
    attributes: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    allocations: Mapped[list["DeviceAllocation"]] = relationship("DeviceAllocation", back_populates="device")


class DeviceAllocation(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "device_allocations"

    test_plan_id: Mapped[str] = mapped_column(ForeignKey("test_plans.id", ondelete="CASCADE"), nullable=False)
    device_id: Mapped[str] = mapped_column(ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    start_date: Mapped[date | None]
    end_date: Mapped[date | None]
    notes: Mapped[str | None] = mapped_column(Text(), nullable=True)

    test_plan: Mapped[TestPlan] = relationship("TestPlan", back_populates="device_allocations")
    device: Mapped[Device] = relationship("Device", back_populates="allocations")


class EvaluationGroup(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "evaluation_groups"

    phase_id: Mapped[str] = mapped_column(ForeignKey("phases.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    criteria: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    description: Mapped[str | None] = mapped_column(Text(), nullable=True)

    phase: Mapped["Phase"] = relationship("Phase", back_populates="evaluation_groups")


class MeasurementDefinition(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "measurement_definitions"

    phase_id: Mapped[str] = mapped_column(ForeignKey("phases.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    code: Mapped[str] = mapped_column(String(100), nullable=False)
    units: Mapped[str] = mapped_column(String(50), nullable=False)
    lower_spec_limit: Mapped[float | None] = mapped_column(Numeric(12, 4))
    upper_spec_limit: Mapped[float | None] = mapped_column(Numeric(12, 4))
    lower_engineering_limit: Mapped[float | None] = mapped_column(Numeric(12, 4))
    upper_engineering_limit: Mapped[float | None] = mapped_column(Numeric(12, 4))
    method: Mapped[MeasurementMethod] = mapped_column(Enum(MeasurementMethod), nullable=False)
    sampling_plan: Mapped[str | None] = mapped_column(Text(), nullable=True)
    attributes: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    phase: Mapped["Phase"] = relationship("Phase", back_populates="measurement_definitions")
    template_mappings: Mapped[list["TemplateSheetMapping"]] = relationship(
        "TemplateSheetMapping", back_populates="measurement_definition", cascade="all, delete-orphan"
    )
    measurements: Mapped[list["MeasurementRecord"]] = relationship(
        "MeasurementRecord", back_populates="measurement_definition", cascade="all, delete-orphan"
    )


class Instruction(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "instructions"

    phase_id: Mapped[str] = mapped_column(ForeignKey("phases.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text(), nullable=False)
    order_index: Mapped[int] = mapped_column(default=0)

    phase: Mapped["Phase"] = relationship("Phase", back_populates="instructions")


class MeasurementRecord(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "measurement_records"

    test_plan_id: Mapped[str] = mapped_column(ForeignKey("test_plans.id", ondelete="CASCADE"), nullable=False)
    measurement_definition_id: Mapped[str] = mapped_column(
        ForeignKey("measurement_definitions.id", ondelete="CASCADE"), nullable=False
    )
    device_id: Mapped[str | None] = mapped_column(ForeignKey("devices.id", ondelete="SET NULL"), nullable=True)
    measured_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=datetime.utcnow, nullable=False)
    value: Mapped[float] = mapped_column(Numeric(16, 6), nullable=False)
    raw_value: Mapped[float | None] = mapped_column(Numeric(16, 6), nullable=True)
    units: Mapped[str] = mapped_column(String(50), nullable=False)
    anomaly_flag: Mapped[bool] = mapped_column(default=False)
    annotations: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    acceleration_factor: Mapped[float | None] = mapped_column(Numeric(12, 6), nullable=True)

    test_plan: Mapped[TestPlan] = relationship("TestPlan", back_populates="measurements")
    measurement_definition: Mapped[MeasurementDefinition] = relationship(
        "MeasurementDefinition", back_populates="measurements"
    )
    device: Mapped[Device | None] = relationship("Device")
