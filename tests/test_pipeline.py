"""Tests for transformation, pipeline orchestration, and persistence."""

import csv
import sqlite3
import tempfile
import unittest
from pathlib import Path

from weather_etl.pipeline import run_pipeline
from weather_etl.transform import transform_weather


LOCATION = {
    "name": "Testville",
    "country": "Example",
    "latitude": 12.5,
    "longitude": -45.25,
    "elevation": 42,
}
WEATHER = {
    "current": {
        "time": "2026-01-02T03:00",
        "temperature_2m": 17.2,
        "relative_humidity_2m": 63,
        "apparent_temperature": 16.8,
        "is_day": 1,
        "precipitation": 0.1,
        "rain": 0.1,
        "showers": 0,
        "snowfall": 0,
        "weather_code": 2,
        "cloud_cover": 20,
        "wind_speed_10m": 8.4,
        "wind_direction_10m": 180,
    }
}


class FakeClient:
    def geocode(self, city: str) -> dict:
        self.requested_city = city
        return LOCATION

    def current_weather(self, latitude: float, longitude: float) -> dict:
        self.coordinates = (latitude, longitude)
        return WEATHER


class TransformTests(unittest.TestCase):
    def test_transforms_units_and_location(self) -> None:
        result = transform_weather(LOCATION, WEATHER)
        self.assertEqual(result["city"], "Testville")
        self.assertEqual(result["temperature_c"], 17.2)
        self.assertEqual(result["wind_speed_kmh"], 8.4)
        self.assertEqual(result["observation_time"], "2026-01-02T03:00")
        self.assertIsNotNone(result["fetched_at_utc"])

    def test_rejects_missing_current_conditions(self) -> None:
        with self.assertRaisesRegex(ValueError, "current conditions"):
            transform_weather(LOCATION, {})


class PipelineTests(unittest.TestCase):
    def test_pipeline_persists_observation_to_csv_and_sqlite(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            client = FakeClient()
            record = run_pipeline(" Testville ", root / "out" / "weather.csv", root / "out" / "weather.db", client)

            self.assertEqual(client.requested_city, "Testville")
            self.assertEqual(client.coordinates, (12.5, -45.25))
            with (root / "out" / "weather.csv").open(newline="", encoding="utf-8") as source:
                rows = list(csv.DictReader(source))
            self.assertEqual(len(rows), 1)
            self.assertEqual(rows[0]["temperature_c"], "17.2")

            with sqlite3.connect(root / "out" / "weather.db") as connection:
                rows = connection.execute(
                    "SELECT city, temperature_c FROM weather_observations"
                ).fetchall()
            self.assertEqual(rows, [("Testville", 17.2)])
            self.assertEqual(record["city"], "Testville")

    def test_same_observation_is_not_duplicated_in_csv(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            client = FakeClient()
            for _ in range(2):
                run_pipeline("Testville", root / "weather.csv", root / "weather.db", client)
            with (root / "weather.csv").open(newline="", encoding="utf-8") as source:
                rows = list(csv.DictReader(source))
            self.assertEqual(len(rows), 1)


if __name__ == "__main__":
    unittest.main()
