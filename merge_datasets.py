import pandas as pd
import numpy as np
import os

# --- Constants & Lookup Database (from generate_data.py) ---
cities_geo = {
    "Delhi": {"State": "Delhi", "Lat": 28.6139, "Long": 77.2090},
    "Gurugram": {"State": "Haryana", "Lat": 28.4595, "Long": 77.0266},
    "Faridabad": {"State": "Haryana", "Lat": 28.4089, "Long": 77.3178},
    "Noida": {"State": "Uttar Pradesh", "Lat": 28.5355, "Long": 77.3910},
    "Amritsar": {"State": "Punjab", "Lat": 31.6340, "Long": 74.8723},
    "Ludhiana": {"State": "Punjab", "Lat": 30.9010, "Long": 75.8573},
    "Jaipur": {"State": "Rajasthan", "Lat": 26.9124, "Long": 75.7873},
    "Lucknow": {"State": "Uttar Pradesh", "Lat": 26.8467, "Long": 80.9462},
    "Kanpur": {"State": "Uttar Pradesh", "Lat": 26.4499, "Long": 80.3319},
    "Varanasi": {"State": "Uttar Pradesh", "Lat": 25.3176, "Long": 82.9739},
    "Mumbai": {"State": "Maharashtra", "Lat": 19.0760, "Long": 72.8777},
    "Pune": {"State": "Maharashtra", "Lat": 18.5204, "Long": 73.8567},
    "Ahmedabad": {"State": "Gujarat", "Lat": 23.0225, "Long": 72.5714},
    "Surat": {"State": "Gujarat", "Lat": 21.1702, "Long": 72.8311},
    "Bengaluru": {"State": "Karnataka", "Lat": 12.9716, "Long": 77.5946},
    "Chennai": {"State": "Tamil Nadu", "Lat": 13.0827, "Long": 80.2707},
    "Hyderabad": {"State": "Telangana", "Lat": 17.3850, "Long": 78.4867},
    "Kolkata": {"State": "West Bengal", "Lat": 22.5726, "Long": 88.3639},
    "Patna": {"State": "Bihar", "Lat": 25.5941, "Long": 85.1376},
}

def fill_geo(row):
    if pd.isna(row['Lat']) or pd.isna(row['Long']):
        geo = cities_geo.get(row['City'])
        if geo:
            return pd.Series([geo['State'], geo['Lat'], geo['Long']])
    return pd.Series([row['State'], row['Lat'], row['Long']])

def impute_health(row):
    aqi = row['AQI']
    if pd.isna(aqi): return row
    # Simple versions of lifestyle logic
    sleep = 8.5 - (aqi / 400) * 2.5 + np.random.normal(0, 0.2)
    energy = np.clip(10 - (aqi / 400) * 8 + np.random.normal(0, 0.5), 1, 10)
    productivity = (8 * energy * (sleep/8)) * 1.2
    
    if pd.isna(row['Sleep Hours']): row['Sleep Hours'] = round(sleep, 1)
    if pd.isna(row['Energy Level']): row['Energy Level'] = int(energy)
    if pd.isna(row['Productivity Score']): row['Productivity Score'] = round(productivity, 2)
    if pd.isna(row['Health Risk Level']):
        if aqi <= 100: row['Health Risk Level'] = 'Low Risk'
        elif aqi <= 200: row['Health Risk Level'] = 'Moderate Risk'
        else: row['Health Risk Level'] = 'High Risk'
    return row

# 1. Load Datasets
print("Loading datasets...")
df_hist = pd.read_csv('Air Quality India.csv')
df_new = pd.read_csv('air_quality_lifestyle_impact.csv')

# 2. Standardize Hist
print("Standardizing History...")
# Hist columns: ['City', 'Date', 'PM2.5', 'PM10', 'NO', 'NO2', 'NOx', 'NH3', 'CO', 'SO2', 'O3', 'Benzene', 'Toluene', 'Xylene', 'AQI', 'AQI_Bucket']
df_hist['State'] = np.nan
df_hist['Lat'] = np.nan
df_hist['Long'] = np.nan
df_hist['Sleep Hours'] = np.nan
df_hist['Energy Level'] = np.nan
df_hist['Productivity Score'] = np.nan
df_hist['Health Risk Level'] = df_hist['AQI_Bucket'] # Rough mapping

# 3. Concatenate
print("Merging records...")
df_master = pd.concat([df_hist, df_new], ignore_index=True)

# 4. Filter to Cities we have Geo for (to keep manifest clean)
df_master = df_master[df_master['City'].isin(cities_geo.keys())]

# 5. Enrich Geo
print("Applying Geo-Lookups...")
df_master[['State', 'Lat', 'Long']] = df_master.apply(fill_geo, axis=1)

# 6. Impute Health
print("Calculating Wellness Baselines...")
df_master = df_master.apply(impute_health, axis=1)

# 7. Final Clean
print("Final cleaning & deduplication...")
df_master['Date'] = pd.to_datetime(df_master['Date'], format='mixed', dayfirst=True)
df_master.sort_values(['City', 'Date'], ascending=[True, False], inplace=True)
df_master.drop_duplicates(subset=['City', 'Date'], keep='first', inplace=True)

# 8. Export to Excel (Top columns only)
cols = ['Date', 'State', 'City', 'AQI', 'PM2.5', 'PM10', 'NO2', 'Lat', 'Long', 'Sleep Hours', 'Energy Level', 'Productivity Score', 'Health Risk Level']
df_final = df_master[cols].dropna(subset=['AQI', 'Date', 'City'])

output_file = 'final_india_aqi_dataset.xlsx'
df_final.head(3000).to_excel(output_file, index=False) # Export chunk for performance

print(f"SUCCESS: Merged Dataset created as {output_file}")
print("\n--- PREVIEW OF MERGED DATA ---")
print(df_final.head())
