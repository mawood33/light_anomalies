from pydantic import BaseModel
from typing import Optional

class SensorIn(BaseModel):
    id: Optional[int]
    name: Optional[str]
    lat: float
    lon: float
    sensor_type: Optional[str] = "road"

class SensorOut(BaseModel):
    id: int
    name: Optional[str]
    lat: float
    lon: float
    sensor_type: Optional[str]
    class Config:
        orm_mode = True
