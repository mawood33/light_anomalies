from ..models import sensor as sensor_model
from ..models.db import SessionLocal
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

class SensorRepo:
    def __init__(self, db_session=None):
        self.db = db_session

    def get(self, sensor_id):
        db = self.db or SessionLocal()
        try:
            return db.get(sensor_model.Sensor, sensor_id)
        finally:
            if self.db is None:
                db.close()

    def list_all(self, limit=1000):
        db = self.db or SessionLocal()
        try:
            return db.query(sensor_model.Sensor).limit(limit).all()
        finally:
            if self.db is None:
                db.close()

    def upsert(self, sensor_in):
        db = self.db or SessionLocal()
        try:
            s = None
            if getattr(sensor_in, "id", None):
                s = db.get(sensor_model.Sensor, sensor_in.id)
            if not s:
                s = sensor_model.Sensor()
            s.name = getattr(sensor_in, "name", None)
            s.lat = sensor_in.lat
            s.lon = sensor_in.lon
            s.sensor_type = getattr(sensor_in, "sensor_type", "road")
            s.geom = from_shape(Point(sensor_in.lon, sensor_in.lat), srid=4326)
            db.add(s)
            db.commit()
            db.refresh(s)
            return s
        finally:
            if self.db is None:
                db.close()
