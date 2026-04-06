import requests
import json

def download_and_prepare_geojson():
    url = "https://raw.githubusercontent.com/geohacker/india/master/state/india_state.geojson"
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        for feature in data['features']:
            # Normalizing NAME_1 to st_nm as per user prompt requirements
            feature['properties']['st_nm'] = feature['properties'].get('NAME_1', 'Unknown')
            
        with open('india_states.geojson', 'w') as f:
            json.dump(data, f)
        print("Successfully prepared india_states.geojson")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    download_and_prepare_geojson()
