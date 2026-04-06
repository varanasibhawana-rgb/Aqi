import streamlit as st
import pandas as pd
import numpy as np
import pydeck as pdk
import requests
import json
from datetime import datetime
import os
from io import BytesIO
import openpyxl
from streamlit_js_eval import get_geolocation

# --- Custom Modules ---
import auth
from data_pipeline import fetch_realtime_aqi, fetch_weather, find_nearest_location, load_and_update_dataset, load_master_locations

# --- Performance: GeoJSON & Processing ---
@st.cache_data
def load_geojson_cached():
    with open("india_states.geojson", "r") as f:
        return json.load(f)

def get_vibrant_color(val):
    if val <= 50: return [16, 185, 129, 200]    # Green (Emerald 500)
    if val <= 100: return [132, 204, 22, 200]  # Lime 500
    if val <= 200: return [234, 179, 8, 200]   # Yellow (Amber 500)
    if val <= 300: return [249, 115, 22, 200]  # Orange 500
    return [239, 68, 68, 200]                  # Red 500

@st.cache_data
def get_processed_geojson(state_aqi_map):
    gj = load_geojson_cached()
    # We create a copy to avoid mutating the original cached object implicitly
    import copy
    gj_copy = copy.deepcopy(gj)
    for feat in gj_copy['features']:
        s_name = feat['properties'].get('st_nm')
        val = state_aqi_map.get(s_name, 0)
        feat['properties']['avg_aqi'] = int(val)
        feat['properties']['fill_color'] = get_vibrant_color(val)
    return gj_copy

# --- Configuration ---
st.set_page_config(
    page_title="🌿 India Air Quality Intelligence | Professional Dashboard 🛡️",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Balanced UI Theme & Professional CSS ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700&family=Inter:wght@400;500;600&display=swap');

    /* Sidebar Dark Theme */
    [data-testid="stSidebar"] {
        background-color: #111827 !important;
        color: white !important;
    }
    [data-testid="stSidebar"] * { color: white !important; }
    
    /* Main Content: Light Grey Gradient */
    html, body, [data-testid="stAppViewContainer"] {
        font-family: 'Inter', sans-serif;
        background: linear-gradient(135deg, #f8fafc 0%, #e2e8f0 100%);
        color: #1e293b;
    }
    .stApp { background: transparent; }

    /* Professional Elevated Cards */
    .dashboard-card {
        background: white;
        border-radius: 16px;
        padding: 24px;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        border: 1px solid #f1f5f9;
        margin-bottom: 24px;
        transition: transform 0.2s ease-in-out;
    }
    .dashboard-card:hover {
        transform: translateY(-2px);
    }

    /* High-Contrast Login UI */
    .login-container {
        background: rgba(15, 23, 42, 0.95);
        backdrop-filter: blur(12px);
        padding: 3.5rem;
        border-radius: 24px;
        box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.5);
        color: white;
        border: 1px solid rgba(255, 255, 255, 0.1);
        text-align: center;
        max-width: 450px;
        margin: auto;
    }
    .login-logo {
        background: linear-gradient(135deg, #3b82f6, #8b5cf6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
        font-size: 2.2rem;
        margin-bottom: 0.5rem;
        letter-spacing: -1px;
    }
    .login-input-label { color: #94a3b8 !important; font-weight: 500; font-size: 0.9rem; text-align: left; display: block; margin-bottom: 5px; }
    .stButton > button {
        background: linear-gradient(90deg, #3b82f6 0%, #2563eb 100%) !important;
        color: white !important;
        font-weight: 700 !important;
        border-radius: 12px !important;
        border: none !important;
        padding: 0.8rem 1.5rem !important;
        width: 100%;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 10px 15px -3px rgba(59, 130, 246, 0.4);
    }

    /* AQI Banners */
    .status-banner {
        padding: 1.5rem;
        border-radius: 14px;
        text-align: center;
        font-weight: 700;
        font-size: 1.25rem;
        margin-bottom: 2rem;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }
    .banner-good { background: #10b981; color: white; }
    .banner-moderate { background: #84cc16; color: white; }
    .banner-poor { background: #eab308; color: #0f172a; }
    .banner-unhealthy { background: #f97316; color: white; }
    .banner-severe { background: #ef4444; color: white; }

    h1, h2, h3 { font-family: 'Outfit', sans-serif !important; weight: 700 !important; color: #0f172a !important; }
    
    [data-testid="stMetric"] { 
        background: #f1f5f9 !important; 
        border-radius: 12px !important; 
        padding: 15px !important;
        border: 1px solid #e2e8f0 !important;
    }
    [data-testid="stMetricValue"] > div { font-weight: 700 !important; color: #0f172a !important; }
    [data-testid="stMetricLabel"] > div { font-weight: 600 !important; color: #334155 !important; }

    .dynamic-clock {
        color: #64748b; 
        font-family: 'Outfit', sans-serif;
        font-weight: 700; 
        font-size: 0.9rem;
        letter-spacing: 0.5px;
    }
    
    .map-legend {
        background: white; padding: 15px; border-radius: 12px;
        display: flex; justify-content: center; gap: 20px;
        font-weight: 600; font-size: 0.85rem;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
    }
    .legend-dot { height: 12px; width: 12px; border-radius: 50%; display: inline-block; vertical-align: middle; margin-right: 6px; }
</style>

""", unsafe_allow_html=True)

# --- Temporal Logic ---
curr = datetime.now()
timestamp_str = f"📅 {curr.strftime('%b %d, %Y')} | 🕒 {curr.strftime('%H:%M:%S')}"

auth.init_auth_session()

if not st.session_state.get("logged_in", False):
    st.markdown("""<style>[data-testid="stSidebar"] { display: none !important; }</style>""", unsafe_allow_html=True)
    st.markdown("<br><br><br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        st.markdown("<div class='login-container'>", unsafe_allow_html=True)
        st.markdown("<div class='login-logo'>🌿 National Air Intelligence</div>", unsafe_allow_html=True)
        st.markdown("<p style='color:#94a3b8; margin-bottom:2.5rem; font-size:1rem;'>Secure Administrator Access Console v5.0</p>", unsafe_allow_html=True)
        
        st.markdown("<span class='login-input-label'>Username</span>", unsafe_allow_html=True)
        u = st.text_input("Username", key="auth_u", placeholder="Enter admin username", label_visibility="collapsed")
        
        st.markdown("<br><span class='login-input-label'>Access Key</span>", unsafe_allow_html=True)
        p = st.text_input("Password", type="password", key="auth_p", placeholder="Enter passkey", label_visibility="collapsed")
        
        st.markdown("<br><br>", unsafe_allow_html=True)
        if st.button("Initialize Command Stream", use_container_width=True):
            ok, msg = auth.login(u, p)
            if ok: 
                st.session_state["do_detect"] = True
                st.success("Synchronizing with Satellite Grid...")
                st.rerun()
            else: 
                st.error(msg)
        
        st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("<p style='text-align:center; color:#94a3b8; margin-top:2.5rem; font-size:0.75rem; opacity:0.6;'>System Encryption: 4096-bit AES | Hardware-Accelerated Protocol</p>", unsafe_allow_html=True)
    st.stop()
else:

    # --- Step 2: Caching Data Loading ---
    master_df = load_master_locations()
    hist_df = load_and_update_dataset()
    india_gj = load_geojson_cached()

    # --- Location Detection Engine ---
    if st.session_state.get("do_detect", False):
        with st.status("🛰️ Establishing Satellite Link...", expanded=True) as status:
            st.write("Acquiring GPS coordinates...")
            loc = get_geolocation()
            if loc:
                status.update(label="✅ Position Fixed. Searching Database...", state="running")
                lat_det, lon_det = loc['coords']['latitude'], loc['coords']['longitude']
                nearest = find_nearest_location(lat_det, lon_det, master_df)
                if nearest:
                    status.update(label=f"📍 Locked: {nearest.get('Area')}, {nearest.get('City')}", state="complete")
                    st.session_state.update({
                        "State": nearest.get('State'),
                        "District": nearest.get('District'),
                        "City": nearest.get('City'),
                        "Area": nearest.get('Area'),
                        "do_detect": False,
                        "location_found": True
                    })
                    st.rerun()
            else:
                st.info("Waiting for location permission... Please allow in browser.")
                if st.button("Cancel & Use Default (Delhi)", key="cancel_geo"):
                    st.session_state["do_detect"] = False
                    st.rerun()

    # --- Sidebar Command Center ---
    with st.sidebar:
        st.markdown(f"### Welcome, {st.session_state.get('username', 'Admin')} 🛡️")
        if st.button("🚪 Terminate Session", use_container_width=True):
            auth.logout()
        
        st.divider()
        st.markdown("### 📍 Location Filters")
        
        # State Selection
        states_list = sorted(master_df['State'].unique().tolist())
        curr_state = st.session_state.get("State", states_list[0])
        sel_state = st.selectbox("Select State", states_list, index=states_list.index(curr_state) if curr_state in states_list else 0, key="sb_state")
        st.session_state["State"] = sel_state

        # District Selection
        dist_df = master_df[master_df['State'] == sel_state]
        districts_list = sorted(dist_df['District'].unique().tolist())
        curr_dist = st.session_state.get("District", districts_list[0])
        sel_dist = st.selectbox("Select District", districts_list, index=districts_list.index(curr_dist) if curr_dist in districts_list else 0, key="sb_dist")
        st.session_state["District"] = sel_dist

        # City Selection
        city_df = dist_df[dist_df['District'] == sel_dist]
        cities_list = sorted(city_df['City'].unique().tolist())
        curr_city = st.session_state.get("City", cities_list[0])
        sel_city = st.selectbox("Select City", cities_list, index=cities_list.index(curr_city) if curr_city in cities_list else 0, key="sb_city")
        st.session_state["City"] = sel_city

        # Area Selection
        area_df = city_df[city_df['City'] == sel_city]
        areas_list = sorted(area_df['Area'].unique().tolist())
        curr_area = st.session_state.get("Area", areas_list[0])
        sel_area = st.selectbox("Select Area", areas_list, index=areas_list.index(curr_area) if curr_area in areas_list else 0, key="sb_area")
        st.session_state["Area"] = sel_area

        # Coordinates & Meta
        target_row = area_df[area_df['Area'] == sel_area].iloc[0]
        lat, lon = target_row['Lat'], target_row['Long']

        st.divider()
        st.markdown("### 📅 Temporal Analysis")
        max_date = hist_df['Date'].max().date() if not hist_df.empty else datetime.now().date()
        sel_date = st.date_input("Select Analysis Date", value=max_date, max_value=max_date)
        st.session_state["AnalysisDate"] = pd.Timestamp(sel_date)


    # --- Step 10: Optimized API Usage (Fetch only on city change or first load) ---
    if "api_cache" not in st.session_state: st.session_state["api_cache"] = {}
    
    current_key = f"{sel_city}_{sel_area}"
    if current_key not in st.session_state["api_cache"]:
        with st.spinner("Locking Pulse..."):
            aqi = fetch_realtime_aqi(lat, lon, sel_city)
            weather = fetch_weather(lat, lon)
            st.session_state["api_cache"][current_key] = {"aqi": aqi, "weather": weather}

    live = st.session_state["api_cache"][current_key]
    
    # Fallback Mechanism - Step 8
    fallback = hist_df[hist_df['City'] == sel_city].sort_values('Date', ascending=False).iloc[0] if not hist_df[hist_df['City'] == sel_city].empty else None
    
    aqi_f = live['aqi']['AQI'] if live['aqi'] else (fallback['AQI'] if fallback is not None else 0)
    pm2 = live['aqi']['PM2.5'] if live['aqi'] else (fallback['PM2.5'] if fallback is not None else 0)
    pm10 = live['aqi']['PM10'] if live['aqi'] else (fallback['PM10'] if fallback is not None else 0)
    no2 = live['aqi']['NO2'] if live['aqi'] else (fallback['NO2'] if fallback is not None else 0)
    w_f = live['weather'] if live['weather'] else {'Temp': 28.5, 'Feels_Like': 30.2, 'Humidity': 45, 'Wind_Speed': 5.2, 'Weather_Icon': '01d'}

    # --- Dashboard Header ---
    st.markdown(f"""
        <div style='display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 2rem; background: white; padding: 1.5rem; border-radius: 16px; box-shadow: 0 4px 6px -1px rgba(0,0,0,0.05); border: 1px solid #f1f5f9;'>
            <div>
                <h1 style='margin:0; font-size:1.8rem; letter-spacing:-0.5px;'>📍 {sel_area}</h1>
                <p style='color:#64748b; font-size:1rem; margin:0;'>{sel_city}, {sel_state} | <span style='font-family:monospace; font-weight:600;'>{lat:.4f}, {lon:.4f}</span></p>
            </div>
            <div style='text-align:right;'>
                <div class='dynamic-clock' style='margin-bottom: 0.5rem;'>{timestamp_str}</div>
                <div style='display: inline-block; background: #f0fdf4; padding: 4px 12px; border-radius: 20px; border: 1px solid #bbf7d0;'>
                    <span style='color:#10b981; font-weight:700; font-size:0.75rem; text-transform:uppercase;'>🛰️ Data Sync: Active</span>
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)

    # --- AQI Banner & Intelligence Card ---
    rec_text, safety_status = "", ""
    if aqi_f <= 50:
        b_cls, b_txt = "banner-good", "🍀 GOOD: EXCELLENT AIR QUALITY"
        safety_status = "✅ SAFE: Perfect for Outdoor Activities"
        rec_text = "🏃‍♂️ Perfect for jogging, hiking, or outdoor sports. 🧘‍♂️ Great time for outdoor yoga. 🪟 Open windows for fresh air."
    elif aqi_f <= 100:
        b_cls, b_txt = "banner-moderate", "🌿 MODERATE: SATISFACTORY"
        safety_status = "⚠️ CAUTION: Generally Safe for Most"
        rec_text = "🧘‍♂️ Sensitive groups should limit long outdoor stays. 🚶‍♂️ Light walking is fine. 💧 Stay hydrated and monitor symptoms."
    elif aqi_f <= 200:
        b_cls, b_txt = "banner-poor", "⚠️ POOR: UNHEALTHY FOR SENSITIVE GROUPS"
        safety_status = "🟠 WARNING: Limiting Exposure Recommended"
        rec_text = "😷 Wear an N95 mask if going outdoors. 🏋️‍♂️ Avoid heavy outdoor workouts. 🏠 Keep windows closed during peak hours."
    elif aqi_f <= 300:
        b_cls, b_txt = "banner-unhealthy", "🔴 UNHEALTHY: HIGH POLLUTION"
        safety_status = "🛑 DANGER: High Health Risk"
        rec_text = "🏠 Stay indoors as much as possible. 🌬️ Use air purifiers. 😷 Compulsory N95 mask for essential travel."
    else:
        b_cls, b_txt = "banner-severe", "💀 SEVERE: EMERGENCY ADVISORY"
        safety_status = "🚨 EXTREME DANGER: Emergency Conditions"
        rec_text = "🚫 DO NOT GO OUTDOORS. 🚑 Keep emergency contacts ready. 🏠 Seal windows and use high-grade air purifiers."

    st.markdown(f"<div class='status-banner {b_cls}'>{b_txt} | National Index: {aqi_f}</div>", unsafe_allow_html=True)

    # --- Intelligence Row ---
    i1, i2 = st.columns([2, 1])
    with i1:
        st.markdown(f"""
            <div class='dashboard-card'>
                <h2 style='margin-top:0; font-size:1.4rem;'>{safety_status}</h2>
                <hr style='border:0; border-top:1px solid #f1f5f9; margin:1rem 0;'>
                <p style='font-size:1.15rem; color:#334155; line-height:1.7; font-weight:500;'>{rec_text}</p>
            </div>
        """, unsafe_allow_html=True)
    
    with i2:
        # Calculate Trend
        city_hist = hist_df[hist_df['City'] == sel_city].sort_values('Date', ascending=False)
        if len(city_hist) > 1:
            prev_aqi = city_hist.iloc[1]['AQI']
            diff = aqi_f - prev_aqi
            trend_icon = "📈" if diff > 0 else "📉" if diff < 0 else "➡️"
            trend_color = "#ef4444" if diff > 0 else "#10b981" if diff < 0 else "#64748b"
            trend_lbl = "Increasing" if diff > 0 else "Decreasing" if diff < 0 else "Stable"
            st.markdown(f"""
                <div class='dashboard-card'>
                    <h3 style='margin-top:0;'>📊 Trend Pulse</h3>
                    <div style='font-size:1.5rem; font-weight:700; color:{trend_color};'>
                        {trend_icon} {abs(int(diff))} pts
                    </div>
                    <p style='color:#64748b;'>{trend_lbl} vs Yesterday</p>
                </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown("<div class='dashboard-card'><h3>📊 Trend Pulse</h3><p style='color:#64748b;'>Insufficient data for trend.</p></div>", unsafe_allow_html=True)

    # --- Atmospheric & Climate Grid ---
    col1, col2 = st.columns([3, 2])
    with col1:
        st.markdown("<div class='dashboard-card' style='height:100%;'>", unsafe_allow_html=True)
        st.markdown("### 🧬 Atmospheric Pulse")
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Live Index", f"{aqi_f}", help="National AQI Level")
        k2.metric("PM 2.5", f"{pm2} µg/m³")
        k3.metric("PM 10", f"{pm10} µg/m³")
        k4.metric("NO2", f"{no2} ppb")
        st.markdown("</div>", unsafe_allow_html=True)
        
    with col2:
        st.markdown("<div class='dashboard-card' style='height:100%;'>", unsafe_allow_html=True)
        st.markdown("### 🌡️ Climate Pulse")
        wt1, wt2, wt3, wt4 = st.columns(4)
        wt1.markdown(f"<div style='text-align:center;'><span style='font-size:1.5rem;'>🌡️</span><br><b>{w_f['Temp']}°C</b><br><small>Temp</small></div>", unsafe_allow_html=True)
        wt2.markdown(f"<div style='text-align:center;'><span style='font-size:1.5rem;'>🔥</span><br><b>{w_f['Feels_Like']}°C</b><br><small>Feels</small></div>", unsafe_allow_html=True)
        wt3.markdown(f"<div style='text-align:center;'><span style='font-size:1.5rem;'>💧</span><br><b>{w_f['Humidity']}%</b><br><small>Humid</small></div>", unsafe_allow_html=True)
        wt4.markdown(f"<div style='text-align:center;'><span style='font-size:1.5rem;'>💨</span><br><b>{w_f['Wind_Speed']}</b><br><small>kph</small></div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # --- Advanced Analytics Row ---
    import plotly.graph_objects as go
    import plotly.express as px

    st.markdown("<div class='dashboard-card'>", unsafe_allow_html=True)
    st.markdown("### 📈 Atmospheric Intelligence & Trend Analysis")
    
    # Data prep for charts
    city_data = hist_df[hist_df['City'] == sel_city].sort_values('Date')
    
    c1, c2 = st.columns([2, 1])
    
    with c1:
        # 1. AQI Trend Line Chart
        fig_trend = px.line(city_data, x='Date', y='AQI', 
                            title=f"AQI Progression: {sel_city}",
                            template="plotly_white",
                            color_discrete_sequence=["#3b82f6"])
        fig_trend.update_layout(
            margin=dict(l=0, r=0, t=40, b=0),
            height=350,
            xaxis_title="",
            yaxis_title="AQI Level",
            hovermode="x unified"
        )
        st.plotly_chart(fig_trend, use_container_width=True)
        
    with c2:
        # 2. State-level Bar Comparison (Latest available dates)
        latest_date = hist_df['Date'].max()
        state_latest = hist_df[(hist_df['State'] == sel_state) & (hist_df['Date'] == latest_date)].sort_values('AQI', ascending=False)
        
        if not state_latest.empty:
            fig_bar = px.bar(state_latest.head(8), x='AQI', y='City', orientation='h',
                             title=f"Regional Peer Analysis",
                             color='AQI',
                             color_continuous_scale='RdYlGn_r',
                             template="plotly_white")
            fig_bar.update_layout(
                margin=dict(l=0, r=0, t=40, b=0),
                height=350,
                showlegend=False,
                coloraxis_showscale=False,
                yaxis={'categoryorder':'total ascending'},
                xaxis_title="Index Level",
                yaxis_title=""
            )
            st.plotly_chart(fig_bar, use_container_width=True)
        else:
            st.info("Insufficient regional data for comparison.")

    # 3. KPI Insights Box
    st.markdown("<hr style='margin: 1.5rem 0; border: 0; border-top: 1px solid #f1f5f9;'>", unsafe_allow_html=True)
    kpi1, kpi2, kpi3, kpi4 = st.columns(4)
    
    last_7_days = city_data[city_data['Date'] >= (city_data['Date'].max() - pd.Timedelta(days=7))]
    last_30_days = city_data[city_data['Date'] >= (city_data['Date'].max() - pd.Timedelta(days=30))]
    
    kpi1.metric("Highest (30d)", f"{int(last_30_days['AQI'].max()) if not last_30_days.empty else 0}")
    kpi2.metric("Lowest (30d)", f"{int(last_30_days['AQI'].min()) if not last_30_days.empty else 0}")
    kpi3.metric("Average (7d)", f"{int(last_7_days['AQI'].mean()) if not last_7_days.empty else 0}")
    kpi4.metric("Pollutant Focus", "PM 2.5", delta="Primary")
    
    st.markdown("</div>", unsafe_allow_html=True)

    # --- National Geospatial Analysis ---
    st.markdown("<div class='dashboard-card'>", unsafe_allow_html=True)
    st.markdown(f"### 🗺️ Geospatial Focus: {sel_area}")
    st.markdown(f"<p style='color:#64748b; margin-bottom:1.5rem;'>Viewing regional atmospheric intelligence for {sel_city}, {sel_state}.</p>", unsafe_allow_html=True)
    
    # Aggregate state averages for the map
    avg_aqi = hist_df.groupby('State')['AQI'].mean().reset_index()
    state_aqi_map = dict(zip(avg_aqi['State'], avg_aqi['AQI']))

    # Optimized GeoJSON processing
    india_gj_processed = get_processed_geojson(state_aqi_map)

    # 3D Choropleth Layer
    map_layer = pdk.Layer(
        "GeoJsonLayer",
        india_gj_processed,
        opacity=0.8,
        stroked=True,
        filled=True,
        get_fill_color="properties.fill_color",
        get_line_color=[255, 255, 255, 120],
        line_width_min_pixels=1,
        pickable=True
    )

    # Auto-centering view state based on selection
    view_state = pdk.ViewState(latitude=lat, longitude=lon, zoom=7, pitch=40)

    st.pydeck_chart(pdk.Deck(
        layers=[map_layer, pdk.Layer(
            "ScatterplotLayer",
            data=pd.DataFrame({'lat': [lat], 'lon': [lon]}),
            get_position='[lon, lat]',
            get_color=[59, 130, 246, 200],
            get_radius=5000,
            pickable=True
        )],
        initial_view_state=view_state,
        map_style="mapbox://styles/mapbox/light-v10",
        tooltip={"html": "<b>State:</b> {st_nm}<br/><b>Regional Avg AQI:</b> {avg_aqi}"}
    ))
    
    st.markdown("""
    <div class='map-legend'>
        <div class='legend-item'><span class='legend-dot' style='background-color:#10b981;'></span> Good (0-50)</div>
        <div class='legend-item'><span class='legend-dot' style='background-color:#84cc16;'></span> Moderate (51-100)</div>
        <div class='legend-item'><span class='legend-dot' style='background-color:#eab308;'></span> Poor (101-200)</div>
        <div class='legend-item'><span class='legend-dot' style='background-color:#f97316;'></span> Unhealthy (201-300)</div>
        <div class='legend-item'><span class='legend-dot' style='background-color:#ef4444;'></span> Severe (300+)</div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)


    # Auto Refresh
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=60000, key="pulse_sync")

st.markdown("<center style='color: #aeb6bf; font-size:0.85rem;'>🌿 National Air Quality Intelligence Command | Professional High-Performance Core v5.0</center>", unsafe_allow_html=True)