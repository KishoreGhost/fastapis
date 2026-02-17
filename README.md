# DevAudit Pro

Deployment-ready full-stack audit platform with:
- FastAPI (async) + SQLAlchemy 2.0 (async engine)
- PostgreSQL 15 (Docker volume persistence)
- React + Vite + Tailwind + Shadcn-style component primitives

## Project Structure

```text
.
├─ backend/
│  ├─ main.py
│  ├─ models.py
│  ├─ database.py
│  ├─ schemas.py
│  ├─ services/ai_audit.py
│  ├─ requirements.txt
│  └─ Dockerfile
├─ frontend/
│  ├─ src/App.jsx
│  ├─ src/Dashboard.jsx
│  ├─ src/components/ui/*
│  ├─ package.json
│  └─ Dockerfile
├─ docker-compose.yml
└─ .env.example
```

## One-Click Run

Assumption: Docker Desktop and Node.js are installed locally.

1. From repo root:
```bash
docker compose up --build
```

2. Open:
- Frontend: `http://localhost:5173`
- Backend API docs: `http://localhost:8000/docs`
- Health check: `http://localhost:8000/health`

## Environment Variables

Copy `.env.example` values if you want to customize:
- `DATABASE_URL`
- `FRONTEND_ORIGIN`
- `DB_CONNECT_MAX_RETRIES`
- `DB_CONNECT_RETRY_DELAY_SECONDS`
- `DEMO_USER_EMAIL`
- `VITE_API_URL`

In this setup, `docker-compose.yml` already injects required values.

## Backend API

### `GET /health`
Checks DB connectivity over container network and returns:
```json
{"status":"ok","database":"connected"}
```

### `POST /audits`
Creates and processes a project audit.

Request body:
```json
{
  "project_name": "Client Billing Platform",
  "repo_url_or_path": "https://github.com/acme/billing",
  "tech_stack": ["FastAPI", "React", "PostgreSQL"],
  "project_description": "Legacy billing rewrite with partial tests and mixed coding standards."
}
```

Behavior:
- Saves an `Audit` row with `processing` status.
- Runs simulated AI analysis via service layer (`services/ai_audit.py`).
- On success: stores JSON report + marks `completed`.
- On failure: marks `failed` and stores fallback JSON (no hanging status).

### `GET /audits`
Returns all audits ordered by newest first.

### `GET /audits/stats`
Returns dashboard metrics:
```json
{
  "total_audits": 4,
  "average_security_score": 76.5,
  "pending_issues": 18
}
```

## Robustness Design

- **DB Startup Retry**: `backend/database.py` retries connection (`SELECT 1`) before schema creation.
- **Container Startup Order**: API depends on DB healthcheck (`pg_isready`).
- **Data Consistency**: audit status always transitions to `completed` or `failed`.
- **Strict Dependency Pinning**: backend and frontend package versions are pinned.

## Frontend Features

- Responsive SaaS dashboard for desktop/tablet/mobile
- Metric cards: total audits, average security score, pending issues
- Searchable audit table with status/risk badges
- Visual report section with charted score breakdown
- Modal form (`Start New Audit`) for creating audits

