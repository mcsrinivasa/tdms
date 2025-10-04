"""FastAPI application entrypoint."""
from __future__ import annotations

import asyncio

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api import api_router
from .config import get_settings
from .core.plugins import register_discovered_plugins
from .db import Base, SessionLocal, engine

settings = get_settings()


def create_app() -> FastAPI:
    """Application factory used by tests and ASGI server."""

    app = FastAPI(title=settings.app_name, version="0.1.0", openapi_url=f"{settings.api_prefix}/openapi.json", docs_url=f"{settings.api_prefix}/docs", redoc_url=f"{settings.api_prefix}/redoc")
    app.include_router(api_router, prefix=settings.api_prefix)

    # Serve frontend statically from / (index.html)
    app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
    # Also serve vendor under /app/vendor to satisfy relative imports from modules under /app
    app.mount("/app/vendor", StaticFiles(directory="frontend/vendor", html=False), name="vendor_compat")

    # CORS
    if settings.enable_cors:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.allowed_origins or ["*"],
            allow_methods=["*"],
            allow_headers=["*"],
            allow_credentials=False,
        )

    @app.on_event("startup")
    async def on_startup() -> None:  # pragma: no cover - exercised via runtime
        await asyncio.to_thread(Base.metadata.create_all, bind=engine)

        def _register_plugins() -> None:
            with SessionLocal() as session:
                register_discovered_plugins(app, session)

        await asyncio.to_thread(_register_plugins)

    return app


app = create_app()

