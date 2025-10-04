"""Hierarchy API endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from backend.app.core import hierarchy
from backend.app.core.exceptions import DomainError, NotFoundError
from backend.app.schemas import (
    ComponentCreate,
    ComponentRead,
    ComponentUpdate,
    GroupCreate,
    GroupRead,
    GroupUpdate,
    ProgramCreate,
    ProgramRead,
    ProgramUpdate,
    SubsystemCreate,
    SubsystemRead,
    SubsystemUpdate,
)

from .deps import get_current_user, get_db

router = APIRouter(prefix="/hierarchy", tags=["hierarchy"])


@router.post("/groups", response_model=GroupRead, status_code=status.HTTP_201_CREATED)
def create_group(payload: GroupCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    group = hierarchy.create_group(session, data)
    return group


@router.get("/groups", response_model=list[GroupRead])
def list_groups(session: Session = Depends(get_db)):
    return hierarchy.list_groups(session)


@router.patch("/groups/{group_id}", response_model=GroupRead)
def update_group(group_id: str, payload: GroupUpdate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = {k: v for k, v in payload.model_dump(exclude_unset=True).items()}
    if data:
        data["updated_by"] = user
    try:
        return hierarchy.update_group(session, group_id, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/groups/{group_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_group(group_id: str, session: Session = Depends(get_db)):
    try:
        hierarchy.delete_group(session, group_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/programs", response_model=ProgramRead, status_code=status.HTTP_201_CREATED)
def create_program(payload: ProgramCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return hierarchy.create_program(session, data)


@router.get("/programs", response_model=list[ProgramRead])
def list_programs(group_id: str | None = None, session: Session = Depends(get_db)):
    return hierarchy.list_programs(session, group_id=group_id)


@router.patch("/programs/{program_id}", response_model=ProgramRead)
def update_program(program_id: str, payload: ProgramUpdate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = {k: v for k, v in payload.model_dump(exclude_unset=True).items()}
    if data:
        data["updated_by"] = user
    try:
        return hierarchy.update_program(session, program_id, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/programs/{program_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_program(program_id: str, session: Session = Depends(get_db)):
    try:
        hierarchy.delete_program(session, program_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/subsystems", response_model=SubsystemRead, status_code=status.HTTP_201_CREATED)
def create_subsystem(payload: SubsystemCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return hierarchy.create_subsystem(session, data)


@router.get("/subsystems", response_model=list[SubsystemRead])
def list_subsystems(program_id: str | None = None, session: Session = Depends(get_db)):
    return hierarchy.list_subsystems(session, program_id=program_id)


@router.patch("/subsystems/{subsystem_id}", response_model=SubsystemRead)
def update_subsystem(subsystem_id: str, payload: SubsystemUpdate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = {k: v for k, v in payload.model_dump(exclude_unset=True).items()}
    if data:
        data["updated_by"] = user
    try:
        return hierarchy.update_subsystem(session, subsystem_id, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/subsystems/{subsystem_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_subsystem(subsystem_id: str, session: Session = Depends(get_db)):
    try:
        hierarchy.delete_subsystem(session, subsystem_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.post("/components", response_model=ComponentRead, status_code=status.HTTP_201_CREATED)
def create_component(payload: ComponentCreate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = payload.model_dump()
    data.update({"created_by": user, "updated_by": user})
    return hierarchy.create_component(session, data)


@router.get("/components", response_model=list[ComponentRead])
def list_components(subsystem_id: str | None = None, session: Session = Depends(get_db)):
    return hierarchy.list_components(session, subsystem_id=subsystem_id)


@router.patch("/components/{component_id}", response_model=ComponentRead)
def update_component(component_id: str, payload: ComponentUpdate, session: Session = Depends(get_db), user: str = Depends(get_current_user)):
    data = {k: v for k, v in payload.model_dump(exclude_unset=True).items()}
    if data:
        data["updated_by"] = user
    try:
        return hierarchy.update_component(session, component_id, data)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@router.delete("/components/{component_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_component(component_id: str, session: Session = Depends(get_db)):
    try:
        hierarchy.delete_component(session, component_id)
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
