# realtime_weather.py
"""
Fetch realtime weather snapshots for major Indian cities using OpenWeatherMap API.
Appends results to realtime_weather.csv for later analysis.
---------------------------------------------------------------
Run:
    python realtime_weather.py

Before running:
    1. Get your free API key from https://openweathermap.org/api
    2. Set it as an environment variable:
        Windows PowerShell -> setx OWM_API_KEY "your_api_key_here"
        macOS/Linux -> export OWM_API_KEY="your_api_key_here"
    OR directly paste it below in the API_KEY variable.
"""

import os
import requests
import pandas as pd
from datetime import datetime
from time import sleep

# Get API key (preferred from environment variable)
API_KEY = os.getenv("OWM_API_KEY") or "PUT_YOUR_KEY_HERE"

# 🏙 List of cities to fetch
CITIES = [
    "Chennai",
    "Bangalore",
    "Mumbai",
    "Delhi",
    "Hyderabad",
    "Kolkata",
    "Pune"
]

OUT_CSV = "realtime_weather.csv"

def fetch_city(city: str, api_key: str):
    """Fetch live weather data for one city"""
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={api_key}&units=metric"
    try:
        r = requests.get(url, timeout=10)
        r.raise_for_status()
    except Exception as e:
        print(f"❌ Error fetching {city}: {e}")
        return None
    
    d = r.json()
    return {
        "timestamp": datetime.utcnow().isoformat(timespec="seconds"),
        "city": city,
        "temp_C": d.get("main", {}).get("temp"),
        "humidity_pct": d.get("main", {}).get("humidity"),
        "condition": d.get("weather", [{}])[0].get("main"),
        "wind_mps": d.get("wind", {}).get("speed"),
        "rain_mm": d.get("rain", {}).get("1h", 0.0) if isinstance(d.get("rain"), dict) else 0.0
    }

def main():
    if API_KEY == "PUT_YOUR_KEY_HERE":
        print("⚠️  Warning: Replace API_KEY with your actual key or set OWM_API_KEY in environment.")
        return

    rows = []
    print("🌤 Fetching live weather data for Indian metro cities...\n")
    for city in CITIES:
        data = fetch_city(city, API_KEY)
        if data:
            rows.append(data)
            print(f"✅ {city}: {data['temp_C']}°C, {data['humidity_pct']}% humidity, {data['condition']}")
        sleep(1)  # short pause between calls

    if not rows:
        print("\n⚠️ No data fetched. Check your API key or internet connection.")
        return

    df = pd.DataFrame(rows)
    write_header = not os.path.exists(OUT_CSV)
    df.to_csv(OUT_CSV, mode="a", header=write_header, index=False)
    print(f"\n📁 Appended {len(df)} records to {OUT_CSV}")
    print("\nCurrent snapshot:\n", df)

if __name__ == "__main__":
    main()
