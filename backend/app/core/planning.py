"""Planning services for phases, test plans, and measurements."""
from __future__ import annotations

from copy import deepcopy
from datetime import datetime

from sqlalchemy.orm import Session

from backend.app.models import (
    Device,
    DeviceAllocation,
    EvaluationGroup,
    Instruction,
    MeasurementDefinition,
    MeasurementRecord,
    Phase,
    TestPlan,
)
from backend.app.services import Repository

from .exceptions import NotFoundError


phase_repo = Repository(Phase)
test_plan_repo = Repository(TestPlan)
device_repo = Repository(Device)
device_allocation_repo = Repository(DeviceAllocation)
evaluation_group_repo = Repository(EvaluationGroup)
instruction_repo = Repository(Instruction)
measurement_definition_repo = Repository(MeasurementDefinition)
measurement_record_repo = Repository(MeasurementRecord)


def create_phase(session: Session, data: dict) -> Phase:
    return phase_repo.create(session, **data)


def update_phase(session: Session, phase_id: str, data: dict) -> Phase:
    phase = phase_repo.update(session, phase_id, **data)
    if not phase:
        raise NotFoundError("Phase", phase_id)
    return phase


def clone_phase(session: Session, phase_id: str, name: str) -> Phase:
    source = phase_repo.get(session, phase_id)
    if not source:
        raise NotFoundError("Phase", phase_id)

    new_phase = phase_repo.create(
        session,
        name=name,
        status=source.status,
        entity_type=source.entity_type,
        entity_id=source.entity_id,
        start_date=source.start_date,
        end_date=source.end_date,
        notes=source.notes,
    )

    # Copy instructions
    for instruction in source.instructions:
        instruction_repo.create(
            session,
            phase_id=new_phase.id,
            title=instruction.title,
            content=instruction.content,
            order_index=instruction.order_index,
        )

    # Copy evaluation groups
    for group in source.evaluation_groups:
        evaluation_group_repo.create(
            session,
            phase_id=new_phase.id,
            name=group.name,
            criteria=deepcopy(group.criteria) if group.criteria else None,
            description=group.description,
        )

    # Copy measurement definitions
    for definition in source.measurement_definitions:
        measurement_definition_repo.create(
            session,
            phase_id=new_phase.id,
            name=definition.name,
            code=definition.code,
            units=definition.units,
            lower_spec_limit=definition.lower_spec_limit,
            upper_spec_limit=definition.upper_spec_limit,
            lower_engineering_limit=definition.lower_engineering_limit,
            upper_engineering_limit=definition.upper_engineering_limit,
            method=definition.method,
            sampling_plan=definition.sampling_plan,
            attributes=deepcopy(definition.attributes) if definition.attributes else None,
        )

    # Clone test plans (structure only)
    for plan in source.test_plans:
        clone_test_plan(session, plan.id, name=f"{plan.name} (Clone)", phase_id=new_phase.id)

    return new_phase


def create_test_plan(session: Session, data: dict) -> TestPlan:
    return test_plan_repo.create(session, **data)


def update_test_plan(session: Session, test_plan_id: str, data: dict) -> TestPlan:
    plan = test_plan_repo.update(session, test_plan_id, **data)
    if not plan:
        raise NotFoundError("Test Plan", test_plan_id)
    return plan


def clone_test_plan(session: Session, test_plan_id: str, name: str | None = None, phase_id: str | None = None) -> TestPlan:
    source = test_plan_repo.get(session, test_plan_id)
    if not source:
        raise NotFoundError("Test Plan", test_plan_id)
    clone = test_plan_repo.create(
        session,
        name=name or f"{source.name} Copy",
        status=source.status,
        phase_id=phase_id or source.phase_id,
        start_date=source.start_date,
        end_date=source.end_date,
        objective=source.objective,
        tags=deepcopy(source.tags) if source.tags else None,
    )

    for allocation in source.device_allocations:
        device_allocation_repo.create(
            session,
            test_plan_id=clone.id,
            device_id=allocation.device_id,
            start_date=allocation.start_date,
            end_date=allocation.end_date,
            notes=allocation.notes,
        )

    return clone


def register_device(session: Session, data: dict) -> Device:
    return device_repo.create(session, **data)


def allocate_device(session: Session, data: dict) -> DeviceAllocation:
    return device_allocation_repo.create(session, **data)


def create_measurement_definition(session: Session, data: dict) -> MeasurementDefinition:
    return measurement_definition_repo.create(session, **data)


def update_measurement_definition(session: Session, definition_id: str, data: dict) -> MeasurementDefinition:
    definition = measurement_definition_repo.update(session, definition_id, **data)
    if not definition:
        raise NotFoundError("Measurement Definition", definition_id)
    return definition


def _detect_limit_anomaly(definition: MeasurementDefinition, value: float) -> bool:
    lower = float(definition.lower_spec_limit) if definition.lower_spec_limit is not None else None
    upper = float(definition.upper_spec_limit) if definition.upper_spec_limit is not None else None
    eng_lower = float(definition.lower_engineering_limit) if definition.lower_engineering_limit is not None else None
    eng_upper = float(definition.upper_engineering_limit) if definition.upper_engineering_limit is not None else None

    limits = [limit for limit in [lower, upper, eng_lower, eng_upper] if limit is not None]
    if not limits:
        return False

    if lower is not None and value < lower:
        return True
    if upper is not None and value > upper:
        return True
    if eng_lower is not None and value < eng_lower:
        return True
    if eng_upper is not None and value > eng_upper:
        return True
    return False


def record_measurement(session: Session, data: dict) -> MeasurementRecord:
    definition = measurement_definition_repo.get(session, data["measurement_definition_id"])
    if not definition:
        raise NotFoundError("Measurement Definition", data["measurement_definition_id"])

    anomaly = _detect_limit_anomaly(definition, data["value"])
    record = measurement_record_repo.create(
        session,
        anomaly_flag=anomaly,
        measured_at=data.get("measured_at", datetime.utcnow()),
        **{k: v for k, v in data.items() if k != "measured_at"},
    )
    return record


def list_measurements(session: Session, test_plan_id: str | None = None) -> list[MeasurementRecord]:
    if test_plan_id:
        return list(measurement_record_repo.list(session, MeasurementRecord.test_plan_id == test_plan_id))
    return list(measurement_record_repo.list(session))
