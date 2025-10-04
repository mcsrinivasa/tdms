"""Domain enumerations used across models and schemas."""
from __future__ import annotations

from enum import Enum


class EntityType(str, Enum):
    GROUP = "group"
    PROGRAM = "program"
    SUBSYSTEM = "subsystem"
    COMPONENT = "component"


class PhaseStatus(str, Enum):
    DRAFT = "draft"
    ACTIVE = "active"
    COMPLETE = "complete"
    ARCHIVED = "archived"


class TestPlanStatus(str, Enum):
    DRAFT = "draft"
    SCHEDULED = "scheduled"
    RUNNING = "running"
    COMPLETE = "complete"
    ARCHIVED = "archived"


class MeasurementMethod(str, Enum):
    MANUAL = "manual"
    AUTOMATED = "automated"
    CALCULATED = "calculated"


class DistributionType(str, Enum):
    NORMAL = "normal"
    LOGNORMAL = "lognormal"
    GAMMA = "gamma"
    WEIBULL = "weibull"
    EXPONENTIAL = "exponential"
    EMPIRICAL = "empirical"


class AccelerationModelType(str, Enum):
    ARRHENIUS = "arrhenius"
    EYRING = "eyring"
    INVERSE_POWER = "inverse_power"
    COFFIN_MANSON = "coffin_manson"
    CUSTOM = "custom"


class ReliabilityModelType(str, Enum):
    WEIBULL = "weibull"
    LOGNORMAL = "lognormal"
    EXPONENTIAL = "exponential"
    NHPP = "nhpp"
    MIXED = "mixed"


class RbdNodeKind(str, Enum):
    SERIES = "series"
    PARALLEL = "parallel"
    K_OF_N = "k_of_n"
    COMPONENT = "component"


class IngestionStatus(str, Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class TemplateFormat(str, Enum):
    XLSX = "xlsx"
    CSV = "csv"


class UsageVariableKind(str, Enum):
    PARAMETRIC = "parametric"
    EMPIRICAL = "empirical"


class Role(str, Enum):
    ADMIN = "admin"
    ENGINEER = "engineer"
    ANALYST = "analyst"
    VIEWER = "viewer"

class AccelerationScopeType(str, Enum):
    PHASE = "phase"
    TEST_PLAN = "test_plan"
    MEASUREMENT = "measurement"

class UsageScopeType(str, Enum):
    GROUP = "group"
    PROGRAM = "program"
    SUBSYSTEM = "subsystem"
    COMPONENT = "component"
    PHASE = "phase"
    TEST_PLAN = "test_plan"

class ObservationType(str, Enum):
    FAILURE = "failure"
    CENSORED = "censored"
    SUSPENDED = "suspended"


class SimulationKind(str, Enum):
    MONTE_CARLO = "monte_carlo"
    ANALYTICAL = "analytical"
