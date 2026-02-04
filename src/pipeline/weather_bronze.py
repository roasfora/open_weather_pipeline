import os
import json
from datetime import datetime, timezone
from pathlib import Path

import requests
import pandas as pd
from dotenv import load_dotenv

from src.schemas_weather import WeatherRow


BASE_URL = "https://api.openweathermap.org/data/2.5/forecast"


def fetch_openweather_forecast(api_key: str, lat: float, lon: float, units: str, lang: str) -> dict:
    params = {
        "lat": lat,
        "lon": lon,
        "appid": api_key,
        "units": units,
        "lang": lang,
    }
    response = requests.get(BASE_URL, params=params, timeout=30)

    if response.status_code != 200:
        raise RuntimeError(f"Erro ao chamar OpenWeather ({response.status_code}): {response.text}")

    return response.json()


def forecast_json_to_df(data: dict) -> pd.DataFrame:
    rows = []

    city = data.get("city", {})
    city_name = city.get("name")
    coord = city.get("coord", {})

    for item in data.get("list", []):
        main = item.get("main", {})
        wind = item.get("wind", {})
        weather = item.get("weather", [{}])[0]

        row = {
            "dt": item.get("dt"),
            "dt_iso": item.get("dt_txt"),
            "temp": main.get("temp"),
            "feels_like": main.get("feels_like"),
            "humidity": main.get("humidity"),
            "pressure": main.get("pressure"),
            "wind_speed": wind.get("speed"),
            "weather_main": weather.get("main"),
            "weather_description": weather.get("description"),
            "city_name": city_name,
            "lat": coord.get("lat"),
            "lon": coord.get("lon"),
        }

        # valida cada linha com Pydantic
        WeatherRow(**row)
        rows.append(row)

    return pd.DataFrame(rows)


def save_bronze_outputs(base_dir: Path, timestamp: str, data: dict, df: pd.DataFrame) -> dict:
    raw_dir = base_dir / "raw_json"
    tabular_dir = base_dir / "tabular"
    raw_dir.mkdir(parents=True, exist_ok=True)
    tabular_dir.mkdir(parents=True, exist_ok=True)

    raw_path = raw_dir / f"forecast_{timestamp}.json"
    csv_path = tabular_dir / f"forecast_{timestamp}.csv"
    parquet_path = tabular_dir / f"forecast_{timestamp}.parquet"

    raw_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    df.to_csv(csv_path, index=False, encoding="utf-8")
    df.to_parquet(parquet_path, index=False)

    return {"raw": raw_path, "csv": csv_path, "parquet": parquet_path}


def run_weather_bronze(base_output_dir: Path = Path("data/bronze/openweather")):
    load_dotenv()

    api_key = os.getenv("OPENWEATHER_API_KEY")
    if not api_key:
        raise ValueError("OPENWEATHER_API_KEY não encontrado no .env")

    lat = 38.7223
    lon = -9.1393
    units = "metric"
    lang = "pt"

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")

    data = fetch_openweather_forecast(api_key, lat, lon, units, lang)
    df = forecast_json_to_df(data)
    paths = save_bronze_outputs(base_output_dir, timestamp, data, df)

    print("✅ Pipeline bronze executada com sucesso!")
    print("📄 Raw JSON:", paths["raw"])
    print("📄 CSV:", paths["csv"])
    print("📄 Parquet:", paths["parquet"])
    print("📊 Linhas geradas:", len(df))
