from pathlib import Path
import pandas as pd
import pytest

from src.pipeline.weather_bronze import forecast_json_to_df, save_bronze_outputs, run_weather_bronze


FAKE_RESPONSE = {
    "city": {"name": "Lisbon", "coord": {"lat": 38.7223, "lon": -9.1393}},
    "list": [
        {
            "dt": 1700000000,
            "dt_txt": "2026-01-31 12:00:00",
            "main": {"temp": 12.3, "feels_like": 11.0, "humidity": 80, "pressure": 1012},
            "wind": {"speed": 3.4},
            "weather": [{"main": "Rain", "description": "chuva fraca"}],
        },
        {
            "dt": 1700003600,
            "dt_txt": "2026-01-31 15:00:00",
            "main": {"temp": 13.1, "feels_like": 12.0, "humidity": 75, "pressure": 1010},
            "wind": {"speed": 4.1},
            "weather": [{"main": "Clouds", "description": "nublado"}],
        },
    ],
}


def test_forecast_json_to_df_has_expected_columns():
    df = forecast_json_to_df(FAKE_RESPONSE)

    expected_cols = {
        "dt", "dt_iso", "temp", "feels_like", "humidity", "pressure",
        "wind_speed", "weather_main", "weather_description", "city_name", "lat", "lon"
    }
    assert expected_cols.issubset(set(df.columns))
    assert len(df) == 2


def test_save_bronze_outputs_creates_files(tmp_path: Path):
    df = forecast_json_to_df(FAKE_RESPONSE)
    paths = save_bronze_outputs(tmp_path, "TESTTS", FAKE_RESPONSE, df)

    assert paths["raw"].exists()
    assert paths["csv"].exists()
    assert paths["parquet"].exists()

    # sanity check: csv não vazio
    df2 = pd.read_csv(paths["csv"])
    assert len(df2) == 2


def test_run_weather_bronze_uses_mocked_request(monkeypatch, tmp_path: Path):
    # 1) garante API key “fake” no ambiente
    monkeypatch.setenv("OPENWEATHER_API_KEY", "FAKE_KEY")

    # 2) mock do requests.get dentro do módulo
    class FakeResp:
        status_code = 200
        text = "ok"
        def json(self):
            return FAKE_RESPONSE

    import src.pipeline.weather_bronze as wb
    monkeypatch.setattr(wb.requests, "get", lambda *args, **kwargs: FakeResp())

    # 3) roda pipeline apontando output para tmp_path
    wb.run_weather_bronze(base_output_dir=tmp_path)

    # 4) verifica se salvou algo
    assert (tmp_path / "raw_json").exists()
    assert (tmp_path / "tabular").exists()
    assert len(list((tmp_path / "tabular").glob("*.csv"))) == 1
