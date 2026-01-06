import os
from pathlib import Path

def _load_env_from_file():
  try:
    root = Path(__file__).resolve().parent.parent
    env_path = root / "env" / ".env"
    if not env_path.exists():
      return
    with env_path.open("r", encoding="utf-8") as f:
      for line in f:
        s = line.strip()
        if not s or s.startswith("#"):
          continue
        if "=" in s:
          k, v = s.split("=", 1)
          k = k.strip()
          v = v.strip().strip("'").strip('"')
          os.environ.setdefault(k, v)
  except Exception:
    pass

_load_env_from_file()
AMAP_KEY = os.environ.get("AMAP_KEY", "")
DEFAULT_LAT = float(os.environ.get("DEFAULT_LAT", "30.2741"))
DEFAULT_LNG = float(os.environ.get("DEFAULT_LNG", "120.1551"))
POI_RADIUS = int(os.environ.get("POI_RADIUS", "2000"))
POI_KEYWORDS = os.environ.get("POI_KEYWORDS", "餐饮,生鲜,便利店,小吃").split(",")
REFRESH_INTERVAL_MIN = int(os.environ.get("REFRESH_INTERVAL_MIN", "30"))

# 高德 types 顶级类目映射（更稳定，命中更多）
# 参考：https://lbs.amap.com/api/webservice/guide/api/search#text
# 050000 餐饮服务，060000 购物服务，070000 生活服务
# 060100 超市（近似生鲜），060200 便利店，050100 小吃快餐店
POI_TYPES = {
  "餐饮": "050000",
  "生鲜": "060100",
  "便利店": "060200",
  "小吃": "050100",
}

# Promotions feed config
PROMO_FEEDS = [s for s in os.environ.get("PROMO_FEEDS", "").split(",") if s.strip()]
REFRESH_PROMO_MIN = int(os.environ.get("REFRESH_PROMO_MIN", "10"))
