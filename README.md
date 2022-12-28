# Weather ETL Pipeline

**Project 1** is a small, dependency-free Python ETL pipeline that fetches current weather observations from the [Open-Meteo APIs](https://open-meteo.com/), normalizes them, and loads them into CSV and SQLite.

## Features

- Resolves a city name to coordinates using Open-Meteo geocoding.
- Fetches current conditions and normalizes units and field names.
- Loads observations to an append-only CSV and an upserted SQLite table.
- Includes unit tests with no network calls or third-party dependencies.
- Runs daily through GitHub Actions and can also be started manually.

## Requirements

- Python 3.10+
- Internet access for Open-Meteo; no API key required.

## Run locally

```bash
python -m weather_etl --city London
```

Choose output paths if desired:

```bash
python -m weather_etl --city "San Francisco" --csv data/weather.csv --sqlite data/weather.sqlite3
```

The CSV and SQLite database are created under `data/` by default. City matching uses the first result returned by Open-Meteo; pass a distinctive city name when needed.

## Test

```bash
python -m unittest discover -s tests -v
```

## GitHub Actions

The `Weather ETL` workflow runs daily at 06:00 UTC and supports manual runs with a city input. It uploads the generated CSV and SQLite database as a workflow artifact; it does not commit generated data to the repository.

## Data fields

Each observation includes city and country, coordinates, elevation, observation and fetch timestamps, temperature and apparent temperature (°C), relative humidity and cloud cover (%), precipitation/rain/showers (mm), snowfall (cm), weather code, day/night flag, and wind speed (km/h) and direction (degrees).

Weather data is provided by Open-Meteo. See its [terms and attribution](https://open-meteo.com/en/terms).
