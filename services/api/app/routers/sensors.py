from fastapi import APIRouter, Depends, BackgroundTasks
from ..schemas.reading import ReadingIn
from ..repositories.reading_repo import ReadingRepo
from ..services.anomaly_detector import AnomalyDetector
from typing import List
from ..repositories.sensor_repo import SensorRepo
from ..schemas.sensor import SensorIn, SensorOut

router = APIRouter()

@router.post("/data", status_code=201)
def ingest_readings(rows: List[ReadingIn], background: BackgroundTasks):
    repo = ReadingRepo()
    db_rows = []
    for r in rows:
        db_rows.append({"sensor_id": r.sensor_id, "ts": r.timestamp, "light_mean": r.light_mean, "light_peak": r.light_peak})
    repo.bulk_insert(db_rows)
    detector = AnomalyDetector()
    sensor_ids = list({r.sensor_id for r in rows})
    for sid in sensor_ids:
        background.add_task(detector.run_for_sensor, sid)
    return {"ingested": len(db_rows), "sensors": sensor_ids}

@router.post("/", response_model=SensorOut)
def upsert_sensor(s: SensorIn):
    repo = SensorRepo()
    saved = repo.upsert(s)
    return saved

@router.get("/", response_model=list)
def list_sensors():
    repo = SensorRepo()
    return repo.list_all()
