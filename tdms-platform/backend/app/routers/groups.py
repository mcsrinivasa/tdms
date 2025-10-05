# backend/app/routers/groups.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, database, models

router = APIRouter(
    prefix="/groups",
    tags=["Groups"],
)


# Dependency
def get_db():
    db = next(database.get_db())
    try:
        yield db
    finally:
        db.close()


# ---------------------------
# Endpoints
# ---------------------------
@router.post("/", response_model=schemas.GroupOut)
def create_group(item: schemas.GroupCreate, db: Session = Depends(database.get_db)):
    """Create a new group"""
    return crud.create_group(db, item)


@router.get("/", response_model=List[schemas.GroupOut])
def list_groups(db: Session = Depends(database.get_db)):
    """List all groups"""
    return crud.list_groups(db)


@router.get("/{group_id}", response_model=schemas.GroupOut)
def get_group(group_id: int, db: Session = Depends(database.get_db)):
    """Get a group by ID"""
    g = crud.get_group(db, group_id)
    if not g:
        raise HTTPException(status_code=404, detail="Group not found")
    return g
