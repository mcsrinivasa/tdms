# backend/app/routers/phases.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import crud, schemas, database

router = APIRouter(
    prefix="/phases",
    tags=["Phases"],
)

# ---------------------------
# Endpoints
# ---------------------------

@router.post("/", response_model=schemas.PhaseOut)
def create_phase(item: schemas.PhaseCreate, db: Session = Depends(database.get_db)):
    """Create a new phase under a group, program, subsystem, or component"""
    return crud.create_phase(db, item)


@router.get("/", response_model=List[schemas.PhaseOut])
def list_phases(
    owner_type: Optional[str] = None,
    owner_id: Optional[int] = None,
    db: Session = Depends(database.get_db),
):
    """
    List all phases.  
    Optional query params: `owner_type`, `owner_id` to filter by hierarchy owner.
    Example: `/phases/?owner_type=program&owner_id=1`
    """
    return crud.list_phases(db, owner_type=owner_type, owner_id=owner_id)


@router.get("/{phase_id}", response_model=schemas.PhaseOut)
def get_phase(phase_id: int, db: Session = Depends(database.get_db)):
    """Get a phase by ID"""
    ph = crud.get_phase(db, phase_id)
    if not ph:
        raise HTTPException(status_code=404, detail="Phase not found")
    return ph
