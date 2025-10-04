"""Hierarchy domain services."""
from __future__ import annotations

from sqlalchemy.orm import Session

from backend.app.models import Component, Group, Program, Subsystem
from backend.app.services import Repository

from .exceptions import NotFoundError


group_repo = Repository(Group)
program_repo = Repository(Program)
subsystem_repo = Repository(Subsystem)
component_repo = Repository(Component)


def create_group(session: Session, data: dict) -> Group:
    return group_repo.create(session, **data)


def list_groups(session: Session) -> list[Group]:
    return list(group_repo.list(session))


def update_group(session: Session, group_id: str, data: dict) -> Group:
    if not data:
        group = group_repo.get(session, group_id)
        if not group:
            raise NotFoundError("Group", group_id)
        return group
    group = group_repo.update(session, group_id, **data)
    if not group:
        raise NotFoundError("Group", group_id)
    return group


def delete_group(session: Session, group_id: str) -> None:
    group = group_repo.get(session, group_id)
    if not group:
        raise NotFoundError("Group", group_id)
    group_repo.delete(session, group_id)


def create_program(session: Session, data: dict) -> Program:
    return program_repo.create(session, **data)


def update_program(session: Session, program_id: str, data: dict) -> Program:
    program = program_repo.update(session, program_id, **data)
    if not program:
        raise NotFoundError("Program", program_id)
    return program


def list_programs(session: Session, group_id: str | None = None) -> list[Program]:
    if group_id:
        return list(program_repo.list(session, Program.group_id == group_id))
    return list(program_repo.list(session))


def delete_program(session: Session, program_id: str) -> None:
    program = program_repo.get(session, program_id)
    if not program:
        raise NotFoundError("Program", program_id)
    program_repo.delete(session, program_id)


def create_subsystem(session: Session, data: dict) -> Subsystem:
    return subsystem_repo.create(session, **data)


def update_subsystem(session: Session, subsystem_id: str, data: dict) -> Subsystem:
    subsystem = subsystem_repo.update(session, subsystem_id, **data)
    if not subsystem:
        raise NotFoundError("Subsystem", subsystem_id)
    return subsystem


def list_subsystems(session: Session, program_id: str | None = None) -> list[Subsystem]:
    if program_id:
        return list(subsystem_repo.list(session, Subsystem.program_id == program_id))
    return list(subsystem_repo.list(session))


def delete_subsystem(session: Session, subsystem_id: str) -> None:
    subsystem = subsystem_repo.get(session, subsystem_id)
    if not subsystem:
        raise NotFoundError("Subsystem", subsystem_id)
    subsystem_repo.delete(session, subsystem_id)


def create_component(session: Session, data: dict) -> Component:
    return component_repo.create(session, **data)


def update_component(session: Session, component_id: str, data: dict) -> Component:
    component = component_repo.update(session, component_id, **data)
    if not component:
        raise NotFoundError("Component", component_id)
    return component


def list_components(session: Session, subsystem_id: str | None = None) -> list[Component]:
    if subsystem_id:
        return list(component_repo.list(session, Component.subsystem_id == subsystem_id))
    return list(component_repo.list(session))


def delete_component(session: Session, component_id: str) -> None:
    component = component_repo.get(session, component_id)
    if not component:
        raise NotFoundError("Component", component_id)
    component_repo.delete(session, component_id)
