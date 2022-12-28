"""Transform Open-Meteo responses into a stable observation schema."""

from datetime import datetime, timezone
from typing import Any


FIELDS = (
    "city",
    "country",
    "latitude",
    "longitude",
    "elevation_m",
    "observation_time",
    "fetched_at_utc",
    "temperature_c",
    "relative_humidity_percent",
    "apparent_temperature_c",
    "is_day",
    "precipitation_mm",
    "rain_mm",
    "showers_mm",
    "snowfall_cm",
    "weather_code",
    "cloud_cover_percent",
    "wind_speed_kmh",
    "wind_direction_degrees",
)


def transform_weather(location: dict[str, Any], payload: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize one Open-Meteo current-conditions response."""
    current = payload.get("current")
    if not isinstance(current, dict):
        raise ValueError("Weather response is missing the current conditions object")
    if current.get("time") is None or current.get("temperature_2m") is None:
        raise ValueError("Weather response is missing current time or temperature")

    return {
        "city": location["name"],
        "country": location.get("country", ""),
        "latitude": float(location["latitude"]),
        "longitude": float(location["longitude"]),
        "elevation_m": _optional_float(location.get("elevation")),
        "observation_time": current["time"],
        "fetched_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "temperature_c": float(current["temperature_2m"]),
        "relative_humidity_percent": _optional_float(current.get("relative_humidity_2m")),
        "apparent_temperature_c": _optional_float(current.get("apparent_temperature")),
        "is_day": _optional_int(current.get("is_day")),
        "precipitation_mm": _optional_float(current.get("precipitation")),
        "rain_mm": _optional_float(current.get("rain")),
        "showers_mm": _optional_float(current.get("showers")),
        "snowfall_cm": _optional_float(current.get("snowfall")),
        "weather_code": _optional_int(current.get("weather_code")),
        "cloud_cover_percent": _optional_float(current.get("cloud_cover")),
        "wind_speed_kmh": _optional_float(current.get("wind_speed_10m")),
        "wind_direction_degrees": _optional_float(current.get("wind_direction_10m")),
    }


def _optional_float(value: Any) -> float | None:
    return None if value is None else float(value)


def _optional_int(value: Any) -> int | None:
    return None if value is None else int(value)
