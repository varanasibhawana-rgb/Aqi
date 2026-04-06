# 🌿 India Air Quality Intelligence Dashboard v5.0

A production-grade, interactive environmental intelligence system built with **Streamlit**, **PyDeck**, and **Real-time APIs**. This dashboard provides hyper-local air quality insights and health recommendations for over 500+ locations across India.

![Dashboard Preview](https://github.com/your-username/your-repo-name/raw/main/screenshot.png) *(Replace with your actual screenshot URL after uploading)*

## 🚀 Key Features

- **🔐 Command Center Access**: Secure, high-contrast administrator terminal with encoded passkey entry.
- **🛰️ Satellite Geolocation**: Automatic browser-based location detection with a "Satellite Link" visual interface.
- **🗺️ 3D Geospatial Intelligence**: National-level choropleth map using PyDeck and GeoJSON, featuring dynamic state-level AQI averaging.
- **🌡️ Atmospheric Pulse**: Real-time data from **WAQI** and **OpenWeather** APIs for AQI, PM2.5, NO2, Temperature, and Wind Speed.
- **📊 Trend Intelligence**: Temporal analysis with Plotly, showing weekly/monthly progression and regional peer comparisons.
- **💡 Smart Health Advisor**: Dynamic, emoticon-rich health recommendations and "Safety Status" (Safe/Warning/Danger) for outdoor activities.

## 🛠️ Setup & Installation

1.  **Clone the Repository**:
    ```bash
    git clone https://github.com/your-username/your-repo-name.git
    cd your-repo-name
    ```
2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Run Locally**:
    ```bash
    streamlit run app.py
    ```

## 🔒 Configuration & Secrets

The application requires API keys from WAQI and OpenWeather. Create a `.streamlit/secrets.toml` file locally:
```toml
AQICN_TOKEN = "your_waqi_token"
OPENWEATHER_API_KEY = "your_openweather_key"
```
*(Note: `.gitignore` is pre-configured to keep these secrets safe from public view.)*

## 🌐 Public Deployment

This dashboard is optimized for **Streamlit Cloud**. To deploy:
1. Push your code to GitHub.
2. Connect your GitHub account to [Streamlit Cloud](https://share.streamlit.io/).
3. Set your API keys in the **Streamlit Cloud Secrets** settings.

---
🌿 **National Air Quality Intelligence Core | Professional High-Performance Core v5.0**
