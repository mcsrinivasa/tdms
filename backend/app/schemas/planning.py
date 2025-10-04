"""Planning and phase schemas."""
from __future__ import annotations

from datetime import date, datetime
from typing import Optional

from backend.app.models.enums import EntityType, MeasurementMethod, PhaseStatus, TestPlanStatus

from .base import ORMModel, TimestampedModel


class PhaseBase(ORMModel):
    name: str
    status: PhaseStatus = PhaseStatus.DRAFT
    entity_type: EntityType
    entity_id: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None


class PhaseCreate(PhaseBase):
    pass


class PhaseUpdate(ORMModel):
    name: Optional[str] = None
    status: Optional[PhaseStatus] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None


class PhaseRead(TimestampedModel, PhaseBase):
    pass


class TestPlanBase(ORMModel):
    name: str
    status: TestPlanStatus = TestPlanStatus.DRAFT
    phase_id: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    objective: Optional[str] = None
    tags: Optional[list[str]] = None


class TestPlanCreate(TestPlanBase):
    pass


class TestPlanUpdate(ORMModel):
    name: Optional[str] = None
    status: Optional[TestPlanStatus] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    objective: Optional[str] = None
    tags: Optional[list[str]] = None


class TestPlanRead(TimestampedModel, TestPlanBase):
    pass


class DeviceBase(ORMModel):
    serial_number: str
    description: Optional[str] = None
    attributes: Optional[dict] = None


class DeviceCreate(DeviceBase):
    pass


class DeviceUpdate(ORMModel):
    serial_number: Optional[str] = None
    description: Optional[str] = None
    attributes: Optional[dict] = None


class DeviceRead(TimestampedModel, DeviceBase):
    pass


class DeviceAllocationBase(ORMModel):
    test_plan_id: str
    device_id: str
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = None


class DeviceAllocationCreate(DeviceAllocationBase):
    pass


class DeviceAllocationRead(TimestampedModel, DeviceAllocationBase):
    pass


class EvaluationGroupBase(ORMModel):
    phase_id: str
    name: str
    criteria: Optional[dict] = None
    description: Optional[str] = None


class EvaluationGroupCreate(EvaluationGroupBase):
    pass


class EvaluationGroupRead(TimestampedModel, EvaluationGroupBase):
    pass


class InstructionBase(ORMModel):
    phase_id: str
    title: str
    content: str
    order_index: int = 0


class InstructionCreate(InstructionBase):
    pass


class InstructionRead(TimestampedModel, InstructionBase):
    pass


class MeasurementDefinitionBase(ORMModel):
    phase_id: str
    name: str
    code: str
    units: str
    lower_spec_limit: Optional[float] = None
    upper_spec_limit: Optional[float] = None
    lower_engineering_limit: Optional[float] = None
    upper_engineering_limit: Optional[float] = None
    method: MeasurementMethod = MeasurementMethod.MANUAL
    sampling_plan: Optional[str] = None
    attributes: Optional[dict] = None


class MeasurementDefinitionCreate(MeasurementDefinitionBase):
    pass


class MeasurementDefinitionUpdate(ORMModel):
    name: Optional[str] = None
    code: Optional[str] = None
    units: Optional[str] = None
    lower_spec_limit: Optional[float] = None
    upper_spec_limit: Optional[float] = None
    lower_engineering_limit: Optional[float] = None
    upper_engineering_limit: Optional[float] = None
    method: Optional[MeasurementMethod] = None
    sampling_plan: Optional[str] = None
    attributes: Optional[dict] = None


class MeasurementDefinitionRead(TimestampedModel, MeasurementDefinitionBase):
    pass


class MeasurementRecordBase(ORMModel):
    test_plan_id: str
    measurement_definition_id: str
    device_id: Optional[str] = None
    measured_at: datetime
    value: float
    raw_value: Optional[float] = None
    units: str
    anomaly_flag: bool = False
    annotations: Optional[dict] = None
    acceleration_factor: Optional[float] = None


class MeasurementRecordCreate(MeasurementRecordBase):
    pass


class MeasurementRecordRead(TimestampedModel, MeasurementRecordBase):
    pass
