import requests
import json

# Test data untuk compare endpoint
locations = [
    {"lat": -7.282897, "lon": 112.794822, "name": "Lokasi A"},
    {"lat": -7.285, "lon": 112.800, "name": "Lokasi B"}
]

# URL encode the locations parameter
locations_json = json.dumps(locations)
url = f"http://localhost:8000/api/v1/locations/compare?locations={locations_json}&category=coffee_shop"

print(f"Testing URL: {url}")
print("\nMaking request...")

try:
    response = requests.get(url)
    print(f"Status Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    
    if response.status_code == 200:
        data = response.json()
        print("\nResponse Data:")
        print(json.dumps(data, indent=2))
    else:
        print(f"\nError Response: {response.text}")
        
except Exception as e:
    print(f"Error: {e}")