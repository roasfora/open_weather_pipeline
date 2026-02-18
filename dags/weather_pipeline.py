from __future__ import annotations

import os
import subprocess
from datetime import datetime

import pendulum
from airflow import DAG
from airflow.decorators import task

from src.pipeline.weather_bronze import run_weather_bronze
from tools.load_bronze_csv import load_csv_to_bronze

TZ = pendulum.timezone("Europe/Lisbon")

BRONZE_OUTPUT_DIR = os.getenv("BRONZE_OUTPUT_DIR", "/usr/local/airflow/data/bronze/openweather")
DBT_PROJECT_DIR = os.getenv("DBT_PROJECT_DIR", "/usr/local/airflow/weather_dbt")
DBT_PROFILES_DIR = os.getenv("DBT_PROFILES_DIR", "/usr/local/airflow/weather_dbt")


def run_cmd(cmd: list[str]) -> None:
    """Run a command and fail the task if it fails."""
    proc = subprocess.run(cmd, capture_output=True, text=True)
    if proc.returncode != 0:
        raise RuntimeError(
            f"Command failed: {' '.join(cmd)}\n\nSTDOUT:\n{proc.stdout}\n\nSTDERR:\n{proc.stderr}"
        )


with DAG(
    dag_id="weather_openweather_dbt_pipeline",
    start_date=datetime(2026, 2, 1, tzinfo=TZ),
    schedule="0 */3 * * *",  # every 3 hours
    catchup=False,
    tags=["weather", "bronze", "dbt"],
) as dag:

    @task
    def bronze_fetch() -> dict:
        # Returns dict with csv_path/timestamp etc.
        return run_weather_bronze(base_output_dir=BRONZE_OUTPUT_DIR)

    @task
    def load_to_postgres(bronze: dict) -> dict:
        csv_path = bronze["csv_path"]
        ingest_batch_id = bronze["timestamp"]  # re-use timestamp as batch id
        return load_csv_to_bronze(csv_path=csv_path, ingest_batch_id=ingest_batch_id)

    @task
    def dbt_run() -> None:
        run_cmd(["dbt", "run", "--project-dir", DBT_PROJECT_DIR, "--profiles-dir", DBT_PROFILES_DIR])

    @task
    def dbt_test() -> None:
        run_cmd(["dbt", "test", "--project-dir", DBT_PROJECT_DIR, "--profiles-dir", DBT_PROFILES_DIR])

    bronze = bronze_fetch()
    loaded = load_to_postgres(bronze)
    loaded >> dbt_run() >> dbt_test()
