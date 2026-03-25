#!/usr/bin/env python3
import os
import sys
from datetime import datetime
sys.path.append("/app")
from app.models.db import SessionLocal
from app.models.sensor import Sensor
from geoalchemy2.shape import from_shape
from shapely.geometry import Point

def main():
    db = SessionLocal()
    sensors = [
        {"name":"Road A1","lat":37.7749,"lon":-122.4194,"sensor_type":"road"},
        {"name":"Road A2","lat":37.7755,"lon":-122.4180,"sensor_type":"road"},
        {"name":"Road A3","lat":37.7760,"lon":-122.4165,"sensor_type":"road"},
        {"name":"Airport Runway","lat":37.6213,"lon":-122.3790,"sensor_type":"facility"},
        {"name":"Facility X","lat":37.7800,"lon":-122.4200,"sensor_type":"facility"}
    ]
    for s in sensors:
        obj = Sensor()
        obj.name = s["name"]
        obj.lat = s["lat"]
        obj.lon = s["lon"]
        obj.sensor_type = s["sensor_type"]
        obj.geom = from_shape(Point(s["lon"], s["lat"]), srid=4326)
        db.add(obj)
    db.commit()
    print("Inserted sample sensors")

if __name__ == "__main__":
    main()
