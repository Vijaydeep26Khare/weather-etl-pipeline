"""Orchestrate the extract-transform-load stages."""

from pathlib import Path
from typing import Any

from weather_etl.client import WeatherClient
from weather_etl.storage import WeatherStore
from weather_etl.transform import transform_weather


def run_pipeline(
    city: str,
    csv_path: str | Path = "data/weather.csv",
    sqlite_path: str | Path = "data/weather.sqlite3",
    client: WeatherClient | None = None,
) -> dict[str, Any]:
    """Fetch, normalize, and persist the latest observation for a city."""
    if not city.strip():
        raise ValueError("City must not be empty")
    api = client or WeatherClient()
    location = api.geocode(city.strip())
    payload = api.current_weather(location["latitude"], location["longitude"])
    record = transform_weather(location, payload)
    WeatherStore(csv_path, sqlite_path).save(record)
    return record
