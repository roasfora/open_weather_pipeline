import os
import csv
from datetime import datetime, timezone
from pathlib import Path

import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv


# ----------------------------
# Config
# ----------------------------
load_dotenv()

DB_URL = os.getenv("RENDER_DATABASE_URL")
if not DB_URL:
    raise ValueError("Missing RENDER_DATABASE_URL in .env")

CSV_PATH = Path(r"data/bronze/openweather/tabular/forecast_20260130T181742Z.csv")

SCHEMA = "bronze"
TABLE = "openweather_forecast"

# A "batch id" helps you track each pipeline run
INGEST_BATCH_ID = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def main():
    if not CSV_PATH.exists():
        raise FileNotFoundError(f"CSV not found: {CSV_PATH}")

    conn = psycopg2.connect(DB_URL)
    conn.autocommit = False

    try:
        with conn.cursor() as cur:
            # 1) schema + table
            cur.execute(sql.SQL("CREATE SCHEMA IF NOT EXISTS {}").format(sql.Identifier(SCHEMA)))

            cur.execute(sql.SQL("""
                CREATE TABLE IF NOT EXISTS {}.{} (
                    dt BIGINT,
                    dt_iso TIMESTAMP,
                    temp DOUBLE PRECISION,
                    feels_like DOUBLE PRECISION,
                    humidity INTEGER,
                    pressure INTEGER,
                    wind_speed DOUBLE PRECISION,
                    weather_main TEXT,
                    weather_description TEXT,
                    city_name TEXT,
                    lat DOUBLE PRECISION,
                    lon DOUBLE PRECISION,

                    -- ingestion metadata (very useful later)
                    ingest_batch_id TEXT NOT NULL,
                    ingested_at_utc TIMESTAMP NOT NULL DEFAULT (NOW() AT TIME ZONE 'UTC')
                )
            """).format(sql.Identifier(SCHEMA), sql.Identifier(TABLE)))

            # Optional but recommended: index for later queries
            cur.execute(sql.SQL("""
                CREATE INDEX IF NOT EXISTS {} ON {}.{} (city_name, dt)
            """).format(
                sql.Identifier(f"idx_{TABLE}_city_dt"),
                sql.Identifier(SCHEMA),
                sql.Identifier(TABLE)
            ))

            # 2) load CSV to a temp table using COPY
            # We'll COPY into a staging temp table that matches the CSV columns,
            # then insert into the real table with metadata.
            cur.execute(sql.SQL("""
                CREATE TEMP TABLE tmp_forecast (
                    dt BIGINT,
                    dt_iso TIMESTAMP,
                    temp DOUBLE PRECISION,
                    feels_like DOUBLE PRECISION,
                    humidity INTEGER,
                    pressure INTEGER,
                    wind_speed DOUBLE PRECISION,
                    weather_main TEXT,
                    weather_description TEXT,
                    city_name TEXT,
                    lat DOUBLE PRECISION,
                    lon DOUBLE PRECISION
                ) ON COMMIT DROP
            """))

            with open(CSV_PATH, "r", encoding="utf-8", newline="") as f:
                # COPY expects the same column order as the CSV header
                cur.copy_expert("""
                    COPY tmp_forecast
                    FROM STDIN WITH (FORMAT CSV, HEADER TRUE)
                """, f)

            # 3) insert into bronze table + add metadata
            cur.execute(sql.SQL("""
                INSERT INTO {}.{} (
                    dt, dt_iso, temp, feels_like, humidity, pressure, wind_speed,
                    weather_main, weather_description, city_name, lat, lon,
                    ingest_batch_id
                )
                SELECT
                    dt, dt_iso, temp, feels_like, humidity, pressure, wind_speed,
                    weather_main, weather_description, city_name, lat, lon,
                    %s
                FROM tmp_forecast
            """).format(sql.Identifier(SCHEMA), sql.Identifier(TABLE)), [INGEST_BATCH_ID])

            # 4) quick count to show result
            cur.execute(sql.SQL("SELECT COUNT(*) FROM {}.{} WHERE ingest_batch_id = %s")
                        .format(sql.Identifier(SCHEMA), sql.Identifier(TABLE)),
                        [INGEST_BATCH_ID])
            inserted = cur.fetchone()[0]

        conn.commit()
        print("✅ Bronze load completed")
        print("CSV:", CSV_PATH)
        print("Target:", f"{SCHEMA}.{TABLE}")
        print("ingest_batch_id:", INGEST_BATCH_ID)
        print("Inserted rows:", inserted)

    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


if __name__ == "__main__":
    main()
