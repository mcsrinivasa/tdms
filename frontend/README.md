# TDMS Frontend

This directory contains the single-page application that delivers the Test Data Management and Reliability Analysis user interface. It is designed to run without a build step by leveraging modern ES modules and CDN-hosted component libraries. An optional Vite toolchain is provided for teams that prefer a bundling workflow once Node.js is available.

## Running Without Node

1. Start the backend API (`uvicorn backend.app.main:app --reload`).
2. Serve this directory as static assets. During development you can run a simple Python server:
   ```bash
   cd frontend
   python -m http.server 5173
   ```
3. Visit http://localhost:5173 in a modern browser. The app will call the backend at `http://localhost:8000/v1` by default. Set `window.__TDMS_API_BASE_URL` in `index.html` if the API runs elsewhere.

## Optional Vite Tooling

When Node.js is available:

```bash
npm install
npm run dev   # start dev server with HMR
npm run build # produce production bundle in dist/
```

## Features
- Navigation workspace with dedicated sections for hierarchy, planning, template creation/ingestion, acceleration calculators, usage modelling, reliability analytics, and data visualisation.
- Shoelace Web Components provide accessible UI controls; Lit powers custom components.
- Plot-ready data (Plotly integration hook reserved) and metrics cards for quick insight.
- Toast notifications, dialog-driven forms, and modular API helper for reuse.

## Configuration
- Base API URL: override via `window.__TDMS_API_BASE_URL` before `main.js` loads.
- Styling variables in `assets/styles.css` control theming.
- Component definitions live under `app/components/` grouped by functional domain.
