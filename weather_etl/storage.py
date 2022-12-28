"""Load normalized observations into CSV and SQLite."""

import csv
import sqlite3
from pathlib import Path
from typing import Any

from weather_etl.transform import FIELDS


class WeatherStore:
    """Persist observations in a de-duplicated CSV and SQLite database."""

    def __init__(self, csv_path: str | Path, sqlite_path: str | Path) -> None:
        self.csv_path = Path(csv_path)
        self.sqlite_path = Path(sqlite_path)

    def save(self, record: dict[str, Any]) -> None:
        self._save_sqlite(record)
        self._save_csv(record)

    def _save_sqlite(self, record: dict[str, Any]) -> None:
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        columns = ", ".join(f'"{field}"' for field in FIELDS)
        placeholders = ", ".join("?" for _ in FIELDS)
        updates = ", ".join(
            f'"{field}" = excluded."{field}"' for field in FIELDS if field not in {"city", "observation_time"}
        )
        sql = (
            f"INSERT INTO weather_observations ({columns}) VALUES ({placeholders}) "
            f"ON CONFLICT(city, observation_time) DO UPDATE SET {updates}"
        )
        values = [record[field] for field in FIELDS]
        with sqlite3.connect(self.sqlite_path) as connection:
            connection.execute(
                "CREATE TABLE IF NOT EXISTS weather_observations ("
                "city TEXT NOT NULL, country TEXT NOT NULL, latitude REAL NOT NULL, longitude REAL NOT NULL, "
                "elevation_m REAL, observation_time TEXT NOT NULL, fetched_at_utc TEXT NOT NULL, "
                "temperature_c REAL NOT NULL, relative_humidity_percent REAL, apparent_temperature_c REAL, "
                "is_day INTEGER, precipitation_mm REAL, rain_mm REAL, showers_mm REAL, snowfall_cm REAL, "
                "weather_code INTEGER, cloud_cover_percent REAL, wind_speed_kmh REAL, "
                "wind_direction_degrees REAL, UNIQUE(city, observation_time))"
            )
            connection.execute(sql, values)

    def _save_csv(self, record: dict[str, Any]) -> None:
        self.csv_path.parent.mkdir(parents=True, exist_ok=True)
        existing = self.csv_path.exists() and self.csv_path.stat().st_size > 0
        if existing:
            with self.csv_path.open(newline="", encoding="utf-8") as source:
                if any(
                    row.get("city") == str(record["city"])
                    and row.get("observation_time") == str(record["observation_time"])
                    for row in csv.DictReader(source)
                ):
                    return
        with self.csv_path.open("a", newline="", encoding="utf-8") as destination:
            writer = csv.DictWriter(destination, fieldnames=FIELDS)
            if not existing:
                writer.writeheader()
            writer.writerow(record)
