from utils.geo import point_geojson


def test_point_geojson_coordinates_and_properties():
    feature = point_geojson(-122.4194, 37.7749, props={"sensor_id": 1, "score": 2.5})
    assert feature["type"] == "Feature"
    assert feature["geometry"]["type"] == "Point"
    assert feature["geometry"]["coordinates"] == [-122.4194, 37.7749]
    assert feature["properties"]["sensor_id"] == 1
    assert feature["properties"]["score"] == 2.5
