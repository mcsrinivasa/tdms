"""Planning endpoints."""
from __future__ import annotations

from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core import planning
from backend.app.core.exceptions import NotFoundError, ValidationError
from backend.app.schemas import (
    DeviceAllocationCreate,
    DeviceAllocationRead,
    DeviceCreate,
    DeviceRead,
    DeviceUpdate,
    EvaluationGroupCreate,
    EvaluationGroupRead,
    InstructionCreate,
    InstructionRead,
    MeasurementDefinitionCreate,
    MeasurementDefinitionRead,
    MeasurementDefinitionUpdate,
    MeasurementRecordCreate,
    MeasurementRecordRead,
    PhaseCreate,
    PhaseRead,
    PhaseUpdate,
    TestPlanCreate,
    TestPlanRead,
    TestPlanUpdate,
)

from .deps import get_current_user, get_db

router = APIRouter(prefix="/planning", tags=["planning"])


@router.post("/phases", response_model=PhaseRead, status_code=status.HTTP_201_CREATED)
def create_phase(payload: PhaseCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return planning.create_phase(session, data)


@router.get("/phases", response_model=list[PhaseRead])
def list_phases(session: Session = Depends(get_db)):
    return list(planning.phase_repo.list(session))  # type: ignore[attr-defined]


@router.patch("/phases/{phase_id}", response_model=PhaseRead)
def update_phase(phase_id: str, payload: PhaseUpdate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump(exclude_unset=True)
    if data:
        data["updated_by"] = user
    try:
        return planning.update_phase(session, phase_id, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/phases/{phase_id}/clone", response_model=PhaseRead)
def clone_phase(phase_id: str, name: str, session: Session = Depends(get_db)):
    try:
        return planning.clone_phase(session, phase_id, name)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/test-plans", response_model=TestPlanRead, status_code=status.HTTP_201_CREATED)
def create_test_plan(payload: TestPlanCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return planning.create_test_plan(session, data)


@router.patch("/test-plans/{test_plan_id}", response_model=TestPlanRead)
def update_test_plan(test_plan_id: str, payload: TestPlanUpdate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump(exclude_unset=True)
    if data:
        data["updated_by"] = user
    try:
        return planning.update_test_plan(session, test_plan_id, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/test-plans/{test_plan_id}/clone", response_model=TestPlanRead)
def clone_test_plan(test_plan_id: str, name: str | None = None, session: Session = Depends(get_db)):
    try:
        return planning.clone_test_plan(session, test_plan_id, name=name)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/devices", response_model=DeviceRead, status_code=status.HTTP_201_CREATED)
def register_device(payload: DeviceCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return planning.register_device(session, data)


@router.patch("/devices/{device_id}", response_model=DeviceRead)
def update_device(device_id: str, payload: DeviceUpdate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    device = planning.device_repo.update(session, device_id, **payload.model_dump(exclude_unset=True, exclude_none=True), updated_by=user)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@router.post("/device-allocations", response_model=DeviceAllocationRead, status_code=status.HTTP_201_CREATED)
def allocate_device(payload: DeviceAllocationCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return planning.allocate_device(session, data)


@router.post("/measurement-definitions", response_model=MeasurementDefinitionRead, status_code=status.HTTP_201_CREATED)
def create_measurement_definition(payload: MeasurementDefinitionCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return planning.create_measurement_definition(session, data)


@router.patch("/measurement-definitions/{definition_id}", response_model=MeasurementDefinitionRead)
def update_measurement_definition(definition_id: str, payload: MeasurementDefinitionUpdate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump(exclude_unset=True)
    if data:
        data["updated_by"] = user
    try:
        return planning.update_measurement_definition(session, definition_id, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/measurement-records", response_model=MeasurementRecordRead, status_code=status.HTTP_201_CREATED)
def record_measurement(payload: MeasurementRecordCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    if "measured_at" not in data or data["measured_at"] is None:
        data["measured_at"] = datetime.utcnow()
    data.update({"created_by": user, "updated_by": user})
    try:
        return planning.record_measurement(session, data)
    except (NotFoundError, ValidationError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/measurement-records", response_model=list[MeasurementRecordRead])
def list_measurements(test_plan_id: str | None = None, session: Session = Depends(get_db)):
    return planning.list_measurements(session, test_plan_id=test_plan_id)


@router.post("/evaluation-groups", response_model=EvaluationGroupRead, status_code=status.HTTP_201_CREATED)
def create_evaluation_group(payload: EvaluationGroupCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return planning.evaluation_group_repo.create(session, **data)


@router.post("/instructions", response_model=InstructionRead, status_code=status.HTTP_201_CREATED)
def create_instruction(payload: InstructionCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return planning.instruction_repo.create(session, **data)


@router.get("/test-plans", response_model=list[TestPlanRead])
def list_test_plans(session: Session = Depends(get_db)):
    return list(planning.test_plan_repo.list(session))  # type: ignore[attr-defined]
