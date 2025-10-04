"""Generic repository utilities for SQLAlchemy."""
from __future__ import annotations

from typing import Any, Generic, Iterable, Sequence, TypeVar

from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

ModelT = TypeVar("ModelT")


class Repository(Generic[ModelT]):
    """Simple repository implementing CRUD helpers."""

    model: type[ModelT]

    def __init__(self, model: type[ModelT]):
        self.model = model

    def get(self, session: Session, model_id: Any) -> ModelT | None:
        stmt = select(self.model).where(self.model.id == model_id)  # type: ignore[attr-defined]
        result = session.execute(stmt)
        return result.scalar_one_or_none()

    def list(self, session: Session, *filters: Any) -> Sequence[ModelT]:
        stmt = select(self.model)
        if filters:
            for condition in filters:
                stmt = stmt.where(condition)
        result = session.execute(stmt)
        return result.scalars().all()

    def create(self, session: Session, **data: Any) -> ModelT:
        instance = self.model(**data)
        session.add(instance)  # type: ignore[arg-type]
        session.flush()
        return instance

    def bulk_create(self, session: Session, rows: Iterable[dict[str, Any]]) -> list[ModelT]:
        instances = [self.model(**row) for row in rows]
        session.add_all(instances)  # type: ignore[arg-type]
        session.flush()
        return instances

    def update(self, session: Session, model_id: Any, **data: Any) -> ModelT | None:
        stmt = (
            update(self.model)
            .where(self.model.id == model_id)  # type: ignore[attr-defined]
            .values(**data)
            .returning(self.model)
        )
        result = session.execute(stmt)
        session.flush()
        return result.scalar_one_or_none()

    def delete(self, session: Session, model_id: Any) -> None:
        stmt = delete(self.model).where(self.model.id == model_id)  # type: ignore[attr-defined]
        session.execute(stmt)

    def exists(self, session: Session, field: Any, value: Any) -> bool:
        stmt = select(field).where(field == value).limit(1)
        result = session.execute(stmt)
        return result.scalar_one_or_none() is not None
