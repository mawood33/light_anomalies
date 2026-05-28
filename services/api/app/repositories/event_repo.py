from ..models import event as event_model
from ..models.db import SessionLocal
from shapely.geometry import Point
from geoalchemy2.shape import from_shape

class EventRepo:
    def __init__(self, db_session=None):
        self.db = db_session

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
        db = self.db or SessionLocal()
        try:
            db.add(ev)
            db.commit()
            db.refresh(ev)
        finally:
            if self.db is None:
                db.close()
        return ev

    def list_by_bbox_time(self, bbox, start_ts=None, end_ts=None, min_score=0.0, limit=1000):
        db = self.db or SessionLocal()
        try:
            q = db.query(event_model.Event)
            if start_ts:
                q = q.filter(event_model.Event.end_ts >= start_ts)
            if end_ts:
                q = q.filter(event_model.Event.start_ts <= end_ts)
            q = q.filter(event_model.Event.score >= min_score)
            return q.limit(limit).all()
        finally:
            if self.db is None:
                db.close()
