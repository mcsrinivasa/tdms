# backend/app/schemas.py
from datetime import date, datetime
from typing import List, Optional, Dict, Any
from pydantic import BaseModel
from enum import Enum


# ---------------------------
# Shared enums
# ---------------------------
class OwnerType(str, Enum):
    group = "group"
    program = "program"
    subsystem = "subsystem"
    component = "component"


class AccelBindingScope(str, Enum):
    measurement = "measurement"
    testplan = "testplan"
    phase = "phase"


# ---------------------------
# Core hierarchy
# ---------------------------
class GroupBase(BaseModel):
    name: str
    description: Optional[str] = ""


class GroupCreate(GroupBase):
    pass


class GroupOut(GroupBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class ProgramBase(BaseModel):
    name: str
    description: Optional[str] = ""


class ProgramCreate(ProgramBase):
    group_id: int


class ProgramOut(ProgramBase):
    id: int
    group_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class SubsystemBase(BaseModel):
    name: str
    description: Optional[str] = ""


class SubsystemCreate(SubsystemBase):
    program_id: int


class SubsystemOut(SubsystemBase):
    id: int
    program_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class ComponentBase(BaseModel):
    name: str
    description: Optional[str] = ""


class ComponentCreate(ComponentBase):
    subsystem_id: int


class ComponentOut(ComponentBase):
    id: int
    subsystem_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


# ---------------------------
# Phases
# ---------------------------
class PhaseBase(BaseModel):
    name: str
    owner_type: OwnerType
    owner_id: int
    notes: Optional[str] = ""


class PhaseCreate(PhaseBase):
    pass


class PhaseOut(PhaseBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


# ---------------------------
# Test Plans, Devices, Allocations
# ---------------------------
class TestPlanBase(BaseModel):
    name: str
    description: Optional[str] = ""
    tags: Optional[List[str]] = []


class TestPlanCreate(TestPlanBase):
    phase_id: int


class TestPlanOut(TestPlanBase):
    id: int
    phase_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class DeviceBase(BaseModel):
    serial: str
    sku: Optional[str] = ""
    attributes: Optional[Dict[str, Any]] = {}


class DeviceCreate(DeviceBase):
    pass


class DeviceOut(DeviceBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class AllocationBase(BaseModel):
    test_plan_id: int
    device_id: int
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    notes: Optional[str] = ""


class AllocationCreate(AllocationBase):
    pass


class AllocationOut(AllocationBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


# ---------------------------
# Measurement Defs & Templates
# ---------------------------
class MeasurementDefBase(BaseModel):
    code: str
    name: str
    units: Optional[str] = ""
    lsl: Optional[float] = None
    usl: Optional[float] = None
    lel: Optional[float] = None
    uel: Optional[float] = None
    method: Optional[str] = ""
    sampling_plan: Optional[str] = ""


class MeasurementDefCreate(MeasurementDefBase):
    pass


class MeasurementDefOut(MeasurementDefBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class TemplateBase(BaseModel):
    name: str
    definition: Dict[str, Any]


class TemplateCreate(TemplateBase):
    pass


class TemplateOut(TemplateBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


# ---------------------------
# AccelBindingeration Models
# ---------------------------
class AccelBindingerationBindingBase(BaseModel):
    scope: AccelBindingScope
    scope_id: int
    model: str
    params: Dict[str, Any]
    af_override: Optional[float] = None
    notes: Optional[str] = ""


class AccelBindingerationBindingCreate(AccelBindingerationBindingBase):
    pass


class AccelBindingerationBindingOut(AccelBindingerationBindingBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


# ---------------------------
# Usage Models
# ---------------------------
class UsageVariableBase(BaseModel):
    name: str
    dist_type: str
    params: Dict[str, Any]


class UsageVariableCreate(UsageVariableBase):
    model_id: int


class UsageVariableOut(UsageVariableBase):
    id: int
    model_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class UsageEmpiricalBase(BaseModel):
    data: List[Dict[str, Any]]
    notes: Optional[str] = ""


class UsageEmpiricalCreate(UsageEmpiricalBase):
    model_id: int


class UsageEmpiricalOut(UsageEmpiricalBase):
    id: int
    model_id: int
    created_at: datetime

    class Config:
        orm_mode = True


class UsageModelBase(BaseModel):
    name: str
    metadata: Optional[Dict[str, Any]] = {}


class UsageModelCreate(UsageModelBase):
    pass


class UsageModelOut(UsageModelBase):
    id: int
    created_at: datetime
    updated_at: datetime
    variables: List[UsageVariableOut] = []
    empirical_sets: List[UsageEmpiricalOut] = []

    class Config:
        orm_mode = True


# ---------------------------
# Reliability Fits & RBD
# ---------------------------
class ReliabilityFitBase(BaseModel):
    scope: OwnerType
    scope_id: int
    dist: str
    params: Dict[str, Any]
    data_ref: Optional[str] = ""


class ReliabilityFitCreate(ReliabilityFitBase):
    pass


class ReliabilityFitOut(ReliabilityFitBase):
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True


class RBDNodeBase(BaseModel):
    name: str
    kind: str
    k: Optional[int] = None
    reliability_fit_id: Optional[int] = None
    metadata: Optional[Dict[str, Any]] = {}


class RBDNodeCreate(RBDNodeBase):
    pass


class RBDNodeOut(RBDNodeBase):
    id: int

    class Config:
        orm_mode = True


class RBDLinkBase(BaseModel):
    parent_id: int
    child_id: int


class RBDLinkCreate(RBDLinkBase):
    pass


class RBDLinkOut(RBDLinkBase):
    id: int

    class Config:
        orm_mode = True
