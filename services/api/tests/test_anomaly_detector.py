from datetime import datetime

import pandas as pd

from services.anomaly_detector import AnomalyDetector


def _make_series(means, start=None, freq="5min"):
    start = start or datetime(2026, 1, 1, 12, 0, 0)
    index = pd.date_range(start, periods=len(means), freq=freq)
    return pd.DataFrame({"mean": means, "peak": means}, index=index)


def test_compute_baselines_empty():
    detector = AnomalyDetector()
    assert detector.compute_baselines(_make_series([])) == {}


def test_detect_point_anomalies_finds_spike():
    detector = AnomalyDetector()
    means = [10.0] * 24
    means[12] = 100.0
    df = _make_series(means)
    baselines = detector.compute_baselines(df)
    points = detector.detect_point_anomalies(df, baselines, z_thresh=3.0)
    assert len(points) >= 1
    assert points[0]["type"] == "point"


def test_detect_point_anomalies_empty_df():
    detector = AnomalyDetector()
    df = _make_series([])
    assert detector.detect_point_anomalies(df, {}) == []


def test_classify_event_collective_drop():
    detector = AnomalyDetector()
    candidates = [{"type": "collective_drop"}]
    result = detector.classify_event(None, candidates, neighbors_info={"neighbor_count": 0})
    assert result["type"] == "local_drop"

    result_outage = detector.classify_event(
        None, candidates, neighbors_info={"neighbor_count": 3}
    )
    assert result_outage["type"] == "power_outage"
