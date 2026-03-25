from ..models import event as event_model
from ..models.db import SessionLocal
from shapely.geometry import mapping, Point, box
from geoalchemy2.shape import from_shape
from datetime import datetime

class EventRepo:
    def __init__(self, db_session=None):
        self.db = db_session or SessionLocal()

    def create(self, start_ts, end_ts, geom_centroid, bbox_polygon, score, typ, meta, geojson):
        ev = event_model.Event()
        ev.start_ts = start_ts
        ev.end_ts = end_ts
        ev.centroid = from_shape(Point(geom_centroid[0], geom_centroid[1]), srid=4326)
        ev.bbox = from_shape(bbox_polygon, srid=4326)
        ev.score = score
        ev.type = typ
        ev.meta = meta
        ev.geojson = geojson
        self.db.add(ev)
        self.db.commit()
        self.db.refresh(ev)
        return ev

    def list_by_bbox_time(self, bbox, start_ts=None, end_ts=None, min_score=0.0, limit=1000):
        q = self.db.query(event_model.Event)
        if start_ts:
            q = q.filter(event_model.Event.end_ts >= start_ts)
        if end_ts:
            q = q.filter(event_model.Event.start_ts <= end_ts)
        q = q.filter(event_model.Event.score >= min_score)
        return q.limit(limit).all()
