"""Tests for the cleaning rules and the route ranking."""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from aggregate_metrics import top_routes  # noqa: E402
from clean_curate import derive_features, filter_bounds, filter_numeric  # noqa: E402


def test_impossible_fares_and_distances_are_removed():
    df = pd.DataFrame(
        {
            "total_amount": [12.5, 0.0, -3.0, 1000.0, 3950611.6, 20.0, 20.0],
            "trip_distance": [2.0, 2.0, 2.0, 2.0, 2.0, 0.0, 500.0],
        }
    )
    assert filter_numeric(df)["total_amount"].tolist() == [12.5, 1000.0]


def test_trips_outside_new_york_are_removed():
    df = pd.DataFrame(
        {
            "pickup_latitude": [40.75, 0.0],
            "pickup_longitude": [-73.98, 0.0],
            "dropoff_latitude": [40.76, 40.76],
            "dropoff_longitude": [-73.97, -73.97],
        }
    )
    assert len(filter_bounds(df)) == 1


def test_negative_or_longer_than_12h_trips_are_removed():
    start = pd.Timestamp("2016-01-04 08:00")
    df = pd.DataFrame(
        {
            "tpep_pickup_datetime": [start] * 3,
            "tpep_dropoff_datetime": [
                start + pd.Timedelta(minutes=15),
                start - pd.Timedelta(minutes=1),
                start + pd.Timedelta(hours=13),
            ],
        }
    )
    result = derive_features(df)
    assert result["trip_duration_min"].tolist() == [15.0]
    assert result["pickup_hour"].tolist() == [8]


def test_route_ranking_ignores_impossible_fares():
    df = pd.DataFrame(
        {
            "PULocationID": [1, 2, 3],
            "DOLocationID": [1, 2, 3],
            "total_amount": [3950611.6, 80.0, 15.0],
        }
    )
    assert top_routes(df)["avg_fare"].tolist() == [80.0, 15.0]
