# app.py
"""
Streamlit weather dashboard for Indian cities
Run:
    streamlit run app.py
"""

import os
import requests
import streamlit as st
from datetime import datetime

API_KEY = os.getenv("OWM_API_KEY") or "PUT_YOUR_KEY_HERE"

st.set_page_config(page_title="Real-Time Weather Dashboard", layout="centered")
st.title("🌦 Real-Time Weather Dashboard (India)")

city = st.selectbox(
    "Select a City",
    ["Chennai", "Bangalore", "Mumbai", "Delhi", "Hyderabad", "Kolkata", "Pune"]
)

if st.button("Get Weather Data"):
    if API_KEY == "PUT_YOUR_KEY_HERE":
        st.error("Please set your OpenWeatherMap API key first!")
    else:
        url = f"https://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"
        data = requests.get(url).json()
        st.subheader(f"{city} - {data['weather'][0]['main']}")
        col1, col2, col3 = st.columns(3)
        col1.metric("Temperature (°C)", data["main"]["temp"])
        col2.metric("Humidity (%)", data["main"]["humidity"])
        col3.metric("Wind (m/s)", data["wind"]["speed"])
        st.write("Last updated:", datetime.now().strftime("%d %b %Y, %H:%M:%S"))
        st.success("✅ Data fetched successfully!")
