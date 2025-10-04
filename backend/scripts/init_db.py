"""Utility script to initialise the local database."""
from __future__ import annotations

from backend.app.db import Base, engine


def init_database() -> None:
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    init_database()
