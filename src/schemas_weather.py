from datetime import datetime
from pydantic import BaseModel, Field

class WeatherRow(BaseModel):
    dt: int
    dt_iso: str
    temp: float | None = None
    feels_like: float | None = None
    humidity: int | None = Field(default=None, ge=0, le=100)
    pressure: int | None = None
    wind_speed: float | None = None
    weather_main: str | None = None
    weather_description: str | None = None
    city_name: str | None = None
    lat: float | None = None
    lon: float | None = None
