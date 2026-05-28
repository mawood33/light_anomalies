import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import ruptures as rpt
from sklearn.ensemble import IsolationForest
from ..repositories.reading_repo import ReadingRepo
from ..repositories.event_repo import EventRepo
from ..repositories.sensor_repo import SensorRepo
from ..utils.geo import point_geojson
import asyncio
import json
import os
import aioredis
from shapely.geometry import Point, box

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

class AnomalyDetector:
    def __init__(self):
        self.reading_repo = ReadingRepo()
        self.event_repo = EventRepo()
        self.sensor_repo = SensorRepo()
        self.redis = None

    async def _get_redis(self):
        if not self.redis:
            self.redis = await aioredis.from_url(REDIS_URL)
        return self.redis

    def _df_from_readings(self, readings):
        rows = []
        for r in readings:
            rows.append({
                "ts": r.ts,
                "mean": r.light_mean,
                "peak": r.light_peak
            })
        if not rows:
            return pd.DataFrame(columns=["ts","mean","peak"]).set_index("ts")
        df = pd.DataFrame(rows).set_index("ts").sort_index()
        df.index = pd.to_datetime(df.index)
        return df

    def compute_baselines(self, df):
        if df.empty:
            return {}
        df = df.copy()
        df["hour"] = df.index.hour
        df["day"] = df.index.day
        df["doy"] = df.index.dayofyear
        day_baseline = df.groupby("hour")["mean"].median().to_dict()
        month_baseline = df.groupby("day")["mean"].median().to_dict()
        year_baseline = df.groupby("doy")["mean"].median().to_dict()
        global_med = df["mean"].median()
        global_std = df["mean"].std() if df["mean"].std() > 0 else 1.0
        return {
            "day": day_baseline,
            "month": month_baseline,
            "year": year_baseline,
            "global_med": global_med,
            "global_std": global_std
        }

    def detect_point_anomalies(self, df, baselines, z_thresh=3.0):
        if df.empty:
            return []
        res = []
        df = df.copy()
        df["expected"] = df.index.hour.map(lambda h: baselines["day"].get(h, baselines["global_med"]))
        df["resid"] = df["mean"] - df["expected"]
        df["z"] = df["resid"] / baselines["global_std"]
        spikes = df[np.abs(df["z"]) >= z_thresh]
        for ts, row in spikes.iterrows():
            res.append({"ts": ts, "type": "point", "z": float(row["z"]), "mean": float(row["mean"]), "peak": float(row["peak"])})
        return res

    def detect_change_points(self, df, model="l2", pen=3):
        if df.empty or len(df) < 10:
            return []
        arr = df["mean"].values
        algo = rpt.Pelt(model=model).fit(arr)
        bkps = algo.predict(pen=pen)
        cps = []
        for b in bkps:
            if b < len(arr):
                cps.append(df.index[b])
        return cps

    def detect_collective(self, df, window_minutes=30, drop_pct=0.5):
        if df.empty:
            return []
        res = []
        window = timedelta(minutes=window_minutes)
        for i in range(len(df)):
            ts = df.index[i]
            window_df = df[(df.index >= ts) & (df.index < ts + window)]
            if window_df.empty:
                continue
            mean_ratio = window_df["mean"].median() / (df["mean"].median() if df["mean"].median()>0 else 1)
            if mean_ratio <= (1 - drop_pct):
                res.append({"start": ts, "end": window_df.index[-1], "type": "collective_drop", "ratio": float(mean_ratio)})
        return res

    def classify_event(self, sensor, candidates, neighbors_info=None):
        if not candidates:
            return None
        for c in candidates:
            if c.get("type") == "collective_drop":
                return {"type": "power_outage" if (neighbors_info and neighbors_info.get("neighbor_count",0)>=3) else "local_drop", "confidence": 0.8}
        for c in candidates:
            if c.get("type") == "point" and abs(c.get("z",0))>6:
                return {"type": "flash/impact", "confidence": 0.7}
        return {"type": "anomaly", "confidence": 0.4}

    async def run_for_sensor(self, sensor_id):
        readings = self.reading_repo.get_timeseries(sensor_id)
        df = self._df_from_readings(readings)
        baselines = self.compute_baselines(df)
        point = self.detect_point_anomalies(df, baselines)
        cps = self.detect_change_points(df)
        collective = self.detect_collective(df)
        candidates = point + [{"ts": t, "type": "changepoint"} for t in cps] + collective
        if not candidates:
            return []
        classification = self.classify_event(None, candidates, neighbors_info={"neighbor_count":0})
        sensor = self.sensor_repo.get(sensor_id)
        centroid = (sensor.lon, sensor.lat) if sensor else (0.0, 0.0)
        events = []
        for c in candidates:
            start = c.get("start") or c.get("ts") or df.index[0]
            end = c.get("end") or c.get("ts") or df.index[-1]
            score = abs(c.get("z",0)) if c.get("z") else 0.5
            bbox = box(centroid[0]-0.0001, centroid[1]-0.0001, centroid[0]+0.0001, centroid[1]+0.0001)
            geo = point_geojson(centroid[0], centroid[1], props={"sensor_id": sensor_id, "score": score, "type": classification["type"], "confidence": classification["confidence"]})
            ev = self.event_repo.create(start, end, centroid, bbox, score, classification["type"], {"c": c}, geo)
            events.append(ev)
            try:
                r = await self._get_redis()
                await r.publish("events", json.dumps({"event": {"id": ev.id, "score": ev.score, "type": ev.type, "geojson": ev.geojson}}))
            except Exception:
                pass
        return events
