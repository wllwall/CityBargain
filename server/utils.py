import math

def to_distance_text(lat1: float, lon1: float, lat2: float, lon2: float) -> str:
  R = 6371000.0
  def rad(v: float) -> float:
    return v * math.pi / 180.0
  dlat = rad(lat2 - lat1)
  dlon = rad(lon2 - lon1)
  a = math.sin(dlat / 2) ** 2 + math.cos(rad(lat1)) * math.cos(rad(lat2)) * math.sin(dlon / 2) ** 2
  c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
  meters = R * c
  if meters < 1000:
    return f"{int(round(meters))}m"
  km = meters / 1000.0
  return f"{km:.1f}km"
