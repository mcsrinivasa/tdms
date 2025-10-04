"""Root API router for the TDMS platform."""
from fastapi import APIRouter

from . import acceleration, analytics, hierarchy, planning, reliability, templates, usage

api_router = APIRouter()

api_router.include_router(hierarchy.router)
api_router.include_router(planning.router)
api_router.include_router(templates.router)
api_router.include_router(acceleration.router)
api_router.include_router(usage.router)
api_router.include_router(reliability.router)
api_router.include_router(analytics.router)


@api_router.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Return simple health information."""

    return {"status": "ok"}
