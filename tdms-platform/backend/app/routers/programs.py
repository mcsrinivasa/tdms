# backend/app/routers/programs.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import crud, schemas, database

router = APIRouter(
    prefix="/programs",
    tags=["Programs"],
)

# ---------------------------
# Endpoints
# ---------------------------

@router.post("/", response_model=schemas.ProgramOut)
def create_program(item: schemas.ProgramCreate, db: Session = Depends(database.get_db)):
    """Create a new program under a group"""
    return crud.create_program(db, item)


@router.get("/", response_model=List[schemas.ProgramOut])
def list_programs(group_id: Optional[int] = None, db: Session = Depends(database.get_db)):
    """
    List all programs.  
    Optional query param: `group_id` to filter by group.
    """
    return crud.list_programs(db, group_id=group_id)


@router.get("/{program_id}", response_model=schemas.ProgramOut)
def get_program(program_id: int, db: Session = Depends(database.get_db)):
    """Get a program by ID"""
    p = crud.get_program(db, program_id)
    if not p:
        raise HTTPException(status_code=404, detail="Program not found")
    return p
