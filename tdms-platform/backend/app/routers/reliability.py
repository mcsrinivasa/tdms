# backend/app/routers/reliability.py
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List, Dict, Any
import numpy as np
from scipy.stats import weibull_min, lognorm, expon
from .. import crud, schemas, database, models

router = APIRouter(
    prefix="/reliability",
    tags=["Reliability"],
)

# ---------------------------
# Helpers for reliability distributions
# ---------------------------

def fit_weibull(data: List[float]) -> Dict[str, Any]:
    c, loc, scale = weibull_min.fit(data, floc=0)
    return {"dist": "Weibull", "beta": c, "eta": scale}


def fit_lognormal(data: List[float]) -> Dict[str, Any]:
    sigma, loc, scale = lognorm.fit(data, floc=0)
    mu = np.log(scale)
    return {"dist": "Lognormal", "mu": mu, "sigma": sigma}


def fit_exponential(data: List[float]) -> Dict[str, Any]:
    loc, scale = expon.fit(data, floc=0)
    return {"dist": "Exponential", "lambda": 1.0 / scale}


DIST_FITTERS = {
    "weibull": fit_weibull,
    "lognormal": fit_lognormal,
    "exponential": fit_exponential,
}

# ---------------------------
# Reliability Fits
# ---------------------------

@router.post("/fit")
def perform_fit(scope: schemas.OwnerType, scope_id: int, dist: str, data: List[float], db: Session = Depends(database.get_db)):
    """
    Fit reliability distribution to lifetime data.
    Stores result in reliability_fits table.
    """
    dist = dist.lower()
    if dist not in DIST_FITTERS:
        raise HTTPException(status_code=400, detail=f"Distribution {dist} not supported")
    if len(data) < 3:
        raise HTTPException(status_code=400, detail="Need at least 3 samples for fitting")

    result = DIST_FITTERS[dist](data)
    rf = schemas.ReliabilityFitCreate(
        scope=scope,
        scope_id=scope_id,
        dist=result["dist"],
        params=result,
        data_ref="inline",
    )
    return crud.create_reliability_fit(db, rf)


@router.get("/fits", response_model=List[schemas.ReliabilityFitOut])
def list_fits(scope: str = None, scope_id: int = None, db: Session = Depends(database.get_db)):
    """List reliability fits"""
    return crud.list_reliability_fits(db, scope=scope, scope_id=scope_id)


# ---------------------------
# Reliability Block Diagram (RBD)
# ---------------------------

def evaluate_node(node: models.RBDNode, db: Session, mission_time: float) -> float:
    """Recursively evaluate RBD node reliability at mission_time"""
    # Leaf node: use its reliability fit
    if node.kind == "leaf":
        if not node.reliability_fit_id:
            raise HTTPException(status_code=400, detail=f"Leaf node {node.id} missing reliability fit")
        fit = db.query(models.ReliabilityFit).filter(models.ReliabilityFit.id == node.reliability_fit_id).first()
        if not fit:
            raise HTTPException(status_code=404, detail=f"Reliability fit {node.reliability_fit_id} not found")

        if fit.dist.lower() == "weibull":
            beta = fit.params["beta"]
            eta = fit.params["eta"]
            R = np.exp(-((mission_time / eta) ** beta))
        elif fit.dist.lower() == "lognormal":
            mu = fit.params["mu"]
            sigma = fit.params["sigma"]
            # Reliability = 1 - CDF
            R = 1 - lognorm.cdf(mission_time, sigma, scale=np.exp(mu))
        elif fit.dist.lower() == "exponential":
            lam = fit.params["lambda"]
            R = np.exp(-lam * mission_time)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported distribution {fit.dist}")
        return float(R)

    # Composite node
    children_links = db.query(models.RBDLink).filter(models.RBDLink.parent_id == node.id).all()
    children = [db.query(models.RBDNode).filter(models.RBDNode.id == l.child_id).first() for l in children_links]
    child_R = [evaluate_node(ch, db, mission_time) for ch in children]

    if node.kind == "series":
        return float(np.prod(child_R))
    elif node.kind == "parallel":
        return float(1 - np.prod([1 - r for r in child_R]))
    elif node.kind == "kofn":
        if node.k is None or node.k > len(child_R):
            raise HTTPException(status_code=400, detail=f"Invalid k-of-n parameters at node {node.id}")
        # Approximate using binomial reliability
        sorted_R = sorted(child_R, reverse=True)
        return float(np.prod(sorted_R[: node.k]))
    else:
        raise HTTPException(status_code=400, detail=f"Unsupported node kind {node.kind}")


@router.post("/rbd/nodes/", response_model=schemas.RBDNodeOut)
def create_rbd_node(item: schemas.RBDNodeCreate, db: Session = Depends(database.get_db)):
    """Create an RBD node"""
    return crud.create_rbd_node(db, item)


@router.post("/rbd/links/", response_model=schemas.RBDLinkOut)
def create_rbd_link(item: schemas.RBDLinkCreate, db: Session = Depends(database.get_db)):
    """Create a parent-child link between RBD nodes"""
    return crud.create_rbd_link(db, item)


@router.get("/rbd/evaluate/{root_id}")
def evaluate_rbd(root_id: int, mission_time: float, db: Session = Depends(database.get_db)):
    """
    Evaluate system reliability at mission_time starting from root node
    """
    root = db.query(models.RBDNode).filter(models.RBDNode.id == root_id).first()
    if not root:
        raise HTTPException(status_code=404, detail="RBD root node not found")

    R = evaluate_node(root, db, mission_time)
    return {"root": root_id, "mission_time": mission_time, "reliability": R}
