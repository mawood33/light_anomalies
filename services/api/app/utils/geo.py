from shapely.geometry import mapping, Point, box
from geoalchemy2.shape import to_shape
import json

def point_geojson(lon, lat, props=None):
    p = Point(lon, lat)
    f = {
        "type": "Feature",
        "geometry": mapping(p),
        "properties": props or {}
    }
    return f

def event_to_feature(ev):
    return ev.geojson if ev.geojson else {
        "type": "Feature",
        "geometry": mapping(to_shape(ev.centroid)),
        "properties": {
            "id": ev.id,
            "start_ts": str(ev.start_ts),
            "end_ts": str(ev.end_ts) if ev.end_ts else None,
            "score": ev.score,
            "type": ev.type,
            "meta": ev.meta
        }
    }
