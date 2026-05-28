# Development guide

## Prerequisites

- Docker and Docker Compose
- Optional (local tests without full stack): Python 3.11+

## Run with Docker

```bash
docker compose up --build
```

API code is mounted at `services/api/app` for reload. Edit Python files and uvicorn will restart.

### Seed data

```bash
docker compose exec api python sample_data/load_sample_sensors.py
docker compose exec api python sample_data/gen_sample_readings.py
```

### Watch Redis events (debug)

```bash
docker compose exec api python helpers/monitor_events.py
```

Or from host (if Redis port is exposed):

```bash
REDIS_URL=redis://localhost:6379/0 python services/api/app/helpers/monitor_events.py
```

## Environment variables

| Variable | Default (Compose) | Purpose |
|----------|-------------------|---------|
| `DATABASE_URL` | `postgresql+psycopg2://postgres:password@db:5432/nightlight` | SQLAlchemy engine |
| `REDIS_URL` | `redis://redis:6379/0` | Pub/sub and readiness |

Copy [.env.example](../.env.example) to `.env` when running the API outside Compose.

## Local Python setup (tests)

```bash
cd services/api
pip install -r app/requirements.txt -r requirements-dev.txt
```

Run unit tests (no database required):

```bash
pytest
```

Run integration tests (requires PostGIS + Redis at the URLs above):

```bash
pytest -m integration
```

## Project conventions

- **Routers** — HTTP only; delegate to repositories and services.
- **Repositories** — DB access; close sessions in `finally` when the repo creates its own session.
- **Services** — Domain logic (e.g. `AnomalyDetector`).
- **Schemas** — Pydantic request/response models in `schemas/`.

## Database schema

Reference SQL: [`migrations/0001_create_tables.sql`](../migrations/0001_create_tables.sql).

On API startup, `main.py` calls `Base.metadata.create_all()`. For production, prefer Alembic migrations and run `CREATE EXTENSION postgis` once.

## Troubleshooting

| Symptom | Check |
|---------|--------|
| Map empty | Seed sensors/readings; `GET /events/geojson` |
| Events at null island | Sensor missing for `sensor_id`; detector falls back to `(0,0)` |
| SSE silent | Redis up; ingest triggers detection; `monitor_events.py` |
| Readiness 503 | `docker compose ps`; DB/Redis logs; `GET /health/ready` `checks` |
| Import errors in tests | Run pytest from `services/api` (see `pytest.ini` `pythonpath`) |

## Adding a route

1. Create `routers/my_feature.py` with `APIRouter()`.
2. Register in `main.py`: `app.include_router(routers.my_feature.router, prefix="/my-feature", tags=["my-feature"])`.
3. Document in [api.md](api.md).
4. Add tests under `services/api/tests/`.
