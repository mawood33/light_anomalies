from fastapi import APIRouter, Query
from datetime import datetime
from typing import Optional
from ..repositories.event_repo import EventRepo
from ..utils.geo import event_to_feature
from fastapi.responses import JSONResponse
from shapely.geometry import box

router = APIRouter()

@router.get("/")
def list_events():
    repo = EventRepo()
    evs = repo.list_by_bbox_time(None)
    return [ {"id": e.id, "start_ts": str(e.start_ts), "end_ts": str(e.end_ts), "score": e.score, "type": e.type} for e in evs ]

@router.get("/geojson")
def events_geojson(start: Optional[datetime] = Query(None), end: Optional[datetime] = Query(None), min_score: float = 0.0):
    repo = EventRepo()
    evs = repo.list_by_bbox_time(None, start, end, min_score=min_score, limit=1000)
    features = [ event_to_feature(e) for e in evs ]
    fc = {"type": "FeatureCollection", "features": features}
    return JSONResponse(content=fc)

@router.post("/ingest")
def ingest_event(payload: dict):
    repo = EventRepo()
    start = payload.get("start_ts")
    end = payload.get("end_ts")
    centroid = payload.get("centroid", [0.0,0.0])
    score = payload.get("score", 0.0)
    typ = payload.get("type", "anomaly")
    meta = payload.get("meta", {})
    geo = payload.get("geojson", None)
    ev = repo.create(start, end, centroid, box(centroid[0]-0.001, centroid[1]-0.001, centroid[0]+0.001, centroid[1]+0.001), score, typ, meta, geo)
    return {"id": ev.id}
