from ..models import reading as reading_model
from ..models.db import SessionLocal
from sqlalchemy import insert
from datetime import datetime

class ReadingRepo:
    def __init__(self, db_session=None):
        self.db = db_session or SessionLocal()

    def bulk_insert(self, rows):
        self.db.execute(
            insert(reading_model.Reading),
            rows
        )
        self.db.commit()

    def get_timeseries(self, sensor_id, start_ts=None, end_ts=None):
        q = self.db.query(reading_model.Reading).filter(reading_model.Reading.sensor_id == sensor_id).order_by(reading_model.Reading.ts)
        if start_ts:
            q = q.filter(reading_model.Reading.ts >= start_ts)
        if end_ts:
            q = q.filter(reading_model.Reading.ts <= end_ts)
        return q.all()
