# backend/app/routers/testplans.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import crud, schemas, database

router = APIRouter(
    prefix="/testplans",
    tags=["Test Plans"],
)

# ---------------------------
# Endpoints
# ---------------------------

@router.post("/", response_model=schemas.TestPlanOut)
def create_testplan(item: schemas.TestPlanCreate, db: Session = Depends(database.get_db)):
    """Create a new test plan under a phase"""
    return crud.create_testplan(db, item)


@router.get("/", response_model=List[schemas.TestPlanOut])
def list_testplans(phase_id: Optional[int] = None, db: Session = Depends(database.get_db)):
    """
    List all test plans.  
    Optional query param: `phase_id` to filter by phase.
    """
    return crud.list_testplans(db, phase_id=phase_id)


@router.get("/{testplan_id}", response_model=schemas.TestPlanOut)
def get_testplan(testplan_id: int, db: Session = Depends(database.get_db)):
    """Get a test plan by ID"""
    tp = crud.get_testplan(db, testplan_id)
    if not tp:
        raise HTTPException(status_code=404, detail="Test plan not found")
    return tp
