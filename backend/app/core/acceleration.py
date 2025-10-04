"""Acceleration computations and persistence."""
from __future__ import annotations

import ast
import math
from typing import Any

from sqlalchemy.orm import Session

from backend.app.models import AccelerationConfig, AccelerationOverride, AccelerationParameter
from backend.app.models.enums import AccelerationModelType
from backend.app.services import Repository

from .exceptions import NotFoundError, ValidationError


config_repo = Repository(AccelerationConfig)
parameter_repo = Repository(AccelerationParameter)
override_repo = Repository(AccelerationOverride)

BOLTZMANN_EV = 8.617333262145e-5  # eV/K


def create_config(session: Session, data: dict) -> AccelerationConfig:
    parameters = data.pop("parameters", [])
    config = config_repo.create(session, **data)
    for param in parameters:
        parameter_repo.create(session, config_id=config.id, **param)
    return config


def add_override(session: Session, data: dict) -> AccelerationOverride:
    config = config_repo.get(session, data["config_id"])
    if not config:
        raise NotFoundError("Acceleration Config", data["config_id"])
    return override_repo.create(session, **data)


def list_models() -> list[str]:
    return [model.value for model in AccelerationModelType]


def compute(model_type: AccelerationModelType, parameters: dict[str, float]) -> tuple[float, dict[str, Any]]:
    if model_type == AccelerationModelType.ARRHENIUS:
        return _arrhenius(parameters)
    if model_type == AccelerationModelType.EYRING:
        return _eyring(parameters)
    if model_type == AccelerationModelType.INVERSE_POWER:
        return _inverse_power(parameters)
    if model_type == AccelerationModelType.COFFIN_MANSON:
        return _coffin_manson(parameters)
    if model_type == AccelerationModelType.CUSTOM:
        return _custom_formula(parameters)
    raise ValidationError(f"Unsupported acceleration model {model_type}")


def compute_for_request(model_type: AccelerationModelType, payload: list[dict[str, Any]]) -> tuple[float, dict[str, Any]]:
    params: dict[str, Any] = {}
    for param in payload:
        name = param["name"]
        value = param.get("value")
        if name == "formula":
            params[name] = value
        else:
            try:
                params[name] = float(value)
            except (TypeError, ValueError) as exc:
                raise ValidationError(f"Parameter {name} must be numeric") from exc
    return compute(model_type, params)



def _arrhenius(params: dict[str, float]) -> tuple[float, dict[str, Any]]:
    try:
        ea = params["activation_energy_eV"]
        t_stress = params["temp_stress_K"]
        t_use = params.get("temp_use_K")
        if t_use is None:
            raise KeyError("temp_use_K")
    except KeyError as exc:
        raise ValidationError(f"Missing Arrhenius parameter: {exc.args[0]}") from exc

    exponent = (ea / BOLTZMANN_EV) * (1.0 / t_use - 1.0 / t_stress)
    af = math.exp(exponent)
    return af, {"exponent": exponent}


def _eyring(params: dict[str, float]) -> tuple[float, dict[str, Any]]:
    try:
        ea = params["activation_energy_eV"]
        c = params.get("c_constant", 1.0)
        t_stress = params["temp_stress_K"]
        t_use = params["temp_use_K"]
    except KeyError as exc:
        raise ValidationError(f"Missing Eyring parameter: {exc.args[0]}") from exc
    exponent = (ea / BOLTZMANN_EV) * (1.0 / t_use - 1.0 / t_stress)
    af = math.exp(exponent) * (t_stress / t_use) ** c
    return af, {"exponent": exponent, "ratio_term": (t_stress / t_use) ** c}


def _inverse_power(params: dict[str, float]) -> tuple[float, dict[str, Any]]:
    try:
        stress_stress = params["stress_stress"]
        stress_use = params["stress_use"]
        n = params["exponent"]
    except KeyError as exc:
        raise ValidationError(f"Missing Inverse Power parameter: {exc.args[0]}") from exc
    af = (stress_stress / stress_use) ** n
    return af, {"stress_ratio": stress_stress / stress_use}


def _coffin_manson(params: dict[str, float]) -> tuple[float, dict[str, Any]]:
    try:
        strain_stress = params["strain_stress"]
        strain_use = params["strain_use"]
        c = params["exponent"]
    except KeyError as exc:
        raise ValidationError(f"Missing Coffin-Manson parameter: {exc.args[0]}") from exc
    af = (strain_stress / strain_use) ** c
    return af, {"strain_ratio": strain_stress / strain_use}


_ALLOWED_NODES = {ast.Expression, ast.BinOp, ast.Add, ast.Sub, ast.Mult, ast.Div, ast.Pow, ast.Constant, ast.Load, ast.UnaryOp, ast.USub, ast.Name, ast.Call, ast.Mod}
_ALLOWED_FUNCS = {name: getattr(math, name) for name in dir(math) if not name.startswith("_")}


def _custom_formula(params: dict[str, float]) -> tuple[float, dict[str, Any]]:
    formula = params.get("formula")
    if not isinstance(formula, str):
        raise ValidationError("Custom formula requires 'formula' string and parameter variables")
    variables = {k: v for k, v in params.items() if k not in {"formula"}}

    try:
        tree = ast.parse(formula, mode="eval")
    except SyntaxError as exc:
        raise ValidationError(f"Invalid custom formula: {exc}") from exc

    for node in ast.walk(tree):
        if type(node) not in _ALLOWED_NODES:
            raise ValidationError(f"Unsupported expression component: {type(node).__name__}")
        if isinstance(node, ast.Call):
            if not isinstance(node.func, ast.Name) or node.func.id not in _ALLOWED_FUNCS:
                raise ValidationError("Only math.* functions allowed in custom formulas")

    compiled = compile(tree, filename="<formula>", mode="eval")
    value = eval(compiled, {"__builtins__": {}}, {**_ALLOWED_FUNCS, **variables})  # noqa: S307
    if not isinstance(value, (int, float)):
        raise ValidationError("Custom formula did not evaluate to a numeric result")
    return float(value), {"variables": variables}
