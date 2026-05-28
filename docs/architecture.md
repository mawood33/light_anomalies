# Architecture

## Overview

The system ingests time-series light readings from sensors, runs statistical anomaly detection per sensor, persists detected events with geographic metadata, and exposes them to a web map. New events are pushed over Redis pub/sub and streamed to browsers via SSE.

## System context

```mermaid
flowchart TB
  subgraph Client
    Map[Leaflet map :8080]
  end
  subgraph API["FastAPI :8000"]
    Sensors[/sensors]
    Events[/events]
    Stream[/stream/events SSE]
    Health[/health]
    Detector[AnomalyDetector]
  end
  DB[(PostGIS)]
  Redis[(Redis pub/sub)]

  Map -->|POST readings| Sensors
  Map -->|GET geojson| Events
  Map -->|SSE| Stream
  Health --> DB
  Health --> Redis
  Sensors --> DB
  Sensors -->|background task| Detector
  Detector --> DB
  Detector -->|PUBLISH events| Redis
  Redis --> Stream
```

## Ingest and detection sequence

```mermaid
sequenceDiagram
  participant C as Client or curl
  participant API as POST /sensors/data
  participant DB as PostGIS
  participant AD as AnomalyDetector
  participant R as Redis
  participant SSE as GET /stream/events

  C->>API: batch of readings
  API->>DB: bulk_insert readings
  API->>AD: run_for_sensor per sensor_id
  AD->>DB: load timeseries
  AD->>DB: load sensor lat/lon
  AD->>DB: create event rows + geojson
  AD->>R: PUBLISH channel events
  SSE->>R: SUBSCRIBE events
  SSE-->>C: SSE data line
```

## Logical data model

```mermaid
erDiagram
  sensors ||--o{ readings : has
  sensors {
    int id PK
    text name
    float lat
    float lon
    geometry geom
    text sensor_type
  }
  readings {
    int id PK
    int sensor_id
    timestamptz ts
    float light_mean
    float light_peak
  }
  events {
    int id PK
    timestamptz start_ts
    timestamptz end_ts
    geometry centroid
    geometry bbox
    float score
    text type
    jsonb meta
    jsonb geojson
  }
```

Events are tied to sensors through `geojson.properties.sensor_id` and `meta`, not a foreign key column.

## Component responsibilities

| Component | Path | Role |
|-----------|------|------|
| **main** | `services/api/app/main.py` | FastAPI app, CORS, `create_all`, router registration, Redis shutdown |
| **sensors router** | `routers/sensors.py` | Ingest readings, upsert/list sensors; triggers detection |
| **events router** | `routers/events.py` | List events, GeoJSON export, manual event ingest |
| **stream router** | `routers/stream.py` | SSE from Redis `events` channel |
| **health router** | `routers/health.py` | Liveness and readiness probes |
| **AnomalyDetector** | `services/anomaly_detector.py` | Baselines, point/changepoint/collective detection, classification |
| **Repositories** | `repositories/*.py` | SQLAlchemy CRUD; short-lived sessions when none injected |
| **H3Aggregator** | `services/h3_aggregator.py` | Hex aggregation (not yet exposed via HTTP) |
| **Leaflet client** | `client/leaflet/app.js` | Map layers, GeoJSON load, SSE updates |

## Anomaly detection (summary)

1. Build a pandas time series from `light_mean` / `light_peak`.
2. **Baselines:** median by hour, day-of-month, day-of-year; global median and std.
3. **Point anomalies:** z-score vs hourly baseline.
4. **Change points:** PELT (`ruptures`) on the mean series.
5. **Collective drops:** sliding window median drop vs global median.
6. **Classification:** coarse labels (`power_outage`, `local_drop`, `flash/impact`, `anomaly`) from candidate types.
7. **Persist:** event at sensor `(lon, lat)` with GeoJSON Feature; publish to Redis.

## Deployment topology

Docker Compose runs four services:

- **db** — PostGIS 15
- **redis** — Redis 7
- **api** — Python 3.11, uvicorn, hot-reload volume on `/app`
- **client** — nginx serving static Leaflet assets

## Known gaps (future work)

- `H3Aggregator` has no API route; client `loadH3()` is a stub.
- Schema bootstrapping uses `create_all` at startup; Alembic is present but not the primary migration path.
- Neighbor-aware outage classification is stubbed (`neighbor_count` always 0).
- Multiple detection candidates can create many events per sensor run (no deduplication).
