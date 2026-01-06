import requests
from typing import List, Dict
from .config import AMAP_KEY, POI_RADIUS

def fetch_amap_pois(lng: float, lat: float, label: str, types: str = None, keyword: str = None) -> List[Dict]:
  if not AMAP_KEY:
    return []
  url = "https://restapi.amap.com/v3/place/around"
  out: List[Dict] = []
  seen = set()
  for page in range(1, 8):
    params = {
      "key": AMAP_KEY,
      "location": f"{lng},{lat}",
      **({"types": types} if types else {}),
      **({"keywords": keyword} if keyword else {}),
      "radius": POI_RADIUS,
      "output": "json",
      "extensions": "base",
      "page": page,
      "offset": 50,
      "sortrule": "distance",
    }
    try:
      r = requests.get(url, params=params, timeout=10)
      r.raise_for_status()
      data = r.json()
      pois = data.get("pois", [])
      if not pois:
        break
      for p in pois:
        pid = p.get("id")
        if not pid or pid in seen:
          continue
        seen.add(pid)
        loc = p.get("location", "")
        try:
          plng, plat = [float(x) for x in loc.split(",")]
        except Exception:
          plng, plat = 0.0, 0.0
        if plng == 0.0 and plat == 0.0:
          continue
        out.append({
          "provider": "amap",
          "poi_id": pid,
          "name": p.get("name"),
          "address": p.get("address") or "",
          "phone": p.get("tel") or None,
          "lat": plat,
          "lng": plng,
          "category": label,
        })
    except Exception:
      continue
  return out
