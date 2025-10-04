"""Acceleration endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core import acceleration
from backend.app.core.exceptions import NotFoundError, ValidationError
from backend.app.models.enums import AccelerationModelType
from backend.app.schemas import (
    AccelerationComputationRequest,
    AccelerationComputationResponse,
    AccelerationConfigCreate,
    AccelerationConfigRead,
    AccelerationOverrideCreate,
    AccelerationOverrideRead,
)

from .deps import get_current_user, get_db

router = APIRouter(prefix="/accel", tags=["acceleration"])


@router.get("/models", response_model=list[str])
def list_models():
    return acceleration.list_models()


@router.post("/params", response_model=AccelerationConfigRead, status_code=status.HTTP_201_CREATED)
def create_accel_config(payload: AccelerationConfigCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    config = acceleration.create_config(session, data)
    return config


@router.post("/compute", response_model=AccelerationComputationResponse)
def compute_acceleration(payload: AccelerationComputationRequest):
    try:
        factor, details = acceleration.compute_for_request(payload.model_type, [param.model_dump() for param in payload.parameters])
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return AccelerationComputationResponse(model_type=payload.model_type, acceleration_factor=factor, details=details)


@router.post("/override", response_model=AccelerationOverrideRead, status_code=status.HTTP_201_CREATED)
def create_override(payload: AccelerationOverrideCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    try:
        return acceleration.add_override(session, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
