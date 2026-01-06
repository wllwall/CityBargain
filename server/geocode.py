import requests
from typing import Dict
from .config import AMAP_KEY

def reverse_geocode(lng: float, lat: float) -> Dict:
  if not AMAP_KEY:
    return {}
  url = "https://restapi.amap.com/v3/geocode/regeo"
  params = {
    "key": AMAP_KEY,
    "location": f"{lng},{lat}",
    "extensions": "base",
    "radius": 1000,
  }
  try:
    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()
    comp = ((data or {}).get("regeocode") or {}).get("addressComponent") or {}
    city = comp.get("city") or comp.get("province") or ""
    district = comp.get("district") or ""
    province = comp.get("province") or ""
    return {"city": city if isinstance(city, str) else "", "district": district, "province": province}
  except Exception:
    return {}

def forward_geocode(address: str) -> Dict:
  if not AMAP_KEY:
    return {}
  url = "https://restapi.amap.com/v3/geocode/geo"
  params = {
    "key": AMAP_KEY,
    "address": address,
  }
  try:
    r = requests.get(url, params=params, timeout=10)
    r.raise_for_status()
    data = r.json()
    geocodes = data.get("geocodes") or []
    if not geocodes:
      return {}
    loc = geocodes[0].get("location") or ""
    if not loc or "," not in loc:
      return {}
    lng_str, lat_str = loc.split(",")
    return {"lng": float(lng_str), "lat": float(lat_str)}
  except Exception:
    return {}
