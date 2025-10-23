import requests

import requests

def get_coordinates_from_location(location_name):
    """
    Uses OpenStreetMap Nominatim API to get latitude and longitude from a place name.
    """
    try:
        url = f"https://nominatim.openstreetmap.org/search"
        params = {"q": location_name, "format": "json"}
        response = requests.get(url, params=params, headers={'User-Agent': 'sanchaar-app'})
        data = response.json()
        

        if data:
            lat = float(data[0]["lat"])
            lon = float(data[0]["lon"])
            return lat, lon
        else:
            return None, None
    except Exception as e:
        print("Geocoding error:", e)
        return None, None

        #distance calculation function if needed in future
# accounts/utils.py
# accounts/utils.py
