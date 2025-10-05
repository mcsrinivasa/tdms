# backend/app/routers/accel.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import numpy as np
from .. import crud, schemas, database, models

router = APIRouter(
    prefix="/accel",
    tags=["Accel Models"],
)

# ---------------------------
# Core Model Calculations
# ---------------------------
def arrhenius(params: Dict[str, Any]) -> float:
    """AF = exp(Ea/k * (1/Tuse - 1/Tstress))"""
    k = 8.617e-5  # eV/K
    Ea = params.get("Ea", 0.7)        # Activation energy (eV)
    Tuse = params.get("Tuse", 298)    # Kelvin
    Tstress = params.get("Tstress", 358)
    return float(np.exp(Ea / k * (1.0 / Tuse - 1.0 / Tstress)))


def eyring(params: Dict[str, Any]) -> float:
    """
    Eyring Model: AF = (Tuse/Tstress) * exp(Ea/k * (1/Tuse - 1/Tstress))
    Sometimes includes voltage/humidity stress terms as well.
    """
    k = 8.617e-5
    Ea = params.get("Ea", 0.7)
    Tuse = params.get("Tuse", 298)
    Tstress = params.get("Tstress", 358)
    return float((Tuse / Tstress) * np.exp(Ea / k * (1.0 / Tuse - 1.0 / Tstress)))


def coffin_manson(params: Dict[str, Any]) -> float:
    """
    Coffin-Manson Model for thermal cycling:
    AF = (ΔTstress / ΔTuse)^n
    """
    deltaT_use = params.get("deltaT_use", 20)
    deltaT_stress = params.get("deltaT_stress", 80)
    n = params.get("n", 2.0)
    return float((deltaT_stress / deltaT_use) ** n)


def peck(params: Dict[str, Any]) -> float:
    """
    Peck's model (humidity + temperature Accel):
    AF = (RHstress / RHuse)^n * exp(Ea/k * (1/Tuse - 1/Tstress))
    """
    k = 8.617e-5
    Ea = params.get("Ea", 0.9)
    Tuse = params.get("Tuse", 298)
    Tstress = params.get("Tstress", 358)
    RHuse = params.get("RHuse", 50)
    RHstress = params.get("RHstress", 85)
    n = params.get("n", 2.0)
    return float((RHstress / RHuse) ** n * np.exp(Ea / k * (1.0 / Tuse - 1.0 / Tstress)))


# Dispatcher
MODEL_MAP = {
    "arrhenius": arrhenius,
    "eyring": eyring,
    "coffin-manson": coffin_manson,
    "peck": peck,
}

# ---------------------------
# Endpoints
# ---------------------------

@router.post("/compute")
def compute_af(model: schemas.AccelModel):
    """
    Compute Accel factor given a model name and parameters.
    Example payload:
    {
      "model": "arrhenius",
      "params": { "Ea": 0.7, "Tuse": 298, "Tstress": 358 }
    }
    """
    fn = MODEL_MAP.get(model.model.lower())
    if not fn:
        raise HTTPException(status_code=400, detail=f"Model '{model.model}' not implemented")
    af = fn(model.params)
    return {"model": model.model, "AF": af}


@router.post("/bindings/", response_model=schemas.AccelBindingOut)
def create_accel_binding(item: schemas.AccelBindingScope, db: Session = Depends(database.get_db)):
    """
    Create a binding between an Accel model and a scope (measurement/testplan/phase).
    """
    return crud.create_accel_binding(db, item)


@router.get("/bindings/", response_model=List[schemas.AccelBindingOut])
def list_accel_bindings(scope: str = None, scope_id: int = None, db: Session = Depends(database.get_db)):
    """
    List Accel bindings.  
    Optional query params: scope, scope_id
    """
    return crud.list_accel_bindings(db, scope=scope, scope_id=scope_id)
