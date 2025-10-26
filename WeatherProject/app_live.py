# app_live.py
"""
Streamlit live weather dashboard for 7 Indian metros.
Usage:
    1) Make sure OWM_API_KEY is set (see README).
    2) Run: streamlit run app_live.py
This app fetches current weather for the cities and optionally
shows simple historical charts if realtime_weather.csv exists.
"""

import os
import requests
import pandas as pd
import streamlit as st
from datetime import datetime
from pathlib import Path

st.set_page_config("Live Weather Dashboard", layout="wide")

API_KEY = os.getenv("OWM_API_KEY") or "PUT_YOUR_KEY_HERE"
CITIES = ["Chennai", "Bangalore", "Mumbai", "Delhi", "Hyderabad", "Kolkata", "Pune"]
OUT_CSV = Path("realtime_weather.csv")

# Simple station metadata for the map (lat/lon approximate)
STATION_META = {
    "Chennai": {"lat": 13.08, "lon": 80.27},
    "Bangalore": {"lat": 12.97, "lon": 77.59},
    "Mumbai": {"lat": 19.07, "lon": 72.87},
    "Delhi": {"lat": 28.61, "lon": 77.20},
    "Hyderabad": {"lat": 17.38, "lon": 78.48},
    "Kolkata": {"lat": 22.57, "lon": 88.36},
    "Pune": {"lat": 18.52, "lon": 73.85}
}

st.title("🌦 Live Weather Dashboard — Indian Metro Cities")
st.markdown("Shows current snapshot for 7 cities and simple historical charts (if data exists).")

# Top controls
col_ctrl1, col_ctrl2, col_ctrl3 = st.columns([1, 1, 2])
with col_ctrl1:
    if st.button("Fetch Live Snapshot"):
        st.session_state.get_live = True
with col_ctrl2:
    if st.button("Append to CSV & Refresh Charts"):
        st.session_state.append_csv = True
with col_ctrl3:
    st.write("API Key present:" , "✅" if API_KEY and API_KEY != "PUT_YOUR_KEY_HERE" else "❌ (set OWM_API_KEY)")

# Initialize session flags
if "get_live" not in st.session_state: st.session_state.get_live = False
if "append_csv" not in st.session_state: st.session_state.append_csv = False

def fetch_city(city: str):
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
            "condition": d.get("weather", [{}])[0].get("main"),
            "wind_mps": d.get("wind", {}).get("speed"),
            "rain_mm": d.get("rain", {}).get("1h", 0.0) if isinstance(d.get("rain"), dict) else 0.0
        }
    except Exception as e:
        st.error(f"Error fetching {city}: {e}")
        return None

# Either fetch live when button pressed or show last CSV snapshot
df_snapshot = None
if st.session_state.get_live:
    if API_KEY == "PUT_YOUR_KEY_HERE" or not API_KEY:
        st.error("Set OWM_API_KEY in your environment before fetching live data.")
    else:
        rows = []
        with st.spinner("Fetching live weather for cities..."):
            for c in CITIES:
                r = fetch_city(c)
                if r:
                    rows.append(r)
        if rows:
            df_snapshot = pd.DataFrame(rows)
            st.success(f"Fetched live snapshot for {len(rows)} cities.")
else:
    # If not fetching live, try to load latest snapshot from CSV
    if OUT_CSV.exists():
        try:
            df_csv = pd.read_csv(OUT_CSV, parse_dates=["timestamp"])
            # take the latest timestamp group per city
            df_snapshot = df_csv.sort_values("timestamp").groupby("city").tail(1).reset_index(drop=True)
            df_snapshot.rename(columns={"timestamp": "timestamp"}, inplace=True)
            st.info("Loaded latest snapshot from realtime_weather.csv (press 'Fetch Live Snapshot' to fetch fresh).")
        except Exception:
            df_snapshot = None

# If user chose to append CSV from live fetch
if st.session_state.append_csv and df_snapshot is not None:
    try:
        write_header = not OUT_CSV.exists()
        df_snapshot.to_csv(OUT_CSV, mode="a", header=write_header, index=False)
        st.success(f"Appended {len(df_snapshot)} rows to {OUT_CSV}.")
    except Exception as e:
        st.error(f"Could not write CSV: {e}")

# Display snapshot as cards and table
if df_snapshot is not None and not df_snapshot.empty:
    # show last updated time
    try:
        last_ts = pd.to_datetime(df_snapshot["timestamp"]).max()
        st.markdown(f"**Last updated (UTC):** {last_ts.strftime('%d %b %Y %H:%M:%S')}")
    except Exception:
        pass

    # Cards
    cols = st.columns(7)
    for i, city in enumerate(CITIES):
        with cols[i]:
            row = df_snapshot[df_snapshot["city"] == city]
            if not row.empty:
                r = row.iloc[0]
                st.subheader(city)
                st.metric(label="Temperature (°C)", value=r["temp_C"])
                st.metric(label="Humidity (%)", value=int(r["humidity_pct"]) if pd.notnull(r["humidity_pct"]) else "N/A")
                st.write(f"**{r['condition']}**")
                st.write(f"Wind: {r['wind_mps']} m/s  |  Rain (1h): {r['rain_mm']} mm")
            else:
                st.subheader(city)
                st.write("No data")

    st.markdown("---")
    st.subheader("Snapshot Table")
    st.dataframe(df_snapshot.astype({"temp_C": "float", "humidity_pct": "float"}), use_container_width=True)

    # Map - using station metadata
    map_df = []
    for city in CITIES:
        meta = STATION_META.get(city, {})
        if meta:
            map_df.append({"lat": meta["lat"], "lon": meta["lon"], "city": city})
    if map_df:
        st.map(pd.DataFrame(map_df))

    # Historical charts if realtime_weather.csv exists
    if OUT_CSV.exists():
        try:
            df_hist = pd.read_csv(OUT_CSV, parse_dates=["timestamp"])
            st.markdown("---")
            st.subheader("Historical (Temperature) — small charts")
            # show a small sparkline for each city
            chart_cols = st.columns(7)
            for i, city in enumerate(CITIES):
                with chart_cols[i]:
                    sub = df_hist[df_hist["city"] == city].sort_values("timestamp")
                    if len(sub) >= 2:
                        sub = sub.set_index("timestamp").resample("H").mean().ffill()  # resample to regular grid
                        st.line_chart(sub["temp_C"].tail(168))  # last 168 points ~7 days if hourly
                    else:
                        st.write("No history")
        except Exception as e:
            st.error(f"Error reading historical CSV: {e}")
else:
    st.warning("No snapshot available yet. Press 'Fetch Live Snapshot' to fetch current weather for all cities.")

st.markdown("---")
st.caption("Tip: click 'Fetch Live Snapshot' during your presentation to show live data. Use 'Append to CSV & Refresh Charts' to save a record.")
