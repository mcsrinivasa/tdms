"""Tests for acceleration calculations."""
from __future__ import annotations

import math

from backend.app.core import acceleration
from backend.app.models.enums import AccelerationModelType


def test_arrhenius_matches_formula():
    params = {
        "activation_energy_eV": 0.7,
        "temp_stress_K": 358.0,
        "temp_use_K": 298.0,
    }
    af, _ = acceleration.compute(AccelerationModelType.ARRHENIUS, params)
    expected = math.exp((params["activation_energy_eV"] / acceleration.BOLTZMANN_EV) * (1.0 / params["temp_use_K"] - 1.0 / params["temp_stress_K"]))
    assert math.isclose(af, expected, rel_tol=1e-6)


def test_custom_formula():
    params = {"formula": "a * b", "a": 2, "b": 5}
    af, details = acceleration.compute(AccelerationModelType.CUSTOM, params)
    assert af == 10
    assert details["variables"]["a"] == 2
