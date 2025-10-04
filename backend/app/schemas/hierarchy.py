"""Hierarchy schemas."""
from __future__ import annotations

from typing import Optional

from .base import ORMModel, TimestampedModel


class GroupBase(ORMModel):
    name: str
    description: Optional[str] = None


class GroupCreate(GroupBase):
    pass


class GroupUpdate(ORMModel):
    name: Optional[str] = None
    description: Optional[str] = None


class GroupRead(TimestampedModel, GroupBase):
    pass


class ProgramBase(ORMModel):
    name: str
    description: Optional[str] = None
    group_id: str


class ProgramCreate(ProgramBase):
    pass


class ProgramUpdate(ORMModel):
    name: Optional[str] = None
    description: Optional[str] = None


class ProgramRead(TimestampedModel, ProgramBase):
    pass


class SubsystemBase(ORMModel):
    name: str
    description: Optional[str] = None
    program_id: str


class SubsystemCreate(SubsystemBase):
    pass


class SubsystemUpdate(ORMModel):
    name: Optional[str] = None
    description: Optional[str] = None


class SubsystemRead(TimestampedModel, SubsystemBase):
    pass


class ComponentBase(ORMModel):
    name: str
    description: Optional[str] = None
    subsystem_id: str


class ComponentCreate(ComponentBase):
    pass


class ComponentUpdate(ORMModel):
    name: Optional[str] = None
    description: Optional[str] = None


class ComponentRead(TimestampedModel, ComponentBase):
    pass
