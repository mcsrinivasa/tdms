"""Plugin discovery helpers."""
from __future__ import annotations

import importlib
import json
from pathlib import Path
from typing import Any

import yaml
from fastapi import FastAPI
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.models import PluginRegistry
from backend.app.services import Repository

settings = get_settings()
plugin_repo = Repository(PluginRegistry)


class PluginLoadError(Exception):
    pass


def discover_plugins() -> list[dict[str, Any]]:
    plugins: list[dict[str, Any]] = []
    if not settings.enable_plugins:
        return plugins

    for manifest_path in settings.plugin_dir.rglob("manifest.*"):
        meta = _load_manifest(manifest_path)
        if meta:
            plugins.append(meta)
    return plugins


def register_discovered_plugins(app: FastAPI, session: Session | None = None) -> None:
    if not settings.enable_plugins:
        return

    for manifest in discover_plugins():
        module_path = manifest.get("backend_module")
        if not module_path:
            continue
        try:
            module = importlib.import_module(module_path)
        except ImportError as exc:
            raise PluginLoadError(f"Unable to import plugin module {module_path}: {exc}") from exc
        if hasattr(module, "register_backend_plugin"):
            module.register_backend_plugin(app)
        if session is not None:
            plugin_repo.create(
                session,
                name=manifest.get("name", module_path),
                module_path=module_path,
                version=manifest.get("version", "0.0.0"),
                manifest=manifest,
                description=manifest.get("description"),
            )


def _load_manifest(path: Path) -> dict[str, Any] | None:
    try:
        if path.suffix in {".json"}:
            return json.loads(path.read_text())
        if path.suffix in {".yml", ".yaml"}:
            return yaml.safe_load(path.read_text())
    except Exception as exc:  # pragma: no cover - manifest parsing errors logged
        print(f"Failed to load plugin manifest {path}: {exc}")
    return None
