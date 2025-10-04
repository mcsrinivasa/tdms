# Software Requirements Specification (SRS)

## System Overview

The Test Data Management and Reliability Analysis Platform manages test plans, device allocations, measurement data, and reliability analysis across a hierarchical organization of groups, programs, subsystems, and components. Each entity supports multiple phases with dedicated planning and analysis assets, and the platform delivers end-to-end workflows for data capture, validation, modeling, and analytics with extensible tooling and a performant, secure user experience.

## Functional Requirements

### 1. Hierarchy & Entities

- Maintain entities: Group, Program, Subsystem, Component.
- Support multiple phases per entity.
- Within each phase, enable management of:
  - Test plans
  - Device allocations
  - Evaluation groups
  - Measurement definitions
  - Instructions

### 2. Test Planning & Device Allocation

- Users can create, edit, and manage test plans scoped to phases.
- Devices are allocated to test plans with start/end dates and notes.
- Support copy/clone operations for test plans and entire phases to accelerate setup.

### 3. Data Templates

- Templates can contain multiple sheets, each mapped to multiple measurement definitions.
- Provide export options:
  - Excel/XLSX multi-sheet capture files.
  - CSV exports per sheet.
  - Instructional guidance for data capture.
- Ingestion workflow:
  - Validate uploaded data against JSON Schema.
  - Generate error reports for failed rows.
  - Support mapping of multiple measurement values per row.

### 4. Measurements & Limits

- Measurement definitions include name, code, units, upper/lower specification limits (USL/LSL), upper/lower engineering limits (UEL/LEL), method, and sampling plan.
- Enforce data validation against specification and engineering limits, flagging anomalies.

### 5. Acceleration Models

- Support acceleration models: Arrhenius, Eyring, Inverse Power (IPOL), Coffin–Manson, and custom formulas.
- Parameters may be calculated by the system or manually specified by users.
- Acceleration factors (AF) can be applied at measurement, test plan, or phase level.

### 6. User / Usage Models

- Define usage models describing real-world distributions with parametric (Normal, Lognormal, Gamma, etc.) or empirical distributions.
- Allow binding of usage variables to acceleration inputs and support mission profiles with time-varying stress conditions.
- Store usage distributions with metadata for traceability.

### 7. Reliability Modeling

- Fit reliability models (Weibull, Lognormal, Exponential, NHPP, Mixed) to observed or accelerated data, handling censoring/suspensions.
- Provide reliability block diagram (RBD) capabilities with series, parallel, and k-of-n configurations.
- Link component-level models to subsystem and program levels to produce system-level metrics (B10, B50, MTTF, failure rates).

### 8. Usage-Convoluted Reliability

- Combine reliability models with usage distributions via Monte Carlo simulation or analytical mixtures where applicable.
- Produce usage-weighted reliability curves, hazard rates, and sensitivity analyses for usage parameters.

### 9. Analytics & Visualization

- Offer a query builder with filters by hierarchy, phase, test plan, device, and tags.
- Provide plots: histograms, box/violin plots, time series, survival curves (Kaplan–Meier), reliability growth models, and Cp/Cpk with limit overlays.
- Enable exporting plots to PNG and PDF formats.

### 10. Productivity Features

- Support copy/paste and cross-phase cloning of test plans.
- Allow bulk import/export of measurement definitions.
- Provide one-click generation of data templates from defined measurements.
- Enable saved queries, dashboards, and a command palette for rapid navigation.

## Non-Functional Requirements

### Performance

- P95 latency under 800 ms for analytics queries up to 1M rows.
- Import 1M-row datasets in under 90 seconds.
- Execute 100k-trial Monte Carlo simulations in under 20 seconds.

### Security

- Implement SSO authentication via OIDC/OAuth.
- Enforce RBAC with row-level and field-level access controls.
- Encrypt data at rest and in transit.
- Maintain full audit logging of all mutations.

### Usability

- Provide a smooth, responsive UI with grid-based editing and keyboard shortcuts.
- Deliver intuitive navigation (hierarchy tree plus workspace tabs).
- Visualizations must clearly overlay specification/engineering limits and acceleration factors.

### Extensibility

- Backend plugin system supporting new models, importers, and exporters with semantic versioning for APIs.
- Frontend plugin manifest to register additional tools, plots, or menu options.

## API Requirements (Selected Endpoints)

### Templates
- `POST /v1/templates` — Create template.
- `POST /v1/templates/{id}/sheets` — Add sheet.
- `GET /v1/templates/{id}/export.xlsx` — Export multi-sheet template.
- `POST /v1/ingest/{template_id}` — Ingest XLSX/CSV data.

### Acceleration
- `GET /v1/accel/models` — List supported models.
- `POST /v1/accel/params` — Define AF parameters.
- `POST /v1/accel/compute` — Calculate AF.
- `POST /v1/accel/override` — Set AF manually.

### Usage Models
- `POST /v1/usage/models` — Create usage model.
- `POST /v1/usage/models/{id}/vars` — Add variable.
- `POST /v1/usage/profiles` — Bind usage model to entity.
- `POST /v1/usage/models/{id}/empirical` — Upload empirical distribution.

### Reliability
- `POST /v1/reliability/fit` — Fit model.
- `POST /v1/reliability/rbd` — Define reliability block diagram.
- `POST /v1/reliability/simulate` — Run Monte Carlo simulation.
- `GET /v1/reliability/results/{id}` — Retrieve results.

## Example Workflows

### Workflow 1: Multi-Sheet Template
1. Create a template with Electrical and Thermal sheets.
2. Export an Excel file containing both sheets.
3. Populate data in each sheet.
4. Import the file, triggering validation and measurement mapping.

### Workflow 2: Acceleration & Reliability
1. Define a test plan at 85 °C.
2. Select the Arrhenius model with Ea = 0.7 eV and Tuse = 298 K.
3. System computes AF = 12.3.
4. Scale observations to equivalent use time.
5. Fit a Weibull model to obtain η and β.
6. Generate the reliability curve at use conditions.

### Workflow 3: Usage-Convoluted Reliability
1. Create a usage model with Ambient Temperature ∼ Normal(30 °C, 5 °C).
2. Bind the variable to T_use in the acceleration configuration.
3. Run a 100k-trial Monte Carlo simulation.
4. Report system-level reliability accounting for usage.

## Acceptance Criteria

- Multi-sheet templates are supported for ingestion and export.
- Acceleration factors are configurable via calculation or manual input.
- Usage models support variable distributions and bindings.
- Reliability outputs reflect usage-weighted results.
- Queries and plots meet performance targets.
- Plugins can extend reliability models and analysis tools.
