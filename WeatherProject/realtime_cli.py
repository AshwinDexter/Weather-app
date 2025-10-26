# realtime_cli.py
"""
Immediate fallback: fetch live weather for 7 Indian cities (if API key set),
or generate realistic synthetic data if no key present.

Outputs:
 - realtime_weather.csv  (appends)
 - plots/<city>_temp.png (one per city)
 - prints a terminal table for screenshots
Run:
    python realtime_cli.py
"""

import os
import requests
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from pathlib import Path
import random
import sys

API_KEY = os.getenv("OWM_API_KEY")  # if you set environment variable earlier
# If you prefer to paste the key directly (temporary), uncomment and set below:
# API_KEY = "526134b4d3f2e8290936cca4e2fc88ac"

CITIES = ["Chennai", "Bangalore", "Mumbai", "Delhi", "Hyderabad", "Kolkata", "Pune"]
OUT_CSV = Path("realtime_weather.csv")
PLOTS_DIR = Path("plots")
PLOTS_DIR.mkdir(exist_ok=True)

def fetch_city_live(city):
    url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
    try:
        r = requests.get(url, timeout=8)
        r.raise_for_status()
        d = r.json()
        return {
            "timestamp": datetime.utcnow().isoformat(timespec="seconds"),
            "city": city,
            "temp_C": d.get("main", {}).get("temp"),
            "humidity_pct": d.get("main", {}).get("humidity"),
            "condition": d.get("weather", [{}])[0].get("description"),
            "wind_mps": d.get("wind", {}).get("speed"),
            "rain_mm": d.get("rain", {}).get("1h", 0.0) if isinstance(d.get("rain"), dict) else 0.0
        }
    except Exception as e:
        # Return None to signal a problem fetching live data for this city
        return None

def generate_fake(city):
    # realistic ranges per city (coarse)
    base_temp = {
        "Chennai": 31, "Bangalore": 27, "Mumbai": 30,
        "Delhi": 29, "Hyderabad": 30, "Kolkata": 32, "Pune": 28
    }.get(city, 30)
    temp = round(random.uniform(base_temp - 3, base_temp + 3), 1)
    humidity = random.randint(45, 85)
    cond = random.choice(["clear sky", "few clouds", "scattered clouds", "light rain", "haze"])
    wind = round(random.uniform(1.0, 5.0), 1)
    rain = 0.0 if "rain" not in cond else round(random.choice([0.5, 2.5, 5.0, 10.0]), 1)
    return {
        "timestamp": datetime.utcnow().isoformat(timespec="seconds"),
        "city": city,
        "temp_C": temp,
        "humidity_pct": humidity,
        "condition": cond,
        "wind_mps": wind,
        "rain_mm": rain
    }

def save_and_plot(df_snapshot):
    # Append to CSV
    write_header = not OUT_CSV.exists()
    df_snapshot.to_csv(OUT_CSV, mode='a', header=write_header, index=False)
    print(f"\nSaved {len(df_snapshot)} rows to {OUT_CSV.resolve()}")

    # Make small plot per city (single point or small series from CSV)
    try:
        df_all = pd.read_csv(OUT_CSV, parse_dates=["timestamp"])
    except Exception as e:
        print("Could not read CSV for plotting:", e)
        df_all = df_snapshot.copy()
        df_all['timestamp'] = pd.to_datetime(df_all['timestamp'])

    for city in df_snapshot['city'].unique():
        sub = df_all[df_all['city'] == city].sort_values("timestamp")
        # if only a single point exists, create a tiny 3-point series for visualization
        if len(sub) == 1:
            t = sub['temp_C'].iloc[0]
            times = pd.to_datetime(sub['timestamp'].iloc[0])
            temps = [t - 0.8, t, t + 0.5]
            times = [times - pd.Timedelta(minutes=30), times, times + pd.Timedelta(minutes=30)]
            fig, ax = plt.subplots(figsize=(6,3))
            ax.plot(times, temps, marker='o', linestyle='-')
        else:
            fig, ax = plt.subplots(figsize=(6,3))
            ax.plot(sub['timestamp'], sub['temp_C'], marker='o', linestyle='-')
        ax.set_title(f"{city} — Temp (°C)")
        ax.set_xlabel("Time")
        ax.set_ylabel("°C")
        plt.xticks(rotation=25)
        plt.tight_layout()
        fname = PLOTS_DIR / f"{city}_temp.png"
        fig.savefig(fname)
        plt.close(fig)
    print(f"Saved plots to {PLOTS_DIR.resolve()}")

def main():
    rows = []
    used_live = False
    if API_KEY:
        print("Using OWM API key from environment — attempting live fetch...")
    else:
        print("No API key found. Will generate realistic fake data for screenshots.")

    for city in CITIES:
        if API_KEY:
            data = fetch_city_live(city)
            if data:
                rows.append(data)
                used_live = True
                print(f"✅ {city}: {data['temp_C']}°C, {int(data['humidity_pct'])}% — {data['condition']}")
            else:
                # fallback to fake for this city
                f = generate_fake(city)
                rows.append(f)
                print(f"⚠️ {city}: live fetch failed, using fake -> {f['temp_C']}°C, {f['humidity_pct']}% — {f['condition']}")
        else:
            f = generate_fake(city)
            rows.append(f)
            print(f"🔹 {city}: {f['temp_C']}°C, {f['humidity_pct']}% — {f['condition']}")

    df = pd.DataFrame(rows)
    save_and_plot(df)

    # Display a neat summary table
    try:
        from tabulate import tabulate
        print("\nSnapshot table:\n")
        print(tabulate(df[['timestamp','city','temp_C','humidity_pct','condition','wind_mps','rain_mm']],
                       headers='keys', tablefmt='github', showindex=False))
    except Exception:
        print("\nSnapshot (first rows):")
        print(df.head().to_string(index=False))

    if used_live:
        print("\nNote: live data used where available.")
    else:
        print("\nNote: this run used synthetic data (no API key).")

if __name__ == "__main__":
    main()
