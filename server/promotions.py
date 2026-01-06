import requests
from typing import List, Dict
from datetime import datetime

# Expected feed schema:
# [
#   {
#     "merchantName": "店名",
#     "address": "地址",
#     "lat": 30.27,
#     "lng": 120.15,
#     "discountType": "percent|amount",
#     "discountValue": 0.3,  # 30% 或 50 表示¥50
#     "discountContent": "买一送一/满100减30",
#     "category": "餐饮",
#     "activityTags": ["满减","买赠"],
#     "source": "xx平台",
#     "sourceUrl": "https://example.com",
#     "validEnd": "2026-01-31"
#   }
# ]

def fetch_feed(url: str) -> List[Dict]:
  try:
    r = requests.get(url, timeout=10)
    r.raise_for_status()
    data = r.json()
    if isinstance(data, list):
      return data
    return []
  except Exception:
    return []

def compute_score(item: Dict) -> float:
  base = 0.0
  if item.get("discountType") == "percent":
    # 30% -> 0.3 -> score 0.3
    base = float(item.get("discountValue") or 0.0)
  elif item.get("discountType") == "amount":
    # ¥50 -> normalized, assume 100元满减计 0.5
    val = float(item.get("discountValue") or 0.0)
    base = min(val / 100.0, 1.0)
  # Freshness bonus
  try:
    valid_end = item.get("validEnd")
    if valid_end:
      dt = datetime.strptime(valid_end, "%Y-%m-%d")
      days_left = (dt - datetime.now()).days
      if days_left >= 0:
        base += min(days_left / 30.0, 1.0) * 0.2
  except Exception:
    pass
  return round(base, 4)

