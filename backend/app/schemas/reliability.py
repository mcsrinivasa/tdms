"""Reliability schemas."""
from __future__ import annotations

from typing import Optional

from backend.app.models.enums import ObservationType, RbdNodeKind, ReliabilityModelType, SimulationKind, UsageScopeType

from .base import ORMModel, TimestampedModel


class ReliabilityObservationIn(ORMModel):
    time: float
    observation_type: ObservationType = ObservationType.FAILURE
    metadata: Optional[dict] = None


class ReliabilityModelCreate(ORMModel):
    scope_type: UsageScopeType
    scope_id: str
    model_type: ReliabilityModelType
    dataset_reference: Optional[str] = None
    notes: Optional[str] = None
    parameters: Optional[dict] = None


class ReliabilityModelRead(TimestampedModel, ReliabilityModelCreate):
    fit_quality: Optional[dict] = None


class ReliabilityResultRead(TimestampedModel, ORMModel):
    model_id: str
    b10: Optional[float] = None
    b50: Optional[float] = None
    mttf: Optional[float] = None
    failure_rate: Optional[float] = None
    hazard_curve: Optional[dict] = None
    reliability_curve: Optional[dict] = None


class ReliabilityFitRequest(ORMModel):
    scope_type: UsageScopeType
    scope_id: str
    model_type: ReliabilityModelType
    observations: list[ReliabilityObservationIn]
    initial_parameters: Optional[dict] = None
    options: Optional[dict] = None


class ReliabilityFitResponse(ORMModel):
    model: ReliabilityModelRead
    result: ReliabilityResultRead


class RbdNodePayload(ORMModel):
    id: str
    name: str
    kind: RbdNodeKind
    k_value: Optional[int] = None
    n_value: Optional[int] = None
    component_ref: Optional[str] = None
    details: Optional[dict] = None


class RbdEdgePayload(ORMModel):
    parent_id: str
    child_id: str


class ReliabilityRbdRequest(ORMModel):
    model_id: str
    nodes: list[RbdNodePayload]
    edges: list[RbdEdgePayload]


class ReliabilitySimulationRequest(ORMModel):
    model_id: str
    simulation_kind: SimulationKind = SimulationKind.MONTE_CARLO
    trials: int = 10000
    usage_profile_id: Optional[str] = None
    overrides: Optional[dict] = None


class ReliabilitySimulationRead(TimestampedModel, ORMModel):
    model_id: str
    simulation_kind: SimulationKind
    trials: int
    configuration: Optional[dict] = None
    results: Optional[dict] = None


class ReliabilityResultResponse(ORMModel):
    model: ReliabilityModelRead
    result: ReliabilityResultRead


class SimulationResponse(ORMModel):
    simulation: ReliabilitySimulationRead
    result: ReliabilityResultRead | None = None
