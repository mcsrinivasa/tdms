"""API dependencies."""
from __future__ import annotations

from collections.abc import Generator

from fastapi import Depends

from backend.app.db import get_session


def get_db() -> Generator:
    with get_session() as session:
        yield session


def get_current_user() -> str:
    # Placeholder user identity for audit logging
    return "system"
