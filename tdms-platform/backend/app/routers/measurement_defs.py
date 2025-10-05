# backend/app/routers/measurement_defs.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, database

router = APIRouter(
    prefix="/measurement-defs",
    tags=["Measurement Definitions"],
)

# ---------------------------
# Endpoints
# ---------------------------

@router.post("/", response_model=schemas.MeasurementDefOut)
def create_measurement_def(item: schemas.MeasurementDefCreate, db: Session = Depends(database.get_db)):
    """Create a new measurement definition"""
    return crud.create_measurement_def(db, item)


@router.get("/", response_model=List[schemas.MeasurementDefOut])
def list_measurement_defs(db: Session = Depends(database.get_db)):
    """List all measurement definitions"""
    return crud.list_measurement_defs(db)


@router.get("/{measurement_id}", response_model=schemas.MeasurementDefOut)
def get_measurement_def(measurement_id: int, db: Session = Depends(database.get_db)):
    """Get a measurement definition by ID"""
    defs = db.query(models.MeasurementDef).filter(models.MeasurementDef.id == measurement_id).first()
    if not defs:
        raise HTTPException(status_code=404, detail="Measurement definition not found")
    return defs
