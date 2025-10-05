# backend/app/models.py
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, ForeignKey, JSON, Float, DateTime, Text, Boolean,
    Enum, UniqueConstraint, Index, Date
)
from sqlalchemy.orm import relationship
from .database import Base
import enum


# ---------------------------
# Small helpers
# ---------------------------
def now_utc():
    return datetime.utcnow()


class OwnerType(str, enum.Enum):
    group = "group"
    program = "program"
    subsystem = "subsystem"
    component = "component"


class AccelScope(str, enum.Enum):
    measurement = "measurement"
    testplan = "testplan"
    phase = "phase"


# ---------------------------
# Core hierarchy
# ---------------------------
class Group(Base):
    __tablename__ = "groups"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    programs = relationship("Program", back_populates="group", cascade="all, delete-orphan")


class Program(Base):
    __tablename__ = "programs"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    group_id = Column(Integer, ForeignKey("groups.id", ondelete="CASCADE"), nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    group = relationship("Group", back_populates="programs")
    subsystems = relationship("Subsystem", back_populates="program", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("group_id", "name", name="uq_program_name_in_group"),
    )


class Subsystem(Base):
    __tablename__ = "subsystems"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    program_id = Column(Integer, ForeignKey("programs.id", ondelete="CASCADE"), nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    program = relationship("Program", back_populates="subsystems")
    components = relationship("Component", back_populates="subsystem", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("program_id", "name", name="uq_subsystem_name_in_program"),
    )


class Component(Base):
    __tablename__ = "components"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    subsystem_id = Column(Integer, ForeignKey("subsystems.id", ondelete="CASCADE"), nullable=False)
    description = Column(Text, default="")
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    subsystem = relationship("Subsystem", back_populates="components")

    __table_args__ = (
        UniqueConstraint("subsystem_id", "name", name="uq_component_name_in_subsystem"),
    )


# ---------------------------
# Phases (attachable to any owner in the hierarchy)
# ---------------------------
class Phase(Base):
    __tablename__ = "phases"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    owner_type = Column(Enum(OwnerType), nullable=False)
    owner_id = Column(Integer, nullable=False)  # FK depends on owner_type; enforce in code
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    __table_args__ = (
        UniqueConstraint("owner_type", "owner_id", "name", name="uq_phase_name_per_owner"),
        Index("ix_phase_owner", "owner_type", "owner_id"),
    )


# ---------------------------
# Test plans & devices & allocations
# ---------------------------
class TestPlan(Base):
    __tablename__ = "test_plans"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    phase_id = Column(Integer, ForeignKey("phases.id", ondelete="CASCADE"), nullable=False)
    description = Column(Text, default="")
    tags = Column(JSON, default=list)  # simple list of strings
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    phase = relationship("Phase")
    allocations = relationship("Allocation", back_populates="test_plan", cascade="all, delete-orphan")

    __table_args__ = (
        UniqueConstraint("phase_id", "name", name="uq_testplan_name_per_phase"),
    )


class Device(Base):
    __tablename__ = "devices"
    id = Column(Integer, primary_key=True)
    serial = Column(String, unique=True, nullable=False)
    sku = Column(String, default="")
    attributes = Column(JSON, default=dict)  # arbitrary meta (build, lot, etc.)
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)


class Allocation(Base):
    __tablename__ = "allocations"
    id = Column(Integer, primary_key=True)
    test_plan_id = Column(Integer, ForeignKey("test_plans.id", ondelete="CASCADE"), nullable=False)
    device_id = Column(Integer, ForeignKey("devices.id", ondelete="CASCADE"), nullable=False)
    start_date = Column(Date, nullable=True)
    end_date = Column(Date, nullable=True)
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    test_plan = relationship("TestPlan", back_populates="allocations")
    device = relationship("Device")

    __table_args__ = (
        UniqueConstraint("test_plan_id", "device_id", name="uq_allocation_unique"),
        Index("ix_allocation_tp_dev", "test_plan_id", "device_id"),
    )


# ---------------------------
# Measurement definitions & templates (multi-sheet defined in JSON)
# ---------------------------
class MeasurementDef(Base):
    __tablename__ = "measurement_defs"
    id = Column(Integer, primary_key=True)
    code = Column(String, nullable=False)  # short code, e.g., "Vout_ripple"
    name = Column(String, nullable=False)
    units = Column(String, default="")
    lsl = Column(Float, nullable=True)   # Lower Spec Limit
    usl = Column(Float, nullable=True)   # Upper Spec Limit
    lel = Column(Float, nullable=True)   # Lower Engineering Limit
    uel = Column(Float, nullable=True)   # Upper Engineering Limit
    method = Column(String, default="")
    sampling_plan = Column(String, default="")
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    __table_args__ = (
        UniqueConstraint("code", name="uq_measurement_code"),
        Index("ix_measurement_name", "name"),
    )


class Template(Base):
    """
    Keep KISS: store a JSON definition describing sheets and which MeasurementDefs map to columns.
    Example:
    {
      "sheets": [
        {"name": "Electrical", "columns": [{"col":"A","measurement_code":"Vout_ripple"}, ...]},
        {"name": "Thermal",    "columns": [{"col":"B","measurement_code":"CaseTemp"}, ...]}
      ],
      "instructions": "How to capture data..."
    }
    """
    __tablename__ = "templates"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    definition = Column(JSON, default=dict)
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)


# ---------------------------
# Accel model bindings (per SRS: apply at measurement/testplan/phase)
# ---------------------------
class AccelBinding(Base):
    __tablename__ = "accel_bindings"
    id = Column(Integer, primary_key=True)
    scope = Column(Enum(AccelScope), nullable=False)   # where it applies
    scope_id = Column(Integer, nullable=False)         # id in that scope
    model = Column(String, nullable=False)             # "Arrhenius", "Eyring", "IPOL", "Coffin-Manson", "Custom"
    params = Column(JSON, default=dict)                # e.g., {"Ea":0.7,"Tuse":298,"Tstress":358}
    af_override = Column(Float, nullable=True)         # manual AF if provided
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    __table_args__ = (
        Index("ix_accel_scope", "scope", "scope_id"),
    )


# ---------------------------
# Usage models (variables + optional empirical tables)
# ---------------------------
class UsageModel(Base):
    __tablename__ = "usage_models"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    meta = Column(JSON, default=dict)  # description, owner, etc.
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    variables = relationship("UsageVariable", back_populates="model", cascade="all, delete-orphan")
    empirical_sets = relationship("UsageEmpirical", back_populates="model", cascade="all, delete-orphan")


class UsageVariable(Base):
    __tablename__ = "usage_variables"
    id = Column(Integer, primary_key=True)
    model_id = Column(Integer, ForeignKey("usage_models.id", ondelete="CASCADE"), nullable=False)
    name = Column(String, nullable=False)           # e.g., "AmbientTemp"
    dist_type = Column(String, nullable=False)      # "Normal", "Lognormal", "Gamma", "Uniform", ...
    params = Column(JSON, default=dict)             # {"mu":30,"sigma":5}
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    model = relationship("UsageModel", back_populates="variables")

    __table_args__ = (
        UniqueConstraint("model_id", "name", name="uq_usage_var_per_model"),
    )


class UsageEmpirical(Base):
    __tablename__ = "usage_empirical"
    id = Column(Integer, primary_key=True)
    model_id = Column(Integer, ForeignKey("usage_models.id", ondelete="CASCADE"), nullable=False)
    # Simple KISS: store an array of {value, weight} rows or a histogram in JSON
    data = Column(JSON, default=list)
    notes = Column(Text, default="")
    created_at = Column(DateTime, default=now_utc)

    model = relationship("UsageModel", back_populates="empirical_sets")


# ---------------------------
# Reliability fits & RBD placeholders (to be built out later)
# ---------------------------
class ReliabilityFit(Base):
    __tablename__ = "reliability_fits"
    id = Column(Integer, primary_key=True)
    scope = Column(Enum(OwnerType), nullable=False)  # tie a fit to any hierarchy owner or component
    scope_id = Column(Integer, nullable=False)
    dist = Column(String, nullable=False)           # "Weibull","Lognormal","Exponential","NHPP","Mixed"
    params = Column(JSON, default=dict)             # {"beta":1.4,"eta":1200,...} etc.
    data_ref = Column(String, default="")           # where data came from (file id, query id)
    created_at = Column(DateTime, default=now_utc)
    updated_at = Column(DateTime, default=now_utc, onupdate=now_utc)

    __table_args__ = (
        Index("ix_fit_scope", "scope", "scope_id"),
    )


class RBDNode(Base):
    """
    Minimal RBD node: series/parallel/k-of-n. We’ll wire children in a separate table for KISS.
    """
    __tablename__ = "rbd_nodes"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    kind = Column(String, nullable=False)     # "series","parallel","kofn","leaf"
    k = Column(Integer, nullable=True)        # for k-of-n
    # Link a leaf to a reliability fit (component-level)
    reliability_fit_id = Column(Integer, ForeignKey("reliability_fits.id", ondelete="SET NULL"), nullable=True)
    meta = Column(JSON, default=dict)


class RBDLink(Base):
    """
    Parent-child links to build the tree/graph.
    """
    __tablename__ = "rbd_links"
    id = Column(Integer, primary_key=True)
    parent_id = Column(Integer, ForeignKey("rbd_nodes.id", ondelete="CASCADE"), nullable=False)
    child_id = Column(Integer, ForeignKey("rbd_nodes.id", ondelete="CASCADE"), nullable=False)
