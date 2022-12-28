"""Open-Meteo API client using only the Python standard library."""

import json
from urllib.parse import urlencode
from urllib.request import urlopen

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"
CURRENT_FIELDS = (
    "temperature_2m,relative_humidity_2m,apparent_temperature,is_day,"
    "precipitation,rain,showers,snowfall,weather_code,cloud_cover,"
    "wind_speed_10m,wind_direction_10m"
)


class WeatherClient:
    """Fetch locations and current conditions from Open-Meteo."""

    def __init__(self, timeout: float = 30) -> None:
        self.timeout = timeout

    def geocode(self, city: str) -> dict:
        query = urlencode({"name": city, "count": 1, "language": "en", "format": "json"})
        payload = self._get_json(f"{GEOCODING_URL}?{query}")
        results = payload.get("results") or []
        if not results:
            raise ValueError(f"No location found for city: {city}")
        return results[0]

    def current_weather(self, latitude: float, longitude: float) -> dict:
        query = urlencode(
            {
                "latitude": latitude,
                "longitude": longitude,
                "current": CURRENT_FIELDS,
                "timezone": "UTC",
            }
        )
        return self._get_json(f"{FORECAST_URL}?{query}")

    def _get_json(self, url: str) -> dict:
        with urlopen(url, timeout=self.timeout) as response:
            return json.loads(response.read().decode("utf-8"))
