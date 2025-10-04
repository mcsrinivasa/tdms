"""Template management services."""
from __future__ import annotations

import csv
import json
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, ValidationError as JsonValidationError
from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
from sqlalchemy.orm import Session

from backend.app.models import (
    IngestionError,
    IngestionRun,
    MeasurementDefinition,
    Template,
    TemplateSheet,
    TemplateSheetMapping,
)
from backend.app.models.enums import IngestionStatus, TemplateFormat
from backend.app.services import Repository

from .exceptions import NotFoundError, ValidationError
from .planning import record_measurement


template_repo = Repository(Template)
sheet_repo = Repository(TemplateSheet)
mapping_repo = Repository(TemplateSheetMapping)
ingestion_run_repo = Repository(IngestionRun)
ingestion_error_repo = Repository(IngestionError)


@dataclass
class SheetExportResult:
    template_id: str
    sheet_name: str
    file_path: Path
    format: TemplateFormat


def create_template(session: Session, data: dict) -> Template:
    template = template_repo.create(session, **data)
    return template


def list_templates(session: Session) -> list[Template]:
    return list(template_repo.list(session))


def update_template(session: Session, template_id: str, data: dict) -> Template:
    template = template_repo.update(session, template_id, **data)
    if not template:
        raise NotFoundError("Template", template_id)
    return template


def add_sheet(session: Session, data: dict) -> TemplateSheet:
    template = template_repo.get(session, data["template_id"])
    if not template:
        raise NotFoundError("Template", data["template_id"])
    sheet = sheet_repo.create(session, **data)
    return sheet


def add_sheet_mapping(session: Session, data: dict) -> TemplateSheetMapping:
    sheet = sheet_repo.get(session, data["sheet_id"])
    if not sheet:
        raise NotFoundError("Template Sheet", data["sheet_id"])
    definition = session.get(MeasurementDefinition, data["measurement_definition_id"])
    if not definition:
        raise NotFoundError("Measurement Definition", data["measurement_definition_id"])
    mapping = mapping_repo.create(session, **data)
    return mapping


def _build_schema(definition: MeasurementDefinition, column_mappings: dict[str, str]) -> dict[str, Any]:
    properties: dict[str, dict[str, object]] = {}
    for column, field in column_mappings.items():
        if field == "value":
            properties[column] = {"type": ["number", "string"]}
        else:
            properties[column] = {"type": "string"}
    required = [column for column, field in column_mappings.items() if field in {"value", "measured_at"}]
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "type": "object",
        "properties": properties,
        "required": required,
        "additionalProperties": True,
    }
    return schema


def export_template(session: Session, template_id: str, output_dir: Path) -> Path:
    template = template_repo.get(session, template_id)
    if not template:
        raise NotFoundError("Template", template_id)

    output_dir.mkdir(parents=True, exist_ok=True)
    workbook = Workbook()
    workbook.remove(workbook.active)

    for sheet in template.sheets:
        ws = workbook.create_sheet(title=sheet.name)
        for idx, mapping in enumerate(sheet.measurement_mappings, start=1):
            headers = list(mapping.column_mappings.keys())
            ws.append(headers)
            ws.append([mapping.measurement_definition_id])
            ws.append([])
            ws.append(["Instructions"])
            if sheet.instructions:
                ws.append([sheet.instructions])
            ws.append([])
            ws.append(headers)
            # Format columns
            for col_num in range(1, len(headers) + 1):
                ws.column_dimensions[get_column_letter(col_num)].width = 20

    file_path = output_dir / f"template_{template_id}.xlsx"
    workbook.save(file_path)
    return file_path


def export_template_csv(session: Session, template_id: str, output_dir: Path) -> list[SheetExportResult]:
    template = template_repo.get(session, template_id)
    if not template:
        raise NotFoundError("Template", template_id)

    output_dir.mkdir(parents=True, exist_ok=True)
    results: list[SheetExportResult] = []
    for sheet in template.sheets:
        path = output_dir / f"{template_id}_{sheet.name}.csv"
        with path.open("w", newline="", encoding="utf-8") as csvfile:
            writer = csv.writer(csvfile)
            for mapping in sheet.measurement_mappings:
                headers = list(mapping.column_mappings.keys())
                writer.writerow(headers)
        results.append(SheetExportResult(template_id=template_id, sheet_name=sheet.name, file_path=path, format=TemplateFormat.CSV))
    return results


def ingest(session: Session, template_id: str, file_path: Path) -> IngestionRun:
    template = template_repo.get(session, template_id)
    if not template:
        raise NotFoundError("Template", template_id)

    run = ingestion_run_repo.create(
        session,
        template_id=template_id,
        phase_id=template.phase_id,
        status=IngestionStatus.PROCESSING,
        total_rows=0,
        success_rows=0,
        error_rows=0,
        started_at=datetime.utcnow(),
        source_filename=file_path.name,
    )

    def _iter_rows_for_sheet(sheet: TemplateSheet) -> list[dict[str, Any]]:
        if file_path.suffix.lower() == ".xlsx":
            workbook = load_workbook(file_path, data_only=True)
            if sheet.name not in workbook.sheetnames:
                raise ValidationError(f"Sheet '{sheet.name}' missing from workbook")
            ws = workbook[sheet.name]
            data_rows = []
            headers = None
            for row in ws.iter_rows(values_only=True):
                if not headers:
                    headers = [h for h in row if h is not None]
                    continue
                if all(value is None for value in row):
                    continue
                data_rows.append({headers[idx]: value for idx, value in enumerate(row) if headers and idx < len(headers)})
            return data_rows
        else:
            rows: list[dict[str, Any]] = []
            with file_path.open("r", encoding="utf-8") as csvfile:
                reader = csv.DictReader(csvfile)
                rows.extend(reader)  # type: ignore[arg-type]
            return rows

    validator_cache: dict[str, Draft202012Validator] = {}

    success_count = 0
    error_count = 0
    total_rows = 0

    for sheet in template.sheets:
        rows = _iter_rows_for_sheet(sheet)
        for mapping in sheet.measurement_mappings:
            definition = session.get(MeasurementDefinition, mapping.measurement_definition_id)
            if not definition:
                continue
            schema = _build_schema(definition, mapping.column_mappings)
            schema_key = json.dumps(schema, sort_keys=True)
            validator = validator_cache.setdefault(schema_key, Draft202012Validator(schema))

            for index, row in enumerate(rows, start=1):
                total_rows += 1
                try:
                    validator.validate(row)
                    field_map = {field: column for column, field in mapping.column_mappings.items()}
                    value_column = field_map.get("value")
                    test_plan_column = field_map.get("test_plan_id")
                    device_column = field_map.get("device_id")
                    timestamp_column = field_map.get("measured_at")
                    if not value_column:
                        raise ValidationError("Value column mapping missing")
                    value = float(row[value_column])
                    measurement_data = {
                        "test_plan_id": row.get(test_plan_column) if test_plan_column else None,
                        "measurement_definition_id": definition.id,
                        "device_id": row.get(device_column) if device_column else None,
                        "measured_at": datetime.fromisoformat(row[timestamp_column]) if timestamp_column and row.get(timestamp_column) else datetime.utcnow(),
                        "value": value,
                        "raw_value": float(row[value_column]) if row.get(value_column) is not None else None,
                        "units": definition.units,
                        "annotations": {k: v for k, v in row.items() if k not in mapping.column_mappings},
                    }
                    if measurement_data['test_plan_id'] is None:
                        raise ValidationError('test_plan_id column required for ingestion')
                    record_measurement(session, measurement_data)
                    success_count += 1
                except (JsonValidationError, ValidationError, ValueError) as exc:
                    ingestion_error_repo.create(
                        session,
                        ingestion_run_id=run.id,
                        sheet_name=sheet.name,
                        row_index=index,
                        errors={"message": str(exc)},
                        raw_row=row,
                    )
                    error_count += 1

    run = ingestion_run_repo.update(
        session,
        run.id,
        status=IngestionStatus.COMPLETED if error_count == 0 else IngestionStatus.FAILED,
        total_rows=total_rows,
        success_rows=success_count,
        error_rows=error_count,
        completed_at=datetime.utcnow(),
        schema_snapshot={
            sheet.id: [mapping.column_mappings for mapping in sheet.measurement_mappings]
            for sheet in template.sheets
        },
    )
    if not run:
        raise NotFoundError("IngestionRun", "update")
    return run


def summarise_exports(exports: list[SheetExportResult]) -> list[dict[str, Any]]:
    return [asdict(export) for export in exports]
