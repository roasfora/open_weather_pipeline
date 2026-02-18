select
    city_name,
    lat,
    lon,
    date(forecast_time_utc) as forecast_date,

    min(temp_c) as temp_min_c,
    max(temp_c) as temp_max_c,
    avg(temp_c) as temp_avg_c,

    avg(humidity) as humidity_avg,
    avg(wind_speed_ms) as wind_speed_avg_ms,

    sum(case when is_rain then 1 else 0 end) as rain_slots,
    count(*) as total_slots

from {{ ref('hourly_forecast_latest') }}
group by 1,2,3,4
order by forecast_date
