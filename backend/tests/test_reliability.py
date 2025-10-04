"""Reliability service tests."""
from __future__ import annotations

from backend.app.core import reliability
from backend.app.core.exceptions import ValidationError
from backend.app.models.enums import ReliabilityModelType, UsageScopeType


def test_weibull_fit_produces_parameters(session):
    payload = {
        "scope_type": UsageScopeType.COMPONENT,
        "scope_id": "component-1",
        "model_type": ReliabilityModelType.WEIBULL,
        "observations": [
            {"time": 100.0, "observation_type": "failure"},
            {"time": 120.0, "observation_type": "failure"},
            {"time": 150.0, "observation_type": "failure"},
            {"time": 200.0, "observation_type": "failure"},
        ],
    }
    model, result = reliability.fit_model(session, payload)
    assert model.parameters["shape"] > 0
    assert result.b10 is not None
    assert result.reliability_curve["time"], "reliability curve should include time axis"


def test_weibull_fit_requires_failures(session):
    payload = {
        "scope_type": UsageScopeType.COMPONENT,
        "scope_id": "component-1",
        "model_type": ReliabilityModelType.WEIBULL,
        "observations": [
            {"time": 100.0, "observation_type": "censored"},
        ],
    }
    try:
        reliability.fit_model(session, payload)
    except ValidationError:
        pass
    else:
        raise AssertionError("Expected ValidationError when no failures provided")
