"""Template ingestion tests."""
from __future__ import annotations

from pathlib import Path

from backend.app.core import planning, templates
from backend.app.models.enums import EntityType, MeasurementMethod, PhaseStatus, TestPlanStatus


def test_csv_ingestion_creates_measurement(tmp_path: Path, session):
    phase = planning.create_phase(
        session,
        {
            "name": "Qualification",
            "status": PhaseStatus.ACTIVE,
            "entity_type": EntityType.COMPONENT,
            "entity_id": "component-1",
            "created_by": "tester",
            "updated_by": "tester",
        },
    )

    test_plan = planning.create_test_plan(
        session,
        {
            "name": "Burn-in",
            "status": TestPlanStatus.RUNNING,
            "phase_id": phase.id,
            "created_by": "tester",
            "updated_by": "tester",
        },
    )

    definition = planning.create_measurement_definition(
        session,
        {
            "phase_id": phase.id,
            "name": "Voltage",
            "code": "VOLT",
            "units": "V",
            "method": MeasurementMethod.MANUAL,
            "created_by": "tester",
            "updated_by": "tester",
        },
    )

    template = templates.create_template(
        session,
        {"name": "Voltage Template", "phase_id": phase.id, "created_by": "tester", "updated_by": "tester"},
    )

    sheet = templates.add_sheet(
        session,
        {
            "template_id": template.id,
            "name": "Sheet1",
            "order_index": 0,
            "created_by": "tester",
            "updated_by": "tester",
        },
    )

    templates.add_sheet_mapping(
        session,
        {
            "sheet_id": sheet.id,
            "measurement_definition_id": definition.id,
            "column_mappings": {"value": "value", "test_plan_id": "test_plan_id"},
            "created_by": "tester",
            "updated_by": "tester",
        },
    )

    csv_path = tmp_path / "ingest.csv"
    csv_path.write_text("value,test_plan_id\n3.14,%s\n" % test_plan.id)

    run = templates.ingest(session, template.id, csv_path)
    assert run.success_rows == 1

    measurements = planning.list_measurements(session, test_plan_id=test_plan.id)
    assert len(measurements) == 1
    assert float(measurements[0].value) == 3.14
