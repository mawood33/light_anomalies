from ..models import reading as reading_model
from ..models.db import SessionLocal
from sqlalchemy import insert

class ReadingRepo:
    def __init__(self, db_session=None):
        self.db = db_session

    def bulk_insert(self, rows):
        if self.db is not None:
            self.db.execute(insert(reading_model.Reading), rows)
            self.db.commit()
            return
        db = SessionLocal()
        try:
            db.execute(insert(reading_model.Reading), rows)
            db.commit()
        finally:
            db.close()

    def get_timeseries(self, sensor_id, start_ts=None, end_ts=None):
        if self.db is not None:
            q = self.db.query(reading_model.Reading).filter(reading_model.Reading.sensor_id == sensor_id).order_by(reading_model.Reading.ts)
            if start_ts:
                q = q.filter(reading_model.Reading.ts >= start_ts)
            if end_ts:
                q = q.filter(reading_model.Reading.ts <= end_ts)
            return q.all()
        db = SessionLocal()
        try:
            q = db.query(reading_model.Reading).filter(reading_model.Reading.sensor_id == sensor_id).order_by(reading_model.Reading.ts)
            if start_ts:
                q = q.filter(reading_model.Reading.ts >= start_ts)
            if end_ts:
                q = q.filter(reading_model.Reading.ts <= end_ts)
            return q.all()
        finally:
            db.close()
