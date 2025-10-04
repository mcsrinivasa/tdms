"""Reliability modelling services."""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any, Iterable

import numpy as np
from scipy import stats
from scipy.optimize import minimize
from sqlalchemy import delete
from sqlalchemy.orm import Session

from backend.app.models import (
    ReliabilityModel,
    ReliabilityObservation,
    ReliabilityRbdEdge,
    ReliabilityRbdNode,
    ReliabilityResult,
    ReliabilitySimulation,
)
from backend.app.models.enums import ObservationType, ReliabilityModelType, SimulationKind
from backend.app.services import Repository

from .acceleration import compute as compute_acceleration
from .exceptions import NotFoundError, ValidationError
from .usage import sample_variable


model_repo = Repository(ReliabilityModel)
observation_repo = Repository(ReliabilityObservation)
result_repo = Repository(ReliabilityResult)
simulation_repo = Repository(ReliabilitySimulation)
rbd_node_repo = Repository(ReliabilityRbdNode)
rbd_edge_repo = Repository(ReliabilityRbdEdge)


@dataclass
class FitOutcome:
    parameters: dict[str, float]
    fit_quality: dict[str, float]
    reliability_curve: dict[str, list[float]]
    hazard_curve: dict[str, list[float]]
    b10: float | None
    b50: float | None
    mttf: float | None
    failure_rate: float | None


_TIME_POINTS = 50


def fit_model(session: Session, payload: dict[str, Any]) -> tuple[ReliabilityModel, ReliabilityResult]:
    observations = payload.pop("observations")
    model = model_repo.create(session, **payload)

    _store_observations(session, model, observations)

    failures = np.array([float(obs["time"]) for obs in observations if obs["observation_type"] == ObservationType.FAILURE.value])
    censoring = np.array([float(obs["time"]) for obs in observations if obs["observation_type"] != ObservationType.FAILURE.value])
    if failures.size == 0:
        raise ValidationError("At least one failure observation is required for model fitting")

    outcome = _fit_distribution(model.model_type, failures, censoring)

    model.parameters = outcome.parameters
    model.fit_quality = outcome.fit_quality

    result = result_repo.create(
        session,
        model_id=model.id,
        b10=outcome.b10,
        b50=outcome.b50,
        mttf=outcome.mttf,
        failure_rate=outcome.failure_rate,
        hazard_curve=outcome.hazard_curve,
        reliability_curve=outcome.reliability_curve,
    )

    return model, result


def _store_observations(session: Session, model: ReliabilityModel, observations: Iterable[dict[str, Any]]) -> None:
    session.execute(delete(ReliabilityObservation).where(ReliabilityObservation.model_id == model.id))
    for obs in observations:
        observation_repo.create(
            session,
            model_id=model.id,
            time=float(obs["time"]),
            observation_type=ObservationType(obs.get("observation_type", ObservationType.FAILURE)),
            details=obs.get("metadata"),
        )


def _fit_distribution(model_type: ReliabilityModelType, failures: np.ndarray, censoring: np.ndarray) -> FitOutcome:
    if model_type == ReliabilityModelType.WEIBULL:
        return _fit_weibull(failures, censoring)
    if model_type == ReliabilityModelType.LOGNORMAL:
        return _fit_lognormal(failures)
    if model_type == ReliabilityModelType.EXPONENTIAL:
        return _fit_exponential(failures)
    if model_type == ReliabilityModelType.NHPP:
        return _fit_nhpp(failures)
    if model_type == ReliabilityModelType.MIXED:
        return _fit_mixed(failures)
    raise ValidationError(f"Unsupported reliability model {model_type}")


def _compute_curves(times: np.ndarray, reliability_fn, hazard_fn) -> tuple[dict[str, list[float]], dict[str, list[float]]]:
    reliability_values = reliability_fn(times)
    hazard_values = hazard_fn(times)
    return {
        "time": times.tolist(),
        "reliability": reliability_values.tolist(),
    }, {
        "time": times.tolist(),
        "hazard": hazard_values.tolist(),
    }


def _fit_weibull(failures: np.ndarray, censoring: np.ndarray) -> FitOutcome:
    shape, loc, scale = stats.weibull_min.fit(failures, floc=0)
    beta = float(shape)
    eta = float(scale)

    def reliability(t: np.ndarray) -> np.ndarray:
        return np.exp(-(t / eta) ** beta)

    def hazard(t: np.ndarray) -> np.ndarray:
        return (beta / eta) * (t / eta) ** (beta - 1)

    times = np.linspace(0.01, np.percentile(failures, 99.5) * 1.5, _TIME_POINTS)
    reliability_curve, hazard_curve = _compute_curves(times, reliability, hazard)

    b10 = eta * (-math.log(0.9)) ** (1 / beta)
    b50 = eta * (-math.log(0.5)) ** (1 / beta)
    mttf = eta * math.gamma(1 + 1 / beta)
    failure_rate = 1 / mttf if mttf else None

    return FitOutcome(
        parameters={"shape": beta, "scale": eta},
        fit_quality={"rmse": float(np.sqrt(np.mean((reliability(failures) - np.exp(-(failures / eta) ** beta)) ** 2)))},
        reliability_curve=reliability_curve,
        hazard_curve=hazard_curve,
        b10=b10,
        b50=b50,
        mttf=mttf,
        failure_rate=failure_rate,
    )


def _fit_lognormal(failures: np.ndarray) -> FitOutcome:
    shape, loc, scale = stats.lognorm.fit(failures, floc=0)
    sigma = float(shape)
    mu = math.log(scale)

    def reliability(t: np.ndarray) -> np.ndarray:
        return 1 - stats.lognorm.cdf(t, s=sigma, scale=math.exp(mu))

    def hazard(t: np.ndarray) -> np.ndarray:
        pdf = stats.lognorm.pdf(t, s=sigma, scale=math.exp(mu))
        surv = reliability(t)
        with np.errstate(divide="ignore", invalid="ignore"):
            hz = np.where(surv > 0, pdf / surv, 0.0)
        return hz

    times = np.linspace(0.01, np.percentile(failures, 99.5) * 1.5, _TIME_POINTS)
    reliability_curve, hazard_curve = _compute_curves(times, reliability, hazard)

    b10 = math.exp(mu + sigma * stats.norm.ppf(0.9))
    b50 = math.exp(mu)
    mttf = math.exp(mu + 0.5 * sigma**2)
    failure_rate = 1 / mttf if mttf else None

    return FitOutcome(
        parameters={"mu": mu, "sigma": sigma},
        fit_quality={"loglikelihood": float(np.sum(np.log(stats.lognorm.pdf(failures, s=sigma, scale=math.exp(mu)) + 1e-12)))},
        reliability_curve=reliability_curve,
        hazard_curve=hazard_curve,
        b10=b10,
        b50=b50,
        mttf=mttf,
        failure_rate=failure_rate,
    )


def _fit_exponential(failures: np.ndarray) -> FitOutcome:
    rate = 1.0 / failures.mean()

    def reliability(t: np.ndarray) -> np.ndarray:
        return np.exp(-rate * t)

    def hazard(t: np.ndarray) -> np.ndarray:
        return np.full_like(t, rate)

    times = np.linspace(0.0, np.percentile(failures, 99.5) * 1.5, _TIME_POINTS)
    reliability_curve, hazard_curve = _compute_curves(times, reliability, hazard)

    b10 = -math.log(0.9) / rate
    b50 = math.log(2) / rate
    mttf = 1 / rate
    failure_rate = rate

    return FitOutcome(
        parameters={"rate": rate},
        fit_quality={"rmse": float(np.sqrt(np.mean((reliability(failures) - np.exp(-rate * failures)) ** 2)))},
        reliability_curve=reliability_curve,
        hazard_curve=hazard_curve,
        b10=b10,
        b50=b50,
        mttf=mttf,
        failure_rate=failure_rate,
    )


def _fit_nhpp(failures: np.ndarray) -> FitOutcome:
    # Assume power-law NHPP (Crow-AMSAA)
    times = np.sort(failures)
    n = np.arange(1, len(times) + 1)
    log_t = np.log(times)
    beta, log_lambda = np.polyfit(log_t, np.log(n), 1)
    lam = math.exp(log_lambda)

    def reliability(t: np.ndarray) -> np.ndarray:
        return np.exp(-lam * t**beta)

    def hazard(t: np.ndarray) -> np.ndarray:
        return lam * beta * t ** (beta - 1)

    grid = np.linspace(0.01, times[-1] * 1.5, _TIME_POINTS)
    reliability_curve, hazard_curve = _compute_curves(grid, reliability, hazard)

    b10 = (math.log(10) / lam) ** (1 / beta)
    b50 = (math.log(2) / lam) ** (1 / beta)
    mttf = math.gamma(1 + 1 / beta) / (lam ** (1 / beta))
    failure_rate = None

    return FitOutcome(
        parameters={"lambda": lam, "beta": beta},
        fit_quality={"r_squared": float(np.corrcoef(log_t, np.log(n))[0, 1] ** 2)},
        reliability_curve=reliability_curve,
        hazard_curve=hazard_curve,
        b10=b10,
        b50=b50,
        mttf=mttf,
        failure_rate=failure_rate,
    )


def _fit_mixed(failures: np.ndarray) -> FitOutcome:
    # Simple 2-component Weibull mixture via EM-like heuristic
    cut = int(len(failures) / 2)
    comp1 = failures[:cut]
    comp2 = failures[cut:]
    outcome1 = _fit_weibull(comp1, np.array([]))
    outcome2 = _fit_weibull(comp2, np.array([]))
    weight = len(comp1) / len(failures)

    def reliability(t: np.ndarray) -> np.ndarray:
        return weight * np.exp(-(t / outcome1.parameters["scale"]) ** outcome1.parameters["shape"]) + (1 - weight) * np.exp(-(t / outcome2.parameters["scale"]) ** outcome2.parameters["shape"])

    def hazard(t: np.ndarray) -> np.ndarray:
        pdf = weight * stats.weibull_min.pdf(t, outcome1.parameters["shape"], scale=outcome1.parameters["scale"]) + (1 - weight) * stats.weibull_min.pdf(t, outcome2.parameters["shape"], scale=outcome2.parameters["scale"])
        surv = reliability(t)
        with np.errstate(divide="ignore", invalid="ignore"):
            hz = np.where(surv > 0, pdf / surv, 0.0)
        return hz

    grid = np.linspace(0.01, np.percentile(failures, 99.5) * 1.5, _TIME_POINTS)
    reliability_curve, hazard_curve = _compute_curves(grid, reliability, hazard)

    return FitOutcome(
        parameters={
            "weight": weight,
            "component_1": outcome1.parameters,
            "component_2": outcome2.parameters,
        },
        fit_quality={"components": 2},
        reliability_curve=reliability_curve,
        hazard_curve=hazard_curve,
        b10=None,
        b50=None,
        mttf=None,
        failure_rate=None,
    )


def store_rbd(session: Session, model_id: str, nodes: list[dict], edges: list[dict]) -> None:
    model = model_repo.get(session, model_id)
    if not model:
        raise NotFoundError("Reliability Model", model_id)

    session.execute(delete(ReliabilityRbdEdge).where(ReliabilityRbdEdge.model_id == model_id))
    session.execute(delete(ReliabilityRbdNode).where(ReliabilityRbdNode.model_id == model_id))

    node_map: dict[str, ReliabilityRbdNode] = {}
    for node in nodes:
        node_obj = rbd_node_repo.create(session, model_id=model_id, **{k: v for k, v in node.items() if k != "id"})
        node_map[node["id"]] = node_obj

    for edge in edges:
        parent = node_map.get(edge["parent_id"])
        child = node_map.get(edge["child_id"])
        if not parent or not child:
            continue
        rbd_edge_repo.create(session, model_id=model_id, parent_id=parent.id, child_id=child.id)


def simulate(session: Session, model_id: str, trials: int, usage_profile: Any | None = None, overrides: dict | None = None) -> tuple[ReliabilitySimulation, ReliabilityResult | None]:
    model = model_repo.get(session, model_id)
    if not model:
        raise NotFoundError("Reliability Model", model_id)
    params = model.parameters or {}

    if model.model_type == ReliabilityModelType.WEIBULL:
        shape = params.get("shape")
        scale = params.get("scale")
        if not shape or not scale:
            raise ValidationError("Weibull parameters missing for simulation")
        samples = _simulate_weibull(float(shape), float(scale), trials)
    elif model.model_type == ReliabilityModelType.LOGNORMAL:
        mu = params.get("mu")
        sigma = params.get("sigma")
        if mu is None or sigma is None:
            raise ValidationError("Lognormal parameters missing for simulation")
        samples = np.random.lognormal(float(mu), float(sigma), trials)
    elif model.model_type == ReliabilityModelType.EXPONENTIAL:
        rate = params.get("rate")
        if rate is None:
            raise ValidationError("Exponential rate missing")
        samples = np.random.exponential(1.0 / float(rate), trials)
    else:
        samples = np.random.choice(list((model.fit_quality or {}).values()) or [1.0], size=trials)

    if overrides and "acceleration_model" in overrides:
        af, _ = compute_acceleration(overrides["acceleration_model"], overrides.get("parameters", {}))
        samples = samples / float(af)

    if usage_profile:
        for binding in usage_profile.bindings:
            variable_samples = sample_variable(binding.variable, trials)
            samples = samples * (variable_samples / np.mean(variable_samples))

    reliability_curve = {
        "time": np.linspace(samples.min(), samples.max(), _TIME_POINTS).tolist(),
        "reliability": [float((samples > t).mean()) for t in np.linspace(samples.min(), samples.max(), _TIME_POINTS)],
    }

    simulation = simulation_repo.create(
        session,
        model_id=model_id,
        simulation_kind=SimulationKind.MONTE_CARLO,
        trials=trials,
        configuration={"overrides": overrides or {}, "usage_profile": getattr(usage_profile, "id", None)},
        results={"samples": samples.tolist(), "reliability_curve": reliability_curve},
    )

    result = None
    if model.model_type == ReliabilityModelType.WEIBULL:
        b10 = float(np.percentile(samples, 10))
        b50 = float(np.percentile(samples, 50))
        mttf = float(samples.mean())
        failure_rate = 1 / mttf if mttf else None
        result = result_repo.create(
            session,
            model_id=model_id,
            b10=b10,
            b50=b50,
            mttf=mttf,
            failure_rate=failure_rate,
            hazard_curve=None,
            reliability_curve=reliability_curve,
        )
    return simulation, result


def _simulate_weibull(shape: float, scale: float, trials: int) -> np.ndarray:
    return scale * np.random.weibull(shape, trials)
