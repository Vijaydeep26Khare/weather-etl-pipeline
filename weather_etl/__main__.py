"""Command-line entry point for the weather ETL pipeline."""

import argparse

from weather_etl.pipeline import run_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Fetch and store current weather for a city.")
    parser.add_argument("--city", default="London", help="City to look up (default: London)")
    parser.add_argument("--csv", default="data/weather.csv", help="CSV output path")
    parser.add_argument("--sqlite", default="data/weather.sqlite3", help="SQLite database path")
    args = parser.parse_args()

    record = run_pipeline(args.city, args.csv, args.sqlite)
    print(
        f"Stored weather for {record['city']}, {record['country']} "
        f"at {record['observation_time']}"
    )


if __name__ == "__main__":
    main()
