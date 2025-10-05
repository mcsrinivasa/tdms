# backend/app/routers/ingest.py
from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session
from typing import Dict, Any
import pandas as pd
from .. import database, models

router = APIRouter(
    prefix="/ingest",
    tags=["Ingestion"],
)

# ---------------------------
# Endpoints
# ---------------------------

@router.post("/{template_id}")
async def ingest_data(template_id: int, file: UploadFile, db: Session = Depends(database.get_db)) -> Dict[str, Any]:
    """
    Ingest test data from an uploaded CSV/XLSX file and validate against template definition.
    Returns sheet names and basic shape of data.
    """
    # Fetch template
    template = db.query(models.Template).filter(models.Template.id == template_id).first()
    if not template:
        raise HTTPException(status_code=404, detail="Template not found")

    # Load file
    try:
        if file.filename.endswith(".xlsx"):
            data = pd.read_excel(file.file, sheet_name=None)  # dict of DataFrames
        elif file.filename.endswith(".csv"):
            df = pd.read_csv(file.file)
            data = {"csv": df}
        else:
            raise HTTPException(status_code=400, detail="Unsupported file format. Use .csv or .xlsx")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to parse file: {str(e)}")

    # Validate basic structure vs template
    definition = template.definition or {}
    expected_sheets = {s["name"]: s.get("columns", []) for s in definition.get("sheets", [])}

    validation_results = {}
    for sheet_name, df in data.items():
        expected_cols = expected_sheets.get(sheet_name, [])
        col_map = {c["col"]: c.get("measurement_code") for c in expected_cols}

        validation_results[sheet_name] = {
            "rows": df.shape[0],
            "cols": df.shape[1],
            "expected_columns": col_map,
            "columns_in_file": list(df.columns) if isinstance(df.columns, pd.Index) else [],
        }

    return {
        "template": template.name,
        "sheets_found": list(data.keys()),
        "validation": validation_results,
    }
