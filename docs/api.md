# API reference

Base URL (local Docker): `http://localhost:8000`

Interactive docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Health

### `GET /health`

Liveness probe. Does not check dependencies.

**Response `200`**

```json
{"status": "ok"}
```

### `GET /health/ready`

Readiness probe. Pings PostgreSQL and Redis.

**Response `200`** when both are reachable:

```json
{
  "status": "ready",
  "checks": {"database": true, "redis": true}
}
```

**Response `503`** when any check fails:

```json
{
  "status": "not_ready",
  "checks": {"database": false, "redis": true}
}
```

---

## Sensors

### `POST /sensors/data`

Ingest one or more readings. Runs anomaly detection in a background task per distinct `sensor_id`.

**Request body:** JSON array

```json
[
  {
    "sensor_id": 1,
    "timestamp": "2026-03-17T00:00:00Z",
    "light_mean": 12.4,
    "light_peak": 24.1
  }
]
```

**Response `201`**

```json
{"ingested": 1, "sensors": [1]}
```

### `POST /sensors/`

Create or update a sensor (optional `id` for update).

```json
{
  "name": "Road A1",
  "lat": 37.7749,
  "lon": -122.4194,
  "sensor_type": "road"
}
```

### `GET /sensors/`

List sensors (up to repository default limit).

---

## Events

### `GET /events/`

JSON list of events (summary fields).

### `GET /events/geojson`

GeoJSON `FeatureCollection` for the map.

| Query param | Type | Description |
|-------------|------|-------------|
| `start` | datetime | Filter: `end_ts >= start` |
| `end` | datetime | Filter: `start_ts <= end` |
| `min_score` | float | Minimum score (default `0.0`) |

Limit: 1000 features (repository default).

### `POST /events/ingest`

Manually create an event (testing or external pipelines).

```json
{
  "start_ts": "2026-03-17T00:00:00Z",
  "end_ts": "2026-03-17T01:00:00Z",
  "centroid": [-122.4194, 37.7749],
  "score": 3.5,
  "type": "anomaly",
  "meta": {},
  "geojson": null
}
```

`centroid` is `[lon, lat]`.

---

## Stream

### `GET /stream/events`

Server-Sent Events stream of new anomalies. Subscribes to Redis channel `events`.

Each message is a line:

```text
data: {"event": {"id": 1, "score": 3.0, "type": "anomaly", "geojson": {...}}}

```

The Leaflet client parses `payload.event.geojson` and adds it to the map layer.

---

## Error handling

Most endpoints return standard FastAPI validation errors (`422`) for malformed bodies. Readiness returns `503` when dependencies are down; other routes may return `500` if the database is unavailable.
