# backend/app/main.py
import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models, database

# Routers
from .routers import (
    groups,
    programs,
    subsystems,
    components,
    phases,
    testplans,
    devices,
    allocations,
    measurement_defs,
    templates,
    ingest,
    accel,
    usage,
    reliability,
)

# =====================================================
# App Init
# =====================================================

app = FastAPI(
    title="Test Data Management & Reliability Analysis Platform",
    description="Backend API for managing test hierarchy, devices, templates, ingestion, "
                "Accel models, usage models, and reliability analysis",
    version="0.1.0",
)

# =====================================================
# Middleware (CORS for frontend)
# =====================================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # adjust to restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =====================================================
# Database Init
# =====================================================

@app.on_event("startup")
def startup_event():
    models.Base.metadata.create_all(bind=database.engine)

# =====================================================
# Routers
# =====================================================

app.include_router(groups.router)
app.include_router(programs.router)
app.include_router(subsystems.router)
app.include_router(components.router)
app.include_router(phases.router)
app.include_router(testplans.router)
app.include_router(devices.router)
app.include_router(allocations.router)
app.include_router(measurement_defs.router)
app.include_router(templates.router)
app.include_router(ingest.router)
app.include_router(accel.router)
app.include_router(usage.router)
app.include_router(reliability.router)

# =====================================================
# Root Endpoint
# =====================================================

@app.get("/")
def root():
    return {"message": "TDMS Reliability Platform API is running"}


# =====================================================
# Entry Point (for `python -m app.main`)
# =====================================================

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
