# Architecture Overview

## Stack
- Backend: FastAPI (Python 3.13) with SQLAlchemy ORM and SQLite (default) / PostgreSQL-ready config.
- Background processing: Async tasks scheduled per-request (FastAPI background tasks) with pluggable queue stub.
- Analytics & modeling: SciPy, NumPy, and Matplotlib for reliability math and plot exports.
- Data validation: JSON Schema via `jsonschema`.
- File handling: OpenPyXL for XLSX, builtin csv module for CSV exports.
- Plugin system: Python entrypoint loader reading manifests from `plugins/`.

## Module Layout
```
backend/
  app/
    api/            # FastAPI routers grouped by domain (hierarchy, templates, accel, usage, reliability, analytics).
    core/           # Domain-specific services (hierarchy, planning, ingestion, analytics, reliability, plugins).
    models/         # SQLAlchemy models + base mixins.
    schemas/        # Pydantic request/response schemas.
    services/       # Application services orchestrating models & domain math.
    utils/          # Helpers (xlsx, csv, json schema, Monte Carlo, plotting).
    plugins/        # Plugin loader and base interfaces.
    db.py           # Session factory and engine config.
    config.py       # Settings (env-based).
    main.py         # FastAPI application factory.
```

## Data Model Highlights
- Hierarchy tables (`groups`, `programs`, `subsystems`, `components`) with cascading relationships.
- `phases` table references an entity (`entity_type`, `entity_id`) and drives scoping for test plans, measurement definitions, instructions, and evaluation groups.
- `test_plans`, `devices`, `device_allocations`, and `evaluation_groups` capture planning metadata per phase.
- `measurement_definitions` store specification & engineering limits, measurement method, and sampling plan metadata.
- `templates` + `template_sheets` + `template_sheet_mappings` maintain multi-sheet capture formats tied to measurement definitions.
- `ingestion_runs` + `ingestion_errors` log data imports with JSON-schema validation results and row-level anomalies.
- `acceleration_configs` + `acceleration_parameters` + `acceleration_overrides` manage Arrhenius/Eyring/IPOL/Coffin-Manson/custom AF definitions and overrides across scopes (measurement/test plan/phase).
- `usage_models`, `usage_variables`, `usage_profiles`, and `usage_empirical_samples` describe real-world distributions and bindings to acceleration inputs.
- `reliability_models`, `reliability_results`, `reliability_rbd_nodes`, and `reliability_simulations` capture fitted models, RBD structures, and Monte Carlo outputs.
- `analytics_queries` + `saved_dashboards` persist query builder definitions and dashboards.
- `plugin_registry` catalogues backend & frontend extensions with semantic version metadata.

## Key Flows
- **Planning:** CRUD operations mutate hierarchy, phases, and test plans with audit logging mixin storing user/action/timestamp.
- **Template generation/export:** Service assembles workbook sheets from measurement definitions, writes XLSX via OpenPyXL, and exposes CSV per sheet.
- **Ingestion:** Upload handler streams XLSX/CSV, builds JSON schema from measurement definitions, validates each row, records failures, and stores clean rows in `measurements` fact table with limit checks.
- **Acceleration:** Service resolves AF configuration (calculated vs manual), delegates to model-specific functions (Arrhenius, etc.), and attaches AF to scopes.
- **Usage models:** Endpoint accepts parametric or empirical definitions, stores metadata, and exposes sampling utilities for simulation.
- **Reliability modeling:** Service merges observations (raw + accelerated), fits models via SciPy, computes metrics (B10/B50/MTTF, hazard), stores results, and generates RBD rollups.
- **Usage-convoluted reliability:** Monte Carlo orchestrator samples usage variables, recalculates AF, runs reliability simulations (100k trial optimized via NumPy vectorization), and persists aggregate curves.
- **Analytics & visualization:** Query builder composes SQLAlchemy queries, supports filters, generates dataset snapshots, and produces Matplotlib charts exported to PNG/PDF streamed to client.

## Extensibility & Plugins
- Backend plugins register via YAML manifest + Python module providing hook implementations (`register_backend_plugin`).
- Plugin registry exposes endpoints for discovery and activation, with semantic version gating.
- Frontend plugin manifest API returns available tooling for UI integration (future front-end consumption).

## Security & Observability
- Placeholder OIDC/OAuth integration hooks (FastAPI dependency) for future SSO provider; RBAC enforced via `AccessPolicy` service mapping roles to SQLAlchemy filters.
- Field-level masking handled in Pydantic schemas using role-aware serialization.
- Audit mixin auto-injects user/action/time on mutations; logs written to structured log sink (stdout JSON) for ingestion.

## Performance Considerations
- SQLAlchemy indexes on foreign keys & search columns.
- Bulk ingestion uses chunked INSERTs and vectorized NumPy validation for speed.
- Monte Carlo simulations leverage NumPy for vector operations and SciPy distributions.
- Background tasks used to offload heavy analytics/plot generation when synchronous response would exceed latency goals.
