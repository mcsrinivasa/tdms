# backend/app/routers/subsystems.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import crud, schemas, database

router = APIRouter(
    prefix="/subsystems",
    tags=["Subsystems"],
)

# ---------------------------
# Endpoints
# ---------------------------

@router.post("/", response_model=schemas.SubsystemOut)
def create_subsystem(item: schemas.SubsystemCreate, db: Session = Depends(database.get_db)):
    """Create a new subsystem under a program"""
    return crud.create_subsystem(db, item)


@router.get("/", response_model=List[schemas.SubsystemOut])
def list_subsystems(program_id: Optional[int] = None, db: Session = Depends(database.get_db)):
    """
    List all subsystems.  
    Optional query param: `program_id` to filter by program.
    """
    return crud.list_subsystems(db, program_id=program_id)


@router.get("/{subsystem_id}", response_model=schemas.SubsystemOut)
def get_subsystem(subsystem_id: int, db: Session = Depends(database.get_db)):
    """Get a subsystem by ID"""
    s = crud.get_subsystem(db, subsystem_id)
    if not s:
        raise HTTPException(status_code=404, detail="Subsystem not found")
    return s
