"""Reliability modelling ORM definitions."""
from __future__ import annotations

from sqlalchemy import Enum, ForeignKey, JSON, Numeric, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base
from .enums import ObservationType, RbdNodeKind, ReliabilityModelType, SimulationKind, UsageScopeType
from .mixins import AuditMixin, TimestampMixin, UUIDPrimaryKeyMixin


class ReliabilityModel(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "reliability_models"

    scope_type: Mapped[UsageScopeType] = mapped_column(Enum(UsageScopeType), nullable=False)
    scope_id: Mapped[str] = mapped_column(String(36), nullable=False)
    model_type: Mapped[ReliabilityModelType] = mapped_column(Enum(ReliabilityModelType), nullable=False)
    dataset_reference: Mapped[str | None] = mapped_column(String(255), nullable=True)
    notes: Mapped[str | None] = mapped_column(Text(), nullable=True)

    parameters: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    fit_quality: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    observations: Mapped[list["ReliabilityObservation"]] = relationship(
        "ReliabilityObservation", back_populates="model", cascade="all, delete-orphan"
    )
    results: Mapped[list["ReliabilityResult"]] = relationship(
        "ReliabilityResult", back_populates="model", cascade="all, delete-orphan"
    )
    simulations: Mapped[list["ReliabilitySimulation"]] = relationship(
        "ReliabilitySimulation", back_populates="model", cascade="all, delete-orphan"
    )
    rbd_nodes: Mapped[list["ReliabilityRbdNode"]] = relationship(
        "ReliabilityRbdNode", back_populates="model", cascade="all, delete-orphan"
    )


class ReliabilityObservation(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "reliability_observations"

    model_id: Mapped[str] = mapped_column(ForeignKey("reliability_models.id", ondelete="CASCADE"), nullable=False)
    time: Mapped[float] = mapped_column(Numeric(18, 6), nullable=False)
    observation_type: Mapped[ObservationType] = mapped_column(Enum(ObservationType), nullable=False)
    details: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    model: Mapped[ReliabilityModel] = relationship("ReliabilityModel", back_populates="observations")


class ReliabilityResult(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "reliability_results"

    model_id: Mapped[str] = mapped_column(ForeignKey("reliability_models.id", ondelete="CASCADE"), nullable=False)
    b10: Mapped[float | None] = mapped_column(Numeric(18, 6), nullable=True)
    b50: Mapped[float | None] = mapped_column(Numeric(18, 6), nullable=True)
    mttf: Mapped[float | None] = mapped_column(Numeric(18, 6), nullable=True)
    failure_rate: Mapped[float | None] = mapped_column(Numeric(18, 6), nullable=True)
    hazard_curve: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    reliability_curve: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    model: Mapped[ReliabilityModel] = relationship("ReliabilityModel", back_populates="results")


class ReliabilitySimulation(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "reliability_simulations"

    model_id: Mapped[str] = mapped_column(ForeignKey("reliability_models.id", ondelete="CASCADE"), nullable=False)
    simulation_kind: Mapped[SimulationKind] = mapped_column(Enum(SimulationKind), nullable=False)
    trials: Mapped[int] = mapped_column(nullable=False)
    configuration: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    results: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    model: Mapped[ReliabilityModel] = relationship("ReliabilityModel", back_populates="simulations")


class ReliabilityRbdNode(UUIDPrimaryKeyMixin, TimestampMixin, AuditMixin, Base):
    __tablename__ = "reliability_rbd_nodes"

    model_id: Mapped[str] = mapped_column(ForeignKey("reliability_models.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    kind: Mapped[RbdNodeKind] = mapped_column(Enum(RbdNodeKind), nullable=False)
    k_value: Mapped[int | None] = mapped_column(nullable=True)
    n_value: Mapped[int | None] = mapped_column(nullable=True)
    component_ref: Mapped[str | None] = mapped_column(String(36), nullable=True)
    details: Mapped[dict | None] = mapped_column(JSON, nullable=True)

    model: Mapped[ReliabilityModel] = relationship("ReliabilityModel", back_populates="rbd_nodes")
    children: Mapped[list["ReliabilityRbdEdge"]] = relationship(
        "ReliabilityRbdEdge", foreign_keys="ReliabilityRbdEdge.parent_id", cascade="all, delete-orphan"
    )
    parents: Mapped[list["ReliabilityRbdEdge"]] = relationship(
        "ReliabilityRbdEdge", foreign_keys="ReliabilityRbdEdge.child_id", cascade="all, delete-orphan"
    )


class ReliabilityRbdEdge(UUIDPrimaryKeyMixin, Base):
    __tablename__ = "reliability_rbd_edges"

    model_id: Mapped[str] = mapped_column(ForeignKey("reliability_models.id", ondelete="CASCADE"), nullable=False)
    parent_id: Mapped[str] = mapped_column(ForeignKey("reliability_rbd_nodes.id", ondelete="CASCADE"), nullable=False)
    child_id: Mapped[str] = mapped_column(ForeignKey("reliability_rbd_nodes.id", ondelete="CASCADE"), nullable=False)

    model: Mapped[ReliabilityModel] = relationship("ReliabilityModel")
