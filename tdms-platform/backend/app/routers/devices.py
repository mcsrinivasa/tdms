# backend/app/routers/devices.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List
from .. import crud, schemas, database

router = APIRouter(
    prefix="/devices",
    tags=["Devices"],
)

# ---------------------------
# Endpoints
# ---------------------------

@router.post("/", response_model=schemas.DeviceOut)
def create_device(item: schemas.DeviceCreate, db: Session = Depends(database.get_db)):
    """Register a new device (DUT)"""
    return crud.create_device(db, item)


@router.get("/", response_model=List[schemas.DeviceOut])
def list_devices(db: Session = Depends(database.get_db)):
    """List all registered devices"""
    return crud.list_devices(db)


@router.get("/{device_id}", response_model=schemas.DeviceOut)
def get_device(device_id: int, db: Session = Depends(database.get_db)):
    """Get a device by ID"""
    d = crud.get_device(db, device_id)
    if not d:
        raise HTTPException(status_code=404, detail="Device not found")
    return d
