#!/usr/bin/env python3
import sys, os
import random
from datetime import datetime, timedelta
sys.path.append("/app")
from app.models.db import SessionLocal
from app.models.reading import Reading
from sqlalchemy import insert
import math

def generate_base(ts):
    hour = ts.hour + ts.minute/60.0
    base = 10 + 6 * math.sin((hour/24.0)*2*math.pi)
    noise = random.normalvariate(0, 0.5)
    peak = base + random.random()*2
    return max(0.0, base+noise), max(0.0, peak)

def main():
    db = SessionLocal()
    sensors = db.execute("SELECT id FROM sensors").fetchall()
    sensor_ids = [r[0] for r in sensors]
    if not sensor_ids:
        print("No sensors found; run load_sample_sensors.py first")
        return
    start = datetime.utcnow() - timedelta(days=7)
    rows = []
    for sid in sensor_ids:
        ts = start
        for i in range(7*24*12):
            m,p = generate_base(ts)
            if sid == sensor_ids[0] and (start + timedelta(days=3)) <= ts < (start + timedelta(days=3, hours=4)):
                m = m * 0.1
                p = p * 0.1
            if sid == sensor_ids[3] and (ts.hour in (6,18) and ts.minute==0):
                p = p + 20
                m = m + 6
            if sid in sensor_ids[:3]:
                convoy_center = start + timedelta(days=4, hours=20)
                lag = sensor_ids.index(sid)*2
                if convoy_center + timedelta(minutes=lag*5) <= ts < convoy_center + timedelta(minutes=(lag+3)*5):
                    p += 30
                    m += 10
            rows.append({"sensor_id": sid, "ts": ts, "light_mean": round(m,3), "light_peak": round(p,3)})
            ts = ts + timedelta(minutes=5)
    chunk = []
    cnt = 0
    from app.models.reading import Reading
    from sqlalchemy import insert
    for r in rows:
        chunk.append(r)
        if len(chunk)>=1000:
            db.execute(insert(Reading), chunk)
            db.commit()
            cnt += len(chunk)
            chunk = []
    if chunk:
        db.execute(insert(Reading), chunk)
        db.commit()
        cnt += len(chunk)
    print(f"Inserted {cnt} readings")

if __name__ == "__main__":
    main()
