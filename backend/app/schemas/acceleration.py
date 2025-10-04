"""Acceleration schemas."""
from __future__ import annotations

from typing import Optional

from backend.app.models.enums import AccelerationModelType, AccelerationScopeType

from .base import ORMModel, TimestampedModel


class AccelerationParameterPayload(ORMModel):
    name: str
    value: float
    units: Optional[str] = None


class AccelerationConfigCreate(ORMModel):
    scope_type: AccelerationScopeType
    scope_id: str
    model_type: AccelerationModelType
    config_metadata: Optional[dict] = None
    parameters: list[AccelerationParameterPayload]


class AccelerationConfigRead(TimestampedModel, AccelerationConfigCreate):
    pass


class AccelerationOverrideCreate(ORMModel):
    config_id: str
    applied_scope_type: AccelerationScopeType
    applied_scope_id: str
    acceleration_factor: float
    reason: Optional[str] = None


class AccelerationOverrideRead(TimestampedModel, AccelerationOverrideCreate):
    pass


class AccelerationComputationRequest(ORMModel):
    model_type: AccelerationModelType
    parameters: list[AccelerationParameterPayload]
    temperature_use: Optional[float] = None


class AccelerationComputationResponse(ORMModel):
    model_type: AccelerationModelType
    acceleration_factor: float
    details: dict
