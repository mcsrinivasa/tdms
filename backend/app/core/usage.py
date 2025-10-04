"""Usage model services."""
from __future__ import annotations

import numpy as np
from numpy.random import Generator, default_rng
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload


from backend.app.models import (
    UsageBinding,
    UsageEmpiricalSample,
    UsageModel,
    UsageProfile,
    UsageVariable,
)
from backend.app.models.enums import DistributionType, UsageVariableKind
from backend.app.services import Repository

from .exceptions import NotFoundError, ValidationError


model_repo = Repository(UsageModel)
variable_repo = Repository(UsageVariable)
sample_repo = Repository(UsageEmpiricalSample)
profile_repo = Repository(UsageProfile)
binding_repo = Repository(UsageBinding)

_rng: Generator | None = None


def _rng_instance() -> Generator:
    global _rng
    if _rng is None:
        _rng = default_rng()
    return _rng


def create_model(session: Session, data: dict) -> UsageModel:
    return model_repo.create(session, **data)


def add_variable(session: Session, data: dict) -> UsageVariable:
    return variable_repo.create(session, **data)


def add_empirical_sample(session: Session, data: dict) -> UsageEmpiricalSample:
    variable = variable_repo.get(session, data["variable_id"])
    if not variable:
        raise NotFoundError("Usage Variable", data["variable_id"])
    _validate_probability(float(data["probability"]))
    return sample_repo.create(session, **data)


def create_profile(session: Session, data: dict) -> UsageProfile:
    return profile_repo.create(session, **data)



def list_models(session: Session) -> list[UsageModel]:
    stmt = select(UsageModel)
    return session.scalars(stmt).all()


def get_model_detail(session: Session, model_id: str) -> UsageModel:
    stmt = (
        select(UsageModel)
        .where(UsageModel.id == model_id)
        .options(
            selectinload(UsageModel.variables).selectinload(UsageVariable.empirical_samples),
            selectinload(UsageModel.profiles)
        )
    )
    model = session.execute(stmt).scalar_one_or_none()
    if not model:
        raise NotFoundError("Usage Model", model_id)
    return model


def list_profiles(session: Session) -> list[UsageProfile]:
    return list(profile_repo.list(session))

def add_binding(session: Session, data: dict) -> UsageBinding:
    profile = profile_repo.get(session, data["profile_id"])
    if not profile:
        raise NotFoundError("Usage Profile", data["profile_id"])
    variable = variable_repo.get(session, data["variable_id"])
    if not variable:
        raise NotFoundError("Usage Variable", data["variable_id"])
    return binding_repo.create(session, **data)


def sample_variable(variable: UsageVariable, size: int) -> np.ndarray:
    rng = _rng_instance()
    if variable.kind == UsageVariableKind.PARAMETRIC:
        return _sample_parametric(variable, size, rng)
    return _sample_empirical(variable, size, rng)


def _sample_parametric(variable: UsageVariable, size: int, rng: Generator) -> np.ndarray:
    params = variable.parameters or {}
    if variable.distribution == DistributionType.NORMAL:
        mean = float(params.get("mean", 0))
        std = float(params.get("std", 1))
        return rng.normal(mean, std, size)
    if variable.distribution == DistributionType.LOGNORMAL:
        mean = float(params.get("mean", 0))
        sigma = float(params.get("sigma", 1))
        return rng.lognormal(mean, sigma, size)
    if variable.distribution == DistributionType.GAMMA:
        shape = float(params.get("shape", 1))
        scale = float(params.get("scale", 1))
        return rng.gamma(shape, scale, size)
    if variable.distribution == DistributionType.WEIBULL:
        shape = float(params.get("shape", 1))
        scale = float(params.get("scale", 1))
        return scale * rng.weibull(shape, size)
    if variable.distribution == DistributionType.EXPONENTIAL:
        rate = float(params.get("rate", 1))
        return rng.exponential(1.0 / rate, size)
    raise ValidationError(f"Unsupported distribution {variable.distribution}")


def _sample_empirical(variable: UsageVariable, size: int, rng: Generator) -> np.ndarray:
    samples = variable.empirical_samples
    if not samples:
        raise ValidationError("Empirical variable requires sample definitions")
    values = np.array([float(sample.value) for sample in samples], dtype=float)
    probabilities = np.array([float(sample.probability) for sample in samples], dtype=float)
    _validate_probability(probabilities.sum(), allow_sum=True)
    probabilities = probabilities / probabilities.sum()
    indices = rng.choice(len(values), size=size, p=probabilities)
    return values[indices]


def _validate_probability(value: float, allow_sum: bool = False) -> None:
    if allow_sum:
        if not np.isclose(value, 1.0, atol=1e-3):
            raise ValidationError("Empirical probabilities must sum to 1.0")
    else:
        if not 0 <= value <= 1:
            raise ValidationError("Probability must be between 0 and 1")


