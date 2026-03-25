from pydantic import BaseModel
from datetime import datetime

class ReadingIn(BaseModel):
    sensor_id: int
    timestamp: datetime
    light_mean: float
    light_peak: float
