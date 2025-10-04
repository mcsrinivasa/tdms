# Test Data Management and Reliability Analysis Platform

This repository implements the backend for the Test Data Management and Reliability Analysis Platform described in the SRS. It provides APIs for hierarchy management, planning workflows, data templates, acceleration factors, usage modelling, reliability analysis, and analytics/visualisations.

## Quick Start

```bash
python -m backend.scripts.init_db
uvicorn backend.app.main:app --reload
```

The service exposes REST endpoints under `/v1`. A health probe is available at `/v1/health`.

## Running Tests

```bash
pytest backend/tests
```

## Documentation

- [Software Requirements Specification](docs/SRS.md)
- [Architecture Overview](docs/ARCHITECTURE.md)


## One-Command Dev Start

Run everything (installs deps, inits DB, starts API + UI):

`powershell
# Allow script to run for this session if needed
# Set-ExecutionPolicy -Scope Process Bypass

# From repo root
./scripts/start.ps1
` 

Options:
- -NoInstall to skip pip install
- -NoBrowser to not auto-open tabs

The API runs at http://127.0.0.1:8000/v1, the UI at http://127.0.0.1:5173.
