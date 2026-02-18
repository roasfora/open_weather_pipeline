with ranked as (

    select
        *,
        row_number() over (
            partition by city_name, lat, lon, dt
            order by ingested_at_utc desc
        ) as rn
    from {{ ref('stg_openweather_forecast') }}

)

select
    city_name, lat, lon,
    dt, forecast_time_utc,
    temp_c, feels_like_c, humidity, pressure, wind_speed_ms,
    weather_main, weather_description,
    is_rain,
    ingested_at_utc
from ranked
where rn = 1
