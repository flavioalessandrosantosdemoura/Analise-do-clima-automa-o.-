
#!/usr/bin/env python3
\"\"\"etl_weather.py

ETL pipeline to fetch daily weather data from OpenWeatherMap One Call API (or Current Weather API),
normalize JSON and store into CSV and SQLite for downstream analysis / Power BI.

USAGE:
    1. Obtain an API key from https://openweathermap.org/api
    2. Create a file named `.env` with: OWM_API_KEY=your_api_key
    3. Install requirements: pip install -r requirements.txt
    4. Run: python etl_weather.py --cities "Sao Paulo:-23.5505,-46.6333;Rio:-22.9068,-43.1729" --days 3

This script supports:
 - incremental append to CSV (`raw_weather.csv`)
 - writing cleaned `weather_daily.csv`
 - loading into local SQLite `weather_warehouse.db`
\"\"\"

import os, requests, argparse, sqlite3, json, time
import pandas as pd
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OWM_API_KEY")  # must be provided by the user

DEFAULT_CITIES = [
    ("São Paulo",-23.5505,-46.6333),
    ("Rio de Janeiro",-22.9068,-43.1729)
]

BASE = Path(__file__).resolve().parent
RAW_CSV = BASE / "raw_weather.csv"
CLEAN_CSV = BASE / "weather_daily.csv"
DB_PATH = BASE / "weather_warehouse.db"

def fetch_onecall(lat, lon):
    \"\"\"Fetch One Call (daily) for coordinates. Requires API key with One Call access.\"\"\"
    url = f"https://api.openweathermap.org/data/2.5/onecall?lat={lat}&lon={lon}&exclude=minutely,hourly,alerts&units=metric&appid={API_KEY}"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    return r.json()

def fetch_current(lat, lon):
    \"\"\"Fallback to current weather if One Call isn't available.\"\"\"
    url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&units=metric&appid={API_KEY}"
    r = requests.get(url, timeout=30)
    r.raise_for_status()
    return r.json()

def normalize_onecall(city_name, country, lat, lon, payload):
    \"\"\"Normalize One Call payload to daily rows.\"\"\"
    rows = []
    daily = payload.get("daily", [])
    for d in daily:
        dt = pd.to_datetime(d.get("dt"), unit="s").date().isoformat()
        temp_day = d.get("temp", {}).get("day")
        temp_min = d.get("temp", {}).get("min")
        temp_max = d.get("temp", {}).get("max")
        humidity = d.get("humidity")
        wind_speed = d.get("wind_speed")
        weather = d.get("weather", [{}])[0]
        main = weather.get("main")
        desc = weather.get("description")
        rows.append({
            "date": dt,
            "city": city_name,
            "country": country,
            "lat": lat,
            "lon": lon,
            "temp_c": temp_day,
            "temp_min_c": temp_min,
            "temp_max_c": temp_max,
            "humidity": humidity,
            "wind_m_s": wind_speed,
            "weather_main": main,
            "weather_desc": desc,
            "source": "onecall"
        })
    return rows

def normalize_current(city_name, country, lat, lon, payload):
    dt = pd.to_datetime(payload.get("dt"), unit="s").date().isoformat()
    main = payload.get("main", {})
    weather = payload.get("weather", [{}])[0]
    return [{
        "date": dt,
        "city": city_name,
        "country": country,
        "lat": lat,
        "lon": lon,
        "temp_c": main.get("temp"),
        "temp_min_c": main.get("temp_min"),
        "temp_max_c": main.get("temp_max"),
        "humidity": main.get("humidity"),
        "wind_m_s": payload.get("wind", {}).get("speed"),
        "weather_main": weather.get("main"),
        "weather_desc": weather.get("description"),
        "source": "current"
    }]

def write_raw(rows):
    df = pd.DataFrame(rows)
    if RAW_CSV.exists():
        df_old = pd.read_csv(RAW_CSV)
        df = pd.concat([df_old, df], ignore_index=True)
        df = df.drop_duplicates(subset=["date","city","lat","lon","source"])
    df.to_csv(RAW_CSV, index=False)
    print(f"Wrote raw to {RAW_CSV} ({len(df)} rows)")

def write_clean():
    df = pd.read_csv(RAW_CSV)
    # Basic cleaning: keep daily unique by date+city, fill missing temps
    df_clean = df.sort_values(["city","date"]).drop_duplicates(subset=["city","date"], keep="last")
    df_clean["temp_c"] = df_clean["temp_c"].astype(float)
    df_clean.to_csv(CLEAN_CSV, index=False)
    print(f"Wrote clean to {CLEAN_CSV} ({len(df_clean)} rows)")
    return df_clean

def load_sqlite(df):
    conn = sqlite3.connect(DB_PATH)
    df.to_sql("weather_daily", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Loaded {len(df)} rows into {DB_PATH} table weather_daily")

def main(cities, days):
    if API_KEY is None or API_KEY == "":
        raise SystemExit("ERROR: Set OWM_API_KEY in environment or .env file before running.")
    all_rows = []
    for city_name, lat, lon in cities:
        try:
            payload = fetch_onecall(lat, lon)
            rows = normalize_onecall(city_name, 'BR', lat, lon, payload)
            # limit to requested days
            rows = rows[:days]
            all_rows.extend(rows)
            time.sleep(1)
        except Exception as e:
            print(f"OneCall failed for {city_name}: {e}. Falling back to current weather.")
            try:
                payload = fetch_current(lat, lon)
                rows = normalize_current(city_name, 'BR', lat, lon, payload)
                all_rows.extend(rows)
            except Exception as e2:
                print(f"Current weather failed for {city_name}: {e2}")

    write_raw(all_rows)
    df_clean = write_clean()
    load_sqlite(df_clean)

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--cities', type=str, help='Semicolon-separated list City:lat,lon', default=None)
    parser.add_argument('--days', type=int, help='How many days of daily forecast to keep', default=3)
    args = parser.parse_args()
    if args.cities:
        cities_input = []
        for part in args.cities.split(';'):
            name, coords = part.split(':')
            lat, lon = coords.split(',')
            cities_input.append((name, float(lat), float(lon)))
    else:
        cities_input = [
            ('São Paulo', -23.5505, -46.6333),
            ('Rio de Janeiro', -22.9068, -43.1729),
            ('Belo Horizonte', -19.9167, -43.9345)
        ]
    main(cities_input, args.days)
