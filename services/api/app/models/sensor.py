from sqlalchemy import Column, Integer, String, Float
from geoalchemy2 import Geometry
from .db import Base

class Sensor(Base):
    __tablename__ = "sensors"
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    lat = Column(Float, nullable=False)
    lon = Column(Float, nullable=False)
    geom = Column(Geometry("POINT", srid=4326))
    sensor_type = Column(String, default="road")
