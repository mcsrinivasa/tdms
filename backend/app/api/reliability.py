"""Reliability endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core import reliability
from backend.app.core.exceptions import NotFoundError, ValidationError
from backend.app.schemas import (
    RbdEdgePayload,
    RbdNodePayload,
    ReliabilityFitRequest,
    ReliabilityFitResponse,
    ReliabilityResultRead,
    ReliabilityResultResponse,
    ReliabilitySimulationRead,
    ReliabilitySimulationRequest,
    SimulationResponse,
)

from .deps import get_current_user, get_db

router = APIRouter(prefix="/reliability", tags=["reliability"])


@router.post("/fit", response_model=ReliabilityFitResponse, status_code=status.HTTP_201_CREATED)
def fit_reliability(payload: ReliabilityFitRequest, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    request_data = payload.model_dump()
    for observation in request_data["observations"]:
        observation.setdefault("observation_type", "failure")
        observation.setdefault("metadata", {})
    request_data.update({"created_by": user, "updated_by": user})
    try:
        model, result = reliability.fit_model(session, request_data)
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return ReliabilityFitResponse(model=model, result=result)


@router.post("/rbd", status_code=status.HTTP_204_NO_CONTENT)
def update_rbd(payload: dict, session: Session = Depends(get_db)):
    nodes = [node for node in payload.get("nodes", [])]
    edges = [edge for edge in payload.get("edges", [])]
    try:
        reliability.store_rbd(session, payload["model_id"], nodes, edges)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/simulate", response_model=SimulationResponse)
def simulate(payload: ReliabilitySimulationRequest, session: Session = Depends(get_db)):
    usage_profile = None
    if payload.usage_profile_id:
        from backend.app.core import usage

        usage_profile = usage.profile_repo.get(session, payload.usage_profile_id)  # type: ignore[attr-defined]
        if not usage_profile:
            raise HTTPException(status_code=404, detail="Usage profile not found")
    overrides = payload.overrides or {}
    if "acceleration_model" in overrides and isinstance(overrides["acceleration_model"], str):
        overrides["acceleration_model"] = overrides["acceleration_model"]
    try:
        simulation, result = reliability.simulate(session, payload.model_id, payload.trials, usage_profile, overrides)
    except (NotFoundError, ValidationError) as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return SimulationResponse(simulation=simulation, result=result)


@router.get("/results/{result_id}", response_model=ReliabilityResultResponse)
def get_reliability_result(result_id: str, session: Session = Depends(get_db)):
    result = reliability.result_repo.get(session, result_id)  # type: ignore[attr-defined]
    if not result:
        raise HTTPException(status_code=404, detail="Result not found")
    model = reliability.model_repo.get(session, result.model_id)  # type: ignore[attr-defined]
    if not model:
        raise HTTPException(status_code=404, detail="Model not found")
    return ReliabilityResultResponse(model=model, result=result)
