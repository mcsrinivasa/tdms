"""Analytics query execution and plotting."""
from __future__ import annotations

from datetime import datetime
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.config import get_settings
from backend.app.models import AnalyticsQuery, MeasurementRecord, PlotArtifact
from backend.app.services import Repository

from .exceptions import ValidationError


settings = get_settings()
query_repo = Repository(AnalyticsQuery)
plot_repo = Repository(PlotArtifact)

SUPPORTED_METRICS = {"count", "mean", "std", "min", "max"}
SUPPORTED_VISUALS = {"histogram", "box", "time_series"}


def create_query(session: Session, data: dict[str, Any]) -> AnalyticsQuery:
    return query_repo.create(session, **data)


def update_query(session: Session, query_id: str, data: dict[str, Any]) -> AnalyticsQuery | None:
    return query_repo.update(session, query_id, **data)


def execute_analytics(session: Session, definition: dict[str, Any]) -> tuple[list[dict[str, Any]], dict[str, Any], list[PlotArtifact]]:
    metrics = definition.get("metrics", ["count", "mean", "std"])
    if not set(metrics).issubset(SUPPORTED_METRICS):
        raise ValidationError("Unsupported metric requested")

    filters = definition.get("filters", {})

    query = select(MeasurementRecord)
    if filters.get("test_plan_id"):
        query = query.where(MeasurementRecord.test_plan_id == filters["test_plan_id"])
    if filters.get("measurement_definition_id"):
        query = query.where(MeasurementRecord.measurement_definition_id == filters["measurement_definition_id"])

    rows = session.execute(query).scalars().all()
    if not rows:
        return [], {metric: None for metric in metrics}, []

    values = np.array([float(row.value) for row in rows], dtype=float)
    metrics_result = _calculate_metrics(values, metrics)

    artifacts: list[PlotArtifact] = []
    for viz in definition.get("visualizations", []):
        viz_type = viz.get("type")
        if viz_type not in SUPPORTED_VISUALS:
            continue
        artifact_path = _create_plot(viz_type, values, rows)
        if artifact_path:
            artifact = plot_repo.create(
                session,
                query_id=definition.get("query_id"),
                produced_at=datetime.utcnow(),
                plot_type=viz_type,
                file_path=str(artifact_path),
                format=Path(artifact_path).suffix.lstrip("."),
                details={"metric_summary": metrics_result},
            )
            artifacts.append(artifact)

    data_rows = [
        {
            "measurement_record_id": row.id,
            "test_plan_id": row.test_plan_id,
            "measurement_definition_id": row.measurement_definition_id,
            "value": float(row.value),
            "measured_at": row.measured_at.isoformat(),
            "anomaly": row.anomaly_flag,
        }
        for row in rows
    ]
    return data_rows, metrics_result, artifacts


def _calculate_metrics(values: np.ndarray, metrics: list[str]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    if "count" in metrics:
        result["count"] = int(values.size)
    if "mean" in metrics:
        result["mean"] = float(values.mean())
    if "std" in metrics:
        result["std"] = float(values.std(ddof=1)) if values.size > 1 else 0.0
    if "min" in metrics:
        result["min"] = float(values.min())
    if "max" in metrics:
        result["max"] = float(values.max())
    return result


def _create_plot(viz_type: str, values: np.ndarray, rows: list[MeasurementRecord]) -> str | None:
    plot_dir = settings.plot_dir
    plot_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y%m%d%H%M%S%f")

    if viz_type == "histogram":
        fig, ax = plt.subplots()
        ax.hist(values, bins="auto", color="#1f77b4")
        ax.set_title("Value Histogram")
        ax.set_xlabel("Value")
        ax.set_ylabel("Frequency")
    elif viz_type == "box":
        fig, ax = plt.subplots()
        ax.boxplot(values, vert=True)
        ax.set_title("Value Box Plot")
        ax.set_ylabel("Value")
    elif viz_type == "time_series":
        fig, ax = plt.subplots()
        times = [row.measured_at for row in rows]
        sorted_pairs = sorted(zip(times, values), key=lambda item: item[0])
        if not sorted_pairs:
            plt.close("all")
            return None
        xs, ys = zip(*sorted_pairs)
        ax.plot(xs, ys, marker="o")
        ax.set_title("Measurement Time Series")
        ax.set_xlabel("Time")
        ax.set_ylabel("Value")
    else:
        return None

    png_path = plot_dir / f"plot_{viz_type}_{timestamp}.png"
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(png_path)
    plt.close(fig)

    return str(png_path)
