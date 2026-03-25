import h3
from shapely.geometry import shape, mapping, Polygon
from shapely.ops import unary_union
import json
from datetime import datetime
from ..repositories.reading_repo import ReadingRepo

class H3Aggregator:
    def __init__(self, res=7):
        self.res = res
        self.reading_repo = ReadingRepo()

    def points_to_h3_fc(self, points, agg_key="score"):
        buckets = {}
        for p in points:
            h = h3.geo_to_h3(p["lat"], p["lon"], self.res)
            if h not in buckets:
                buckets[h] = {"count": 0, "sum": 0.0}
            buckets[h]["count"] += 1
            buckets[h]["sum"] += p.get(agg_key, 0.0)
        features = []
        for h, v in buckets.items():
            poly = {
                "type": "Feature",
                "geometry": mapping(Polygon([tuple(x) for x in h3.h3_to_geo_boundary(h, geo_json=True)])),
                "properties": {"h3": h, "count": v["count"], "avg": v["sum"]/v["count"]}
            }
            features.append(poly)
        return {"type": "FeatureCollection", "features": features}

    def aggregate_events_to_h3(self, events, start=None, end=None):
        pts = []
        for ev in events:
            try:
                geom = ev.geojson.get("geometry") if ev.geojson else None
                if geom:
                    coords = geom.get("coordinates")
                    lon, lat = coords[0], coords[1]
                    pts.append({"lon": lon, "lat": lat, "score": ev.score})
            except Exception:
                continue
        return self.points_to_h3_fc(pts)
