import requests
from metar import Metar
from datetime import datetime, timezone

ONE_HPA = 0.0295300  # NWS conversion factor (hPa/mb to inHg)

# Deprecated, but helpful for building layout
METAR_PRETTY_DATA = {
    'icaoId': "Airport ICAO Code",
    'receiptTime': "Receipt Time (UTC)",
    'obsTime': "Observation Time",
    'reportTime': "Report Time (UTC)",
    'temp': "Temperature (°C)",
    'dewp': "Dew Point (°C)",
    'wdir': "Wind Direction (°)",
    'wspd': "Wind Speed (kt)",
    'wgst': "Gusting (kt)",
    'visib': "Visibility (SM)",
    'altim': "Altimeter Setting (hPa)",
    'slp': "Sea-Level Pressure (hPa)",
    'qcField': "Quality Control Flag",
    'wxString': "Weather Condition",
    'metarType': "Report Type",
    'rawOb': "Raw METAR Text",
    'lat': "Latitude",
    'lon': "Longitude",
    'elev': "Aerodrome Elevation (m)",
    'name': "Aerodrome Name",
    'cover': "Dominant Sky Cover",
    'clouds': "Cloud Layers",
    'fltCat': "Flight Category",
}

def convert_time(unix_time):
    return datetime.fromtimestamp(unix_time, tz=timezone.utc).strftime('%A  %B %d %Y %H:%M:%S UTC')

def convert_iso_time(iso_time):
    return datetime.fromisoformat(iso_time).strftime('%A  %B %d %Y %H:%M:%S UTC')

def hpa_to_inhg(pressure):
    return round(pressure * ONE_HPA, 2)

def fetch_metar(airport_code):
    airport_code = airport_code.upper().strip()
    url = f"https://aviationweather.gov/api/site/metar?ids={airport_code}&format=json"
    
    # AviationWeather.gov recommends a custom User-Agent header
    headers = {"User-Agent": "MyMetarApp/1.0"}
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    
    data = response.json()
    if not data:
        return None

    raw_metar = data[0]
    
    # Format timestamps and add calculated fields
    if 'obsTime' in raw_metar and isinstance(raw_metar['obsTime'], int):
        raw_metar['obsTime'] = convert_time(raw_metar['obsTime'])

    if 'receiptTime' in raw_metar:
        raw_metar['receiptTime'] = convert_iso_time(raw_metar['receiptTime'])

    if 'reportTime' in raw_metar:
        raw_metar['reportTime'] = convert_iso_time(raw_metar['reportTime'])



    altim_inhg = hpa_to_inhg(raw_metar['altim']) if 'altim' in raw_metar else None

    slp_inhg = hpa_to_inhg(raw_metar['slp']) if 'slp' in raw_metar else None

    if altim_inhg:
        raw_metar['altim'] = altim_inhg

    if slp_inhg:
        raw_metar['slp'] = slp_inhg

    # Use the metar library to translate the cloud layer object into 
    # a humam readable list
    raw = raw_metar['rawOb']
    obs = Metar.Metar(raw)

    layer_list = obs.sky_conditions().split('; ')
    layer_list = [x.capitalize() for x in layer_list]

    raw_metar['clouds'] = layer_list

    raw_metar['wxString'] = obs.present_weather().capitalize()

    
    return raw_metar

