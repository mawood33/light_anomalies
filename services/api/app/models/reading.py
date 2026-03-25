from sqlalchemy import Column, Integer, ForeignKey, DateTime, Float
from .db import Base
from sqlalchemy.orm import relationship

class Reading(Base):
    __tablename__ = "readings"
    id = Column(Integer, primary_key=True, index=True)
    sensor_id = Column(Integer, nullable=False, index=True)
    ts = Column(DateTime, nullable=False, index=True)
    light_mean = Column(Float, nullable=False)
    light_peak = Column(Float, nullable=False)
