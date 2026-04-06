import pandas as pd
import os

# Load existing data
file_path = "final_india_aqi_dataset.xlsx"
if os.path.exists(file_path):
    df_raw = pd.read_excel(file_path)
    
    # Required columns
    required_cols = ["Date", "City", "AQI", "Lat", "Long"]
    
    # Check which ones exist and subset
    available_cols = [c for c in required_cols if c in df_raw.columns]
    df_hist = df_raw[available_cols].copy()
    
    # Convert Date to datetime and format as string
    df_hist['Date'] = pd.to_datetime(df_hist['Date']).dt.strftime('%Y-%m-%d')
    
    # Save as CSV
    df_hist.to_csv("aqi_historical.csv", index=False)
    print("SUCCESS: aqi_historical.csv initialized with {} records.".format(len(df_hist)))
else:
    print("ERROR: final_india_aqi_dataset.xlsx not found.")
