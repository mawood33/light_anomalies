from sqlalchemy import Column, Integer, String, Float, DateTime, JSON
from geoalchemy2 import Geometry
from .db import Base

class Event(Base):
    __tablename__ = "events"
    id = Column(Integer, primary_key=True, index=True)
    start_ts = Column(DateTime, nullable=False)
    end_ts = Column(DateTime, nullable=True)
    centroid = Column(Geometry("POINT", srid=4326))
    bbox = Column(Geometry("POLYGON", srid=4326))
    score = Column(Float, default=0.0)
    type = Column(String)
    meta = Column(JSON)
    geojson = Column(JSON)
