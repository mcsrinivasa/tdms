# backend/app/routers/templates.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, database, models

router = APIRouter(
    prefix="/templates",
    tags=["Templates"],
)

# ---------------------------
# Endpoints
# ---------------------------

@router.post("/", response_model=schemas.TemplateOut)
def create_template(item: schemas.TemplateCreate, db: Session = Depends(database.get_db)):
    """Create a new test template"""
    return crud.create_template(db, item)


@router.get("/", response_model=List[schemas.TemplateOut])
def list_templates(db: Session = Depends(database.get_db)):
    """List all templates"""
    return crud.list_templates(db)


@router.get("/{template_id}", response_model=schemas.TemplateOut)
def get_template(template_id: int, db: Session = Depends(database.get_db)):
    """Get a template by ID"""
    t = crud.get_template(db, template_id)
    if not t:
        raise HTTPException(status_code=404, detail="Template not found")
    return t
