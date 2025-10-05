# backend/app/routers/usage.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, database, models

router = APIRouter(
    prefix="/usage",
    tags=["Usage Models"],
)

# ---------------------------
# Usage Models
# ---------------------------

@router.post("/", response_model=schemas.UsageModelOut)
def create_usage_model(item: schemas.UsageModelCreate, db: Session = Depends(database.get_db)):
    """Create a new usage model"""
    return crud.create_usage_model(db, item)


@router.get("/", response_model=List[schemas.UsageModelOut])
def list_usage_models(db: Session = Depends(database.get_db)):
    """List all usage models"""
    return crud.list_usage_models(db)


@router.get("/{model_id}", response_model=schemas.UsageModelOut)
def get_usage_model(model_id: int, db: Session = Depends(database.get_db)):
    """Get a single usage model by ID"""
    um = db.query(models.UsageModel).filter(models.UsageModel.id == model_id).first()
    if not um:
        raise HTTPException(status_code=404, detail="Usage model not found")
    return um


# ---------------------------
# Variables
# ---------------------------

@router.post("/variables/", response_model=schemas.UsageVariableOut)
def create_usage_variable(item: schemas.UsageVariableCreate, db: Session = Depends(database.get_db)):
    """Add a probabilistic variable (e.g. AmbientTemp ~ Normal(mu, sigma)) to a usage model"""
    return crud.create_usage_variable(db, item)


@router.get("/{model_id}/variables", response_model=List[schemas.UsageVariableOut])
def list_usage_variables(model_id: int, db: Session = Depends(database.get_db)):
    """List all variables for a usage model"""
    um = db.query(models.UsageModel).filter(models.UsageModel.id == model_id).first()
    if not um:
        raise HTTPException(status_code=404, detail="Usage model not found")
    return um.variables


# ---------------------------
# Empirical Distributions
# ---------------------------

@router.post("/empirical/", response_model=schemas.UsageEmpiricalOut)
def create_usage_empirical(item: schemas.UsageEmpiricalCreate, db: Session = Depends(database.get_db)):
    """Add an empirical dataset (list of values/weights) to a usage model"""
    return crud.create_usage_empirical(db, item)


@router.get("/{model_id}/empirical", response_model=List[schemas.UsageEmpiricalOut])
def list_usage_empirical(model_id: int, db: Session = Depends(database.get_db)):
    """List empirical datasets for a usage model"""
    um = db.query(models.UsageModel).filter(models.UsageModel.id == model_id).first()
    if not um:
        raise HTTPException(status_code=404, detail="Usage model not found")
    return um.empirical_sets
