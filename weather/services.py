import requests
from datetime import datetime, timezone

ONE_HPA = 0.0295300  # NWS conversion factor (hPa/mb to inHg)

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
    return datetime.fromtimestamp(unix_time, tz=timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')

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
        
    altim_inhg = hpa_to_inhg(raw_metar['altim']) if 'altim' in raw_metar else None

    # Build a clean list of (Label, Value) pairs for the template
    formatted_rows = []
    for key, value in raw_metar.items():
        label = METAR_PRETTY_DATA.get(key, key)
        formatted_rows.append((label, value))

    if altim_inhg:
        formatted_rows.append(("Altimeter Setting (inHg)", altim_inhg))

    return {
        "icao": airport_code,
        "raw": raw_metar.get("rawOb", ""),
        "name": raw_metar.get("name", airport_code),
        "rows": formatted_rows,
    }
