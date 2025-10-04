"""Usage model endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core import usage
from backend.app.core.exceptions import NotFoundError, ValidationError
from backend.app.schemas import (
    UsageBindingCreate,
    UsageBindingRead,
    UsageEmpiricalSampleCreate,
    UsageEmpiricalSampleRead,
    UsageModelCreate,
    UsageModelDetail,
    UsageModelRead,
    UsageProfileCreate,
    UsageProfileRead,
    UsageVariableCreate,
    UsageVariableRead,
)

from .deps import get_current_user, get_db

router = APIRouter(prefix="/usage", tags=["usage"])


@router.post("/models", response_model=UsageModelRead, status_code=status.HTTP_201_CREATED)
def create_usage_model(payload: UsageModelCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return usage.create_model(session, data)


@router.get("/models", response_model=list[UsageModelRead])
def list_usage_models(session: Session = Depends(get_db)):
    return usage.list_models(session)


@router.get("/models/{model_id}", response_model=UsageModelDetail)
def get_usage_model(model_id: str, session: Session = Depends(get_db)):
    try:
        return usage.get_model_detail(session, model_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/models/{model_id}/vars", response_model=UsageVariableRead, status_code=status.HTTP_201_CREATED)
def add_variable(model_id: str, payload: UsageVariableCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"usage_model_id": model_id, "created_by": user, "updated_by": user})
    return usage.add_variable(session, data)


@router.post("/variables/{variable_id}/empirical", response_model=UsageEmpiricalSampleRead, status_code=status.HTTP_201_CREATED)
def add_empirical(variable_id: str, payload: UsageEmpiricalSampleCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"variable_id": variable_id, "created_by": user, "updated_by": user})
    try:
        return usage.add_empirical_sample(session, data)
    except (NotFoundError, ValidationError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/profiles", response_model=UsageProfileRead, status_code=status.HTTP_201_CREATED)
def create_profile(payload: UsageProfileCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return usage.create_profile(session, data)


@router.get("/profiles", response_model=list[UsageProfileRead])
def list_profiles(session: Session = Depends(get_db)):
    return usage.list_profiles(session)


@router.post("/bindings", response_model=UsageBindingRead, status_code=status.HTTP_201_CREATED)
def add_binding(payload: UsageBindingCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    try:
        return usage.add_binding(session, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
