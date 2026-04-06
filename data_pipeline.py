import requests
import pandas as pd
import numpy as np
from datetime import datetime
import os
import streamlit as st

# --- Configurations ---
AQICN_TOKEN = st.secrets.get("AQICN_TOKEN")
OPENWEATHER_KEY = st.secrets.get("OPENWEATHER_API_KEY")
DATASET_FILE = "final_india_aqi_dataset.xlsx"
MASTER_FILE = "master_locations.csv"

@st.cache_data(ttl=300) # Faster cache for real-time
def fetch_realtime_aqi(lat, lon, city=None):
    """
    Fetch real-time AQI from WAQI API.
    Cleans city name and fallbacks to geolocation.
    """
    try:
        if city:
            # Clean city name: lowercase, remove non-alphanumeric (except spaces), then hyphenate
            clean_city = "".join(c if c.isalnum() or c.isspace() else "" for c in city.lower()).strip().replace(" ", "-")
            url = f"https://api.waqi.info/feed/{clean_city}/?token={AQICN_TOKEN}"
        else:
            url = f"https://api.waqi.info/feed/geo:{lat};{lon}/?token={AQICN_TOKEN}"
            
        r = requests.get(url, timeout=5).json()
        if r['status'] == 'ok':
            data = r['data']
            iaqi = data.get('iaqi', {})
            return {
                'AQI': int(data.get('aqi', 0)),
                'PM2.5': round(float(iaqi.get('pm25', {}).get('v', 0)), 1),
                'PM10': round(float(iaqi.get('pm10', {}).get('v', 0)), 1),
                'NO2': round(float(iaqi.get('no2', {}).get('v', 0)), 1),
                'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
    except Exception as e:
        st.error(f"AQI API Error: {e}")
    return None

@st.cache_data(ttl=600)
def fetch_weather(lat, lon):
    """
    Fetch weather from OpenWeather API.
    """
    try:
        url = f"https://api.openweathermap.org/data/2.5/weather?lat={lat}&lon={lon}&appid={OPENWEATHER_KEY}&units=metric"
        r = requests.get(url, timeout=5).json()
        if r.get('cod') == 200:
            return {
                'Temp': round(r['main']['temp'], 1),
                'Feels_Like': round(r['main']['feels_like'], 1),
                'Humidity': r['main']['humidity'],
                'Wind_Speed': round(r['wind']['speed'] * 3.6, 1), # Convert m/s to kph
                'Weather_Icon': r['weather'][0]['icon'],
                'Condition': r['weather'][0]['main']
            }
    except Exception as e:
        st.error(f"Weather API Error: {e}")
    return None

def get_haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371 
    dlat = np.radians(lat2 - lat1)
    dlon = np.radians(lon2 - lon1)
    a = np.sin(dlat/2)**2 + np.cos(np.radians(lat1)) * np.cos(np.radians(lat2)) * np.sin(dlon/2)**2
    c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
    return R * c

@st.cache_data
def load_master_locations():
    if os.path.exists(MASTER_FILE):
        return pd.read_csv(MASTER_FILE)
    return pd.DataFrame()

def find_nearest_location(lat, lon, master_df):
    if master_df.empty: return {}
    master_df = master_df.copy()
    master_df['dist'] = master_df.apply(lambda row: get_haversine_distance(lat, lon, row['Lat'], row['Long']), axis=1)
    nearest = master_df.sort_values('dist').iloc[0]
    return nearest.to_dict()

@st.cache_data
def load_and_update_dataset():
    if not os.path.exists(DATASET_FILE):
        return pd.DataFrame()

    df = pd.read_excel(DATASET_FILE)
    df['Date'] = pd.to_datetime(df['Date'])
    
    # Daily update logic
    today_dt = datetime.now().date()
    # Check if we have data for today for at least one city
    if not any(df['Date'].dt.date == today_dt):
        master_df = load_master_locations()
        if not master_df.empty:
            unique_cities = master_df[['City', 'State', 'Lat', 'Long']].drop_duplicates(subset=['City']).head(20) # Limit for demo speed
            new_rows = []
            with st.spinner("Executing Daily Global Synchronization..."):
                for _, row in unique_cities.iterrows():
                    live_aqi = fetch_realtime_aqi(row['Lat'], row['Long'], row['City'])
                    if live_aqi:
                        new_rows.append({
                            'Date': pd.Timestamp(today_dt), 'State': row['State'], 'City': row['City'],
                            'Lat': row['Lat'], 'Long': row['Long'], 'AQI': live_aqi['AQI'],
                            'PM2.5': live_aqi['PM2.5'], 'PM10': live_aqi['PM10'], 'NO2': live_aqi['NO2']
                        })
            if new_rows:
                new_df = pd.DataFrame(new_rows)
                df = pd.concat([df, new_df], ignore_index=True)
                df.to_excel(DATASET_FILE, index=False)
                
    return df
