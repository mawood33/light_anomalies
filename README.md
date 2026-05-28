# light_anomalies

Nightlight sensor ingest, anomaly detection, and map visualization. Readings are stored in PostGIS, anomalies become geo events, and a Leaflet client displays them with live Server-Sent Events (SSE).

## Quick start

```bash
docker compose up --build
```

| Service | URL |
|---------|-----|
| API | http://localhost:8000 |
| OpenAPI docs | http://localhost:8000/docs |
| Map client | http://localhost:8080 |
| Health (liveness) | http://localhost:8000/health |
| Health (readiness) | http://localhost:8000/health/ready |

### Seed sample data

In another terminal, with the stack running:

```bash
docker compose exec api python sample_data/load_sample_sensors.py
docker compose exec api python sample_data/gen_sample_readings.py
```

Then open the map client or query events:

```bash
curl http://localhost:8000/events/geojson
```

### Ingest readings manually

```bash
curl -X POST http://localhost:8000/sensors/data \
  -H "Content-Type: application/json" \
  -d @sample_data/sample_client_ingest.json
```

## Documentation

- [Architecture](docs/architecture.md) — components, data flow, diagrams
- [API reference](docs/api.md) — endpoints and payloads
- [Development](docs/development.md) — local setup, tests, troubleshooting

## Project layout

```text
light_anomalies/
├── docker-compose.yml      # PostGIS, Redis, API, Leaflet client
├── docs/                   # Architecture and API docs
├── migrations/             # SQL schema reference
├── sample_data/            # Example ingest JSON
├── client/leaflet/         # Map UI (app.js, index.html)
└── services/api/app/       # FastAPI application
    ├── main.py             # App entry, routers
    ├── routers/            # HTTP routes
    ├── services/           # AnomalyDetector, H3Aggregator
    ├── repositories/       # Database access
    ├── models/             # SQLAlchemy models
    └── sample_data/        # Seed scripts (run in container)
```

## Configuration

Copy [.env.example](.env.example) for local overrides. Docker Compose sets defaults for `DATABASE_URL` and `REDIS_URL`.

## Tests

From `services/api` (with app dependencies installed):

```bash
pip install -r app/requirements.txt -r requirements-dev.txt
pytest
```

Integration tests (database + Redis) are skipped by default:

```bash
pytest -m integration
```

## License

See repository defaults; add a `LICENSE` file if you need an explicit license.
