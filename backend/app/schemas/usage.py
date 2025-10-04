"""Usage model schemas."""
from __future__ import annotations

from typing import Optional

from backend.app.models.enums import DistributionType, UsageScopeType, UsageVariableKind

from .base import ORMModel, TimestampedModel


class UsageEmpiricalSampleCreate(ORMModel):
    variable_id: str
    value: float
    probability: float


class UsageEmpiricalSampleRead(TimestampedModel, UsageEmpiricalSampleCreate):
    pass


class UsageVariableCreate(ORMModel):
    usage_model_id: str
    name: str
    kind: UsageVariableKind
    distribution: Optional[DistributionType] = None
    parameters: Optional[dict] = None
    units: Optional[str] = None


class UsageVariableRead(TimestampedModel, UsageVariableCreate):
    empirical_samples: list[UsageEmpiricalSampleRead] = []


class UsageModelCreate(ORMModel):
    name: str
    description: Optional[str] = None
    meta: Optional[dict] = None


class UsageModelRead(TimestampedModel, UsageModelCreate):
    pass


class UsageModelDetail(UsageModelRead):
    variables: list[UsageVariableRead] = []


class UsageProfileCreate(ORMModel):
    usage_model_id: str
    scope_type: UsageScopeType
    scope_id: str
    mission_profile: Optional[dict] = None


class UsageProfileRead(TimestampedModel, UsageProfileCreate):
    pass


class UsageBindingCreate(ORMModel):
    profile_id: str
    variable_id: str
    acceleration_input: str
    details: Optional[dict] = None


class UsageBindingRead(TimestampedModel, UsageBindingCreate):
    pass
