# Deployment Guide (TDMS Platform)

This document describes how to run, build, and deploy the TDMS backend API and frontend UI in different environments. It assumes the repository layout delivered in this project.

## Components
- Backend API: FastAPI (Python) at `backend/app/main.py`, exposing REST under `/v1`.
- Frontend UI: Browser-based SPA in `frontend/` (no build required, vendored dependencies in `frontend/vendor`).
- Database: SQLite by default (file `tdms.db`); PostgreSQL-ready via `TDMS_DATABASE_URL`.

## Local Development

### Prerequisites
- Python 3.11+ (you have 3.13)
- PowerShell (for helper scripts)

### One Command Start
```powershell
# Allow script execution in the current shell if needed
# Set-ExecutionPolicy -Scope Process Bypass

./scripts/start.ps1
```
- Starts backend on `http://127.0.0.1:8000`
- Starts frontend static server on `http://127.0.0.1:5173`
- Opens `/v1/docs` and the UI

### Manual Steps
```powershell
python -m backend.scripts.init_db
uvicorn backend.app.main:app --reload
# Separate terminal
cd frontend; python -m http.server 5173
```

### Vendored Frontend Dependencies (Offline/Captive)
- Shoelace (web components): `frontend/vendor/shoelace/dist/*`
  - Provisioned by: `./scripts/fetch-shoelace.ps1`
- Lit (web components base): `frontend/vendor/lit/*`
  - Provisioned by: `./scripts/fetch-lit.ps1`
- The SPA imports these vendors locally; there are no CDN requirements.

## Configuration

Environment variables (see `backend/app/config.py`):
- `TDMS_DATABASE_URL` (default `sqlite:///./tdms.db`)
- `TDMS_ENABLE_CORS` (default `True`)
- `TDMS_STORAGE_DIR`, `TDMS_PLOT_DIR`, `TDMS_INGEST_DIR`
- `TDMS_PLUGIN_DIR`, `TDMS_ENABLE_PLUGINS`
- `TDMS_OIDC_*` placeholders for future SSO

FastAPI docs are mounted under the API prefix:
- OpenAPI: `/v1/openapi.json`
- Swagger UI: `/v1/docs`
- ReDoc: `/v1/redoc`

## Static Serving Options

You can serve the frontend through FastAPI or with a separate static server.

- Separate static server (current default in `scripts/start.ps1`):
  - Frontend at `http://127.0.0.1:5173`
  - Backend at `http://127.0.0.1:8000`

- Serve via FastAPI (single process): add the following to `backend/app/main.py` after app creation:
```python
from fastapi.staticfiles import StaticFiles
# ... inside create_app() after include_router
app.mount("/", StaticFiles(directory="frontend", html=True), name="frontend")
```
This will serve `frontend/index.html` at `/` and keep APIs under `/v1/*`.

## Production Deployment

### Option A: Gunicorn + Uvicorn Workers (Linux)
```bash
export TDMS_DATABASE_URL=postgresql+psycopg://user:pass@host:5432/tdms
export TDMS_ENABLE_CORS=false
# Optional: mount frontend as static via code as shown above

# Install deps
pip install -r backend/requirements.txt

# Run
gunicorn -w 4 -k uvicorn.workers.UvicornWorker backend.app.main:app \
  --bind 0.0.0.0:8000 --timeout 120
```
Use a reverse proxy (Nginx/Traefik) for TLS and caching.

### Option B: Uvicorn standalone (Windows or Linux)
```bash
uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### Option C: Container
Create a Dockerfile with a multi-stage build (Python base), copy `backend/` and `frontend/`, install requirements, and run `gunicorn` as shown above. Mount a persistent volume for storage/plots if needed.

### Static Files & CDN
- The SPA is fully local (vendored Shoelace/Lit). No CDNs required at runtime.
- Ensure the static directories are readable by the service account.

### Database
- For Postgres, set `TDMS_DATABASE_URL`. Examples:
  - `postgresql+psycopg://tdms:tdms@postgres:5432/tdms`
- Use Alembic migrations (alembic.ini is present) if you evolve the schema.

### Security
- Enable TLS at the proxy
- Set CORS appropriately (disable in production unless required)
- Integrate OIDC by wiring FastAPI dependencies where placeholders exist (`get_current_user`)
- Ensure storage paths are not world-writable

## Health & Observability
- Health: `GET /v1/health`
- Access logs via your process manager (systemd, Docker logs)

## Troubleshooting
- If UI renders without interactivity: verify vendor files are present and paths in `frontend/index.html` point to `./vendor/...` and the browser console has no 404s.
- If API docs 404: ensure you’re using `/v1/docs`.
- “Failed to fetch” from UI: verify the API base is `http://127.0.0.1:8000/v1` (frontend/app/api.js) and CORS is enabled in backend settings.
