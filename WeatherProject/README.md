# Weather Data Analysis Project (India)

## Overview
A simple AI + Data Science mini project that:
- Collects real-time weather data for Indian metro cities.
- Cleans and analyzes data using NumPy and pandas.
- Generates visual graphs and summaries.
- Provides a simple Streamlit dashboard for live weather viewing.

## Cities Covered
Chennai, Bangalore, Mumbai, Delhi, Hyderabad, Kolkata, Pune

---

## Setup Instructions

### 1. Create Virtual Environment
Windows PowerShell:
    python -m venv .venv
    .venv\Scripts\Activate.ps1

macOS / Linux:
    python3 -m venv .venv
    source .venv/bin/activate

### 2. Install Dependencies
    pip install -r requirements.txt

### 3. Get Your OpenWeatherMap API Key
- Sign up at https://openweathermap.org/api
- Copy your API key
- Set environment variable:
    setx OWM_API_KEY "your_api_key_here"   (Windows)
    export OWM_API_KEY="your_api_key_here" (macOS/Linux)

### 4. Run Programs
Fetch live data:
    python realtime_weather.py

Analyze data:
    python weather_project.py

View dashboard:
    streamlit run app.py

---

## Outputs
- realtime_weather.csv — growing dataset with all cities
- weather_cleaned.csv — processed data
- weekly_aggregates.csv — weekly averages
- station_aggregates.csv — city-wise summary
- plots/ — temperature trend charts for each city

---

## Technologies Used
- Python 3.x
- pandas, NumPy — data processing
- matplotlib — data visualization
- Streamlit — frontend dashboard
- OpenWeatherMap API — real-time data source
