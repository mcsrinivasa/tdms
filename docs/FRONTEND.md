# Frontend Architecture

## Stack Overview
- **App shell**: Static single-page application served from `frontend/` using modern browser APIs.
- **View layer**: Web Components built with Lit (loaded via CDN) for composable UI widgets (grids, forms, charts panels).
- **State management**: Lightweight global store using RxJS BehaviorSubjects to track hierarchy selections, cached API data, and UI state.
- **Routing**: Client-side router based on `@lit-labs/router` exposing logical workspaces (Dashboard, Hierarchy, Planning, Templates, Usage, Reliability, Analytics, Settings).
- **HTTP client**: `axios` (ESM bundle from CDN) with interceptors for error handling, base URL, and auth stubs.
- **UI toolkit**: Shoelace Web Components (CDN) for responsive, accessible controls (tabs, split panels, dialogs, data grid, menu).
- **Visualization**: Plotly.js (CDN) for charts; renders survival curves, histograms, time series, and Monte Carlo results.
- **Build tooling**: Optional; default workflow runs unbundled via native modules. An npm `package.json` with Vite config is included for optimized builds when Node is available.

## Files & Structure
```
frontend/
  index.html              # App shell, loads global styles and the root component.
  assets/
    styles.css            # Global theme, layout, and CSS variables.
    logo.svg
  app/
    main.ts               # Bootstraps router, stores, registers components.
    router.ts             # Route definitions and outlet handling.
    store.ts              # Central reactive store (RxJS BehaviorSubjects).
    api.ts                # Axios client, API helpers, schema typing.
    components/
      tdms-app.ts         # Root layout with navigation and router outlet.
      hierarchy/
        hierarchy-view.ts
        entity-tree.ts
        phase-detail.ts
      planning/
        planning-board.ts
        testplan-grid.ts
        device-allocation.ts
      templates/
        template-manager.ts
        template-designer.ts
        ingestion-log.ts
      usage/
        usage-models.ts
        usage-editor.ts
      acceleration/
        acceleration-panel.ts
      reliability/
        reliability-dashboard.ts
        rbd-editor.ts
        simulation-runner.ts
      analytics/
        analytics-board.ts
        query-builder.ts
        chart-viewer.ts
      shared/
        data-grid.ts
        form-dialog.ts
        toast-service.ts
        spinner.ts
  package.json            # Optional npm tooling (Vite, TypeScript, ESLint).
  tsconfig.json
  vite.config.ts
  README.md               # Usage instructions.
```

## Key UI Flows
- **Hierarchy explorer**: Tree component fetches `/v1/hierarchy/*` endpoints, updates planning & analytics views via shared store.
- **Planning workspace**: Split-pane grid editing for phases, test plans, allocations, and measurements; supports cloning and anomaly badges sourced from backend data.
- **Template designer**: Drag-and-drop list of measurements onto sheets, export buttons hitting `/v1/templates/{id}/export.*`, ingestion panel with upload form streaming to `/v1/templates/{id}/ingest`.
- **Acceleration & usage**: Forms for Arrhenius/Eyring/IPOL inputs, computed factors displayed, usage distributions previewed with charts and summary stats.
- **Reliability modelling**: Control panel fits models via `/v1/reliability/fit`, renders curves with Plotly, interactive RBD editor connected to store.
- **Analytics dashboard**: Query builder persisting definitions, chart viewer, export panel; uses Plotly for histogram/box/time-series overlays with limit bands.

## Progressive Enhancement & Offline
- Core functionality works with module-compatible browsers sans build step.
- When npm tooling is available, run `npm install` then `npm run dev` for Vite HMR; build assets emitted under `frontend/dist/`.
- Offline caching (future) can be added via service worker scaffold.

## Integration with Backend
- Base API URL comes from environment variable (`VITE_API_BASE_URL` or `window.__TDMS_CONFIG__`). Default points at `http://localhost:8000/v1`.
- Auth hooks prepared via interceptors; currently pass-through stub that can be wired to OIDC once backend auth is implemented.
- Plugin manifest requests `/v1/plugins` (future) to populate command palette.

## Testing & Quality
- Component tests built with @web/test-runner (npm script) + Playwright e2e (optional) to validate workflows.
- Linting through ESLint + Prettier configs in package.json.

## Deployment Notes
- Static assets can be served by FastAPI (mount `frontend/dist`) or any CDN.
- CI pipeline should build frontend (`npm ci && npm run build`), then package with backend for deployment.
