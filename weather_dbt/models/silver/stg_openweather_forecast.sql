with source as (

    select *
    from bronze.openweather_forecast

),

typed as (

    select
        -- ingestion metadata
        ingest_batch_id,
        ingested_at_utc,

        -- location
        city_name,
        lat::double precision as lat,
        lon::double precision as lon,

        -- time (important)
        dt::bigint as dt,
        dt_iso::timestamp as forecast_time_utc,

        -- measures (normalized names)
        temp::double precision as temp_c,
        feels_like::double precision as feels_like_c,
        humidity::int as humidity,
        pressure::int as pressure,
        wind_speed::double precision as wind_speed_ms,

        -- weather
        weather_main,
        weather_description,

        -- simple derived flags
        (lower(weather_main) = 'rain') as is_rain

    from source

)

select * from typed
