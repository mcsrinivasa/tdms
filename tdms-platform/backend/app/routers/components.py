# backend/app/routers/components.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Optional
from .. import crud, schemas, database

router = APIRouter(
    prefix="/components",
    tags=["Components"],
)

# ---------------------------
# Endpoints
# ---------------------------

@router.post("/", response_model=schemas.ComponentOut)
def create_component(item: schemas.ComponentCreate, db: Session = Depends(database.get_db)):
    """Create a new component under a subsystem"""
    return crud.create_component(db, item)


@router.get("/", response_model=List[schemas.ComponentOut])
def list_components(subsystem_id: Optional[int] = None, db: Session = Depends(database.get_db)):
    """
    List all components.  
    Optional query param: `subsystem_id` to filter by subsystem.
    """
    return crud.list_components(db, subsystem_id=subsystem_id)


@router.get("/{component_id}", response_model=schemas.ComponentOut)
def get_component(component_id: int, db: Session = Depends(database.get_db)):
    """Get a component by ID"""
    c = crud.get_component(db, component_id)
    if not c:
        raise HTTPException(status_code=404, detail="Component not found")
    return c
