# weather_project.py
"""
Analyze realtime_weather.csv (or synthetic data) using NumPy and pandas.
Performs cleaning, feature engineering, aggregation, and visualization.
Run:
    python weather_project.py
"""

import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

REALTIME_CSV = "realtime_weather.csv"
CLEANED_CSV = "weather_cleaned.csv"
WEEKLY_CSV = "weekly_aggregates.csv"
AGG_CSV = "station_aggregates.csv"

# ----------------------------------------
# 1) Load the data
# ----------------------------------------
def load_data():
    if not os.path.exists(REALTIME_CSV):
        print("⚠️ realtime_weather.csv not found! Run realtime_weather.py first.")
        return None
    df = pd.read_csv(REALTIME_CSV)
    df.rename(columns={"city": "station"}, inplace=True)
    if "timestamp" in df.columns:
        df["date"] = pd.to_datetime(df["timestamp"])
    elif "date" in df.columns:
        df["date"] = pd.to_datetime(df["date"])
    return df

# ----------------------------------------
# 2) Clean and preprocess
# ----------------------------------------
def clean_data(df: pd.DataFrame):
    df = df.copy()
    df = df.sort_values(["station", "date"]).reset_index(drop=True)
    df["rain_mm"] = df["rain_mm"].fillna(0.0)
    df["humidity_pct"] = df["humidity_pct"].interpolate().fillna(method="bfill")
    df["temp_C"] = df["temp_C"].interpolate().fillna(method="bfill")
    df.to_csv(CLEANED_CSV, index=False)
    print(f"✅ Cleaned data saved -> {CLEANED_CSV}")
    return df

# ----------------------------------------
# 3) Feature engineering
# ----------------------------------------
def feature_engineering(df: pd.DataFrame):
    df["temp_F"] = df["temp_C"] * 9/5 + 32
    df["dew_point_C"] = df["temp_C"] - ((100 - df["humidity_pct"]) / 5)
    df["weeknum"] = df["date"].dt.isocalendar().week
    df["temp_7d_roll"] = df.groupby("station")["temp_C"].transform(lambda x: x.rolling(window=7, min_periods=1).mean())
    return df

# ----------------------------------------
# 4) Aggregations
# ----------------------------------------
def aggregate(df: pd.DataFrame):
    weekly = df.groupby(["station", "weeknum"]).agg(
        temp_C_mean=("temp_C", "mean"),
        humidity_mean=("humidity_pct", "mean"),
        rain_total=("rain_mm", "sum")
    ).reset_index()

    station_agg = df.groupby("station").agg(
        obs_count=("date", "nunique"),
        avg_temp=("temp_C", "mean"),
        max_temp=("temp_C", "max"),
        total_rain=("rain_mm", "sum")
    )

    weekly.to_csv(WEEKLY_CSV, index=False)
    station_agg.to_csv(AGG_CSV)
    print(f"✅ Weekly aggregates saved -> {WEEKLY_CSV}")
    print(f"✅ Station aggregates saved -> {AGG_CSV}")

    return weekly, station_agg

# ----------------------------------------
# 5) Visualization
# ----------------------------------------
def visualize(df: pd.DataFrame):
    os.makedirs("plots", exist_ok=True)
    for city in df["station"].unique():
        sub = df[df["station"] == city]
        plt.figure(figsize=(8,4))
        plt.plot(sub["date"], sub["temp_C"], label="Temperature (°C)", lw=1.5)
        plt.plot(sub["date"], sub["temp_7d_roll"], label="7-day Avg", linestyle="--")
        plt.title(f"{city} - Temperature Trend")
        plt.xlabel("Date")
        plt.ylabel("Temperature (°C)")
        plt.legend()
        plt.tight_layout()
        plt.savefig(f"plots/{city}_temp_trend.png")
        plt.close()
    print("📈 Saved temperature trend plots in /plots folder")

# ----------------------------------------
# 6) Metadata (latitude, longitude)
# ----------------------------------------
def attach_metadata(df):
    meta = pd.DataFrame({
        "station": ["Chennai","Bangalore","Mumbai","Delhi","Hyderabad","Kolkata","Pune"],
        "lat": [13.08,12.97,19.07,28.61,17.38,22.57,18.52],
        "lon": [80.27,77.59,72.87,77.20,78.48,88.36,73.85],
        "elevation_m": [6,920,14,216,542,9,560]
    })
    return df.merge(meta, on="station", how="left")

# ----------------------------------------
# 7) Main pipeline
# ----------------------------------------
def main():
    df = load_data()
    if df is None:
        return
    df = clean_data(df)
    df = feature_engineering(df)
    df = attach_metadata(df)
    weekly, station_agg = aggregate(df)
    visualize(df)

    print("\n✅ Analysis complete!")
    print(station_agg)
    print("\nOpen the 'plots' folder for temperature trend images.")
    print("CSV files created: weather_cleaned.csv, weekly_aggregates.csv, station_aggregates.csv")

if __name__ == "__main__":
    main()
