# backend/app/routers/allocations.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import crud, schemas, database

router = APIRouter(
    prefix="/allocations",
    tags=["Allocations"],
)

# ---------------------------
# Endpoints
# ---------------------------

@router.post("/", response_model=schemas.AllocationOut)
def create_allocation(item: schemas.AllocationCreate, db: Session = Depends(database.get_db)):
    """Assign a device to a test plan"""
    return crud.create_allocation(db, item)


@router.get("/", response_model=List[schemas.AllocationOut])
def list_allocations(test_plan_id: Optional[int] = None, db: Session = Depends(database.get_db)):
    """
    List all allocations.  
    Optional query param: `test_plan_id` to filter by test plan.
    """
    return crud.list_allocations(db, test_plan_id=test_plan_id)
