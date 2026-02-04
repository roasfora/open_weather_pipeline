# Project Weather Example (DataOps) 🌦️

Breve e didático pipeline DataOps (bronze/raw) para pegar forecast da OpenWeather e salvar localmente em CSV e Parquet.

## Requisitos ✅
- Python 3.11+
- Instalar dependências: `pip install -r requirements.txt`

## Configuração 🔧
1. Copie `.env.example` para `.env` e preencha `OPENWEATHER_API_KEY`.
2. (Opcional) ajuste `DEFAULT_LAT`, `DEFAULT_LON` e `DEFAULT_CITY` na `.env`.

## Estrutura de saída
- Raw JSON: `data/bronze/openweather/raw_json/<timestamp>.json`
- Tabular: `data/bronze/openweather/tabular/<timestamp>.csv` e `.parquet`

## Como rodar ▶️
Para buscar forecast (usando os defaults de .env ou Lisboa):

```
python -m src.main fetch-weather
```

Para sobrescrever coordenadas ou cidade na execução:

```
python -m src.main fetch-weather --lat 38.72 --lon -9.13
python -m src.main fetch-weather --city "Lisbon"
```

## Observações 💡
- O formato tabular é o mais próximo possível da resposta da API, com colunas: `dt, dt_iso, temp, feels_like, humidity, pressure, wind_speed, weather_main, weather_description, city_name, lat, lon`.
- Não comite a sua `.env` (já está no `.gitignore`).

