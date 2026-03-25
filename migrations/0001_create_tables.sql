CREATE EXTENSION IF NOT EXISTS postgis;

CREATE TABLE IF NOT EXISTS sensors (
  id serial PRIMARY KEY,
  name text,
  lat double precision NOT NULL,
  lon double precision NOT NULL,
  geom geometry(POINT,4326),
  sensor_type text
);

CREATE TABLE IF NOT EXISTS readings (
  id serial PRIMARY KEY,
  sensor_id integer NOT NULL,
  ts timestamptz NOT NULL,
  light_mean double precision NOT NULL,
  light_peak double precision NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_readings_sensor_ts ON readings(sensor_id, ts);

CREATE TABLE IF NOT EXISTS events (
  id serial PRIMARY KEY,
  start_ts timestamptz NOT NULL,
  end_ts timestamptz,
  centroid geometry(POINT,4326),
  bbox geometry(POLYGON,4326),
  score double precision,
  type text,
  meta jsonb,
  geojson jsonb
);
