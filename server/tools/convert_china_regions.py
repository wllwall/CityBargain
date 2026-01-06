import json
from pathlib import Path

# Paths
ROOT = Path(__file__).resolve().parent.parent.parent
DATA_DIR = ROOT / "server" / "data"
OUT_FILE = ROOT / "src" / "data" / "china-regions.json"
DATA_DIR.mkdir(parents=True, exist_ok=True)

def load_json(path: Path):
  with path.open("r", encoding="utf-8") as f:
    return json.load(f)

def save_json(path: Path, data):
  path.parent.mkdir(parents=True, exist_ok=True)
  with path.open("w", encoding="utf-8") as f:
    json.dump(data, f, ensure_ascii=False, indent=2)

def build_tree(cities, admin1_map, admin2_map):
  provinces = {}
  for c in cities:
    prov_code = f"CN.{c.get('admin1')}"
    prov_name = admin1_map.get(prov_code, {}).get("name")
    if not prov_name:
      # skip if unknown province name
      continue
    city_name = c.get("name")
    lat = float(c.get("lat"))
    lng = float(c.get("lng"))
    admin2_code = c.get("admin2")
    city_code = f"CN.{c.get('admin1')}.{admin2_code}" if admin2_code else f"CN.{c.get('admin1')}.{city_name}"
    if prov_name not in provinces:
      provinces[prov_name] = {
        "text": prov_name,
        "value": prov_code,
        "children": []
      }
    # admin2_map may provide proper city name; fallback to dataset name
    city_map_name = admin2_map.get(city_code, {}).get("name")
    text = city_map_name or city_name
    provinces[prov_name]["children"].append({
      "text": text,
      "value": city_code,
      "lat": lat,
      "lng": lng,
      "children": []  # districts omitted for performance
    })
  # sort cities under provinces
  result = []
  for prov in sorted(provinces.values(), key=lambda x: x["text"]):
    prov["children"] = sorted(prov["children"], key=lambda x: x["text"])
    result.append(prov)
  return result

def main():
  cities_path = DATA_DIR / "cities.json"
  admin1_path = DATA_DIR / "admin1.json"
  admin2_path = DATA_DIR / "admin2.json"
  if not (cities_path.exists() and admin1_path.exists()):
    raise FileNotFoundError("Missing source files. Please download cities.json, admin1.json and admin2.json into server/data")
  cities_all = load_json(cities_path)
  admin1_map = load_json(admin1_path)
  admin2_map = load_json(admin2_path) if admin2_path.exists() else {}
  # filter China entries
  cn_cities = [c for c in cities_all if c.get("country") == "CN"]
  tree = build_tree(cn_cities, admin1_map, admin2_map)
  save_json(OUT_FILE, tree)
  print(f"Done. Wrote {OUT_FILE} with {len(tree)} provinces.")

if __name__ == "__main__":
  main()

