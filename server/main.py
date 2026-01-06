from fastapi import FastAPI, Depends, Query, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
from sqlalchemy.orm import Session
from datetime import datetime
from .db import Base, engine, SessionLocal, ensure_schema
from .models import Discount, Collect
from .schemas import DiscountCreate, DiscountOut, CollectToggle
from .utils import to_distance_text
from .poi import fetch_amap_pois
from .config import DEFAULT_LAT, DEFAULT_LNG, POI_KEYWORDS, REFRESH_INTERVAL_MIN, POI_TYPES, PROMO_FEEDS, REFRESH_PROMO_MIN
from .promotions import fetch_feed, compute_score
from .geocode import reverse_geocode, forward_geocode
import threading
import time

app = FastAPI()
app.add_middleware(
  CORSMiddleware,
  allow_origins=["*"],
  allow_credentials=True,
  allow_methods=["*"],
  allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)
ensure_schema()

def get_db():
  db = SessionLocal()
  try:
    yield db
  finally:
    db.close()

last_refresh_time = None
last_counts = {}

@app.get("/health")
def health():
  return {"ok": True, "last_refresh_time": last_refresh_time}

def upsert_pois(db: Session, lat: float, lng: float):
  # 优先使用 types 映射，命中更高；无映射时回落 keywords
  for label, types in POI_TYPES.items():
    items = fetch_amap_pois(lng, lat, label, types=types)
    for it in items:
      rid = f"{it['provider']}-{it['poi_id']}"
      exist = db.query(Discount).filter(Discount.id == rid).first()
      if exist:
        exist.merchantName = it["name"]
        exist.category = label
        exist.address = it["address"]
        exist.phone = it["phone"]
        exist.latitude = it["lat"]
        exist.longitude = it["lng"]
        exist.publishTime = datetime.now().strftime("%Y-%m-%d %H:%M")
      else:
        d = Discount(
          id=rid,
          merchantName=it["name"],
          discountContent=f"{label}优惠",
          category=label,
          address=it["address"],
          phone=it["phone"],
          validStart=datetime.now().strftime("%Y-%m-%d"),
          validEnd=datetime.now().strftime("%Y-%m-%d"),
          publishTime=datetime.now().strftime("%Y-%m-%d %H:%M"),
          latitude=it["lat"],
          longitude=it["lng"],
          publisher="POI",
        )
        db.add(d)
    db.commit()
  # keywords 回落补充
  for kw in POI_KEYWORDS:
    items = fetch_amap_pois(lng, lat, kw, keyword=kw)
    for it in items:
      rid = f"{it['provider']}-{it['poi_id']}"
      exist = db.query(Discount).filter(Discount.id == rid).first()
      if exist:
        continue
      else:
        d = Discount(
          id=rid,
          merchantName=it["name"],
          discountContent=f"{kw}优惠",
          category=kw,
          address=it["address"],
          phone=it["phone"],
          validStart=datetime.now().strftime("%Y-%m-%d"),
          validEnd=datetime.now().strftime("%Y-%m-%d"),
          publishTime=datetime.now().strftime("%Y-%m-%d %H:%M"),
          latitude=it["lat"],
          longitude=it["lng"],
          publisher="POI",
        )
        db.add(d)
    db.commit()
  global last_refresh_time, last_counts
  last_refresh_time = datetime.now().strftime("%Y-%m-%d %H:%M")
  cat_counts = {}
  for kw in POI_KEYWORDS:
    cat_counts[kw] = db.query(Discount).filter(Discount.category == kw).count()
  last_counts = cat_counts

def upsert_promotions(db: Session):
  for url in PROMO_FEEDS:
    items = fetch_feed(url)
    for it in items:
      rid = f"promo-{hash((it.get('merchantName'), it.get('discountContent'), it.get('sourceUrl')))}"
      exist = db.query(Discount).filter(Discount.id == rid).first()
      if exist:
        exist.merchantName = it.get("merchantName") or exist.merchantName
        exist.discountContent = it.get("discountContent") or exist.discountContent
        exist.discountType = it.get("discountType")
        exist.discountValue = it.get("discountValue")
        exist.category = it.get("category") or exist.category
        exist.address = it.get("address") or exist.address
        exist.phone = exist.phone
        exist.validEnd = it.get("validEnd") or exist.validEnd
        exist.latitude = float(it.get("lat") or exist.latitude)
        exist.longitude = float(it.get("lng") or exist.longitude)
        exist.activityTags = ",".join(it.get("activityTags") or []) or exist.activityTags
        exist.source = it.get("source")
        exist.sourceUrl = it.get("sourceUrl")
        exist.fetchedAt = datetime.now().strftime("%Y-%m-%d %H:%M")
      else:
        d = Discount(
          id=rid,
          merchantName=it.get("merchantName"),
          discountContent=it.get("discountContent") or "",
          discountType=it.get("discountType"),
          discountValue=it.get("discountValue"),
          category=it.get("category") or "其他",
          address=it.get("address") or "",
          phone=None,
          validStart=datetime.now().strftime("%Y-%m-%d"),
          validEnd=it.get("validEnd") or datetime.now().strftime("%Y-%m-%d"),
          publishTime=datetime.now().strftime("%Y-%m-%d %H:%M"),
          latitude=float(it.get("lat") or 0.0),
          longitude=float(it.get("lng") or 0.0),
          publisher="PROMO",
          activityTags=",".join(it.get("activityTags") or []),
          source=it.get("source"),
          sourceUrl=it.get("sourceUrl"),
          fetchedAt=datetime.now().strftime("%Y-%m-%d %H:%M"),
        )
        db.add(d)
    db.commit()

@app.on_event("startup")
def startup_refresh():
  db = SessionLocal()
  try:
    upsert_pois(db, DEFAULT_LAT, DEFAULT_LNG)
    upsert_promotions(db)
  finally:
    db.close()
  def loop():
    while True:
      time.sleep(REFRESH_INTERVAL_MIN * 60)
      db2 = SessionLocal()
      try:
        upsert_pois(db2, DEFAULT_LAT, DEFAULT_LNG)
      finally:
        db2.close()
  t = threading.Thread(target=loop, daemon=True)
  t.start()
  def loop_promos():
    while True:
      time.sleep(REFRESH_PROMO_MIN * 60)
      db3 = SessionLocal()
      try:
        upsert_promotions(db3)
      finally:
        db3.close()
  t2 = threading.Thread(target=loop_promos, daemon=True)
  t2.start()

@app.get("/v1/admin/refresh")
def admin_refresh(lat: float = DEFAULT_LAT, lng: float = DEFAULT_LNG, db: Session = Depends(get_db)):
  upsert_pois(db, lat, lng)
  return {"ok": True}

@app.get("/v1/admin/status")
def admin_status():
  return {"last_refresh_time": last_refresh_time, "counts": last_counts}

@app.get("/v1/admin/config")
def admin_config():
  from .config import AMAP_KEY, DEFAULT_LAT, DEFAULT_LNG, POI_RADIUS, POI_KEYWORDS, REFRESH_INTERVAL_MIN
  return {
    "amap_key_set": bool(AMAP_KEY),
    "default_lat": DEFAULT_LAT,
    "default_lng": DEFAULT_LNG,
    "poi_radius": POI_RADIUS,
    "poi_keywords": POI_KEYWORDS,
    "refresh_interval_min": REFRESH_INTERVAL_MIN,
  }

@app.delete("/v1/admin/seed/clear")
def admin_clear_seed(db: Session = Depends(get_db)):
  # 删除非POI来源的示例数据
  rows = db.query(Discount).filter(
    ~Discount.id.like("amap-%")
  ).all()
  count = 0
  for r in rows:
    db.delete(r)
    count += 1
  db.commit()
  return {"deleted": count}
@app.get("/v1/admin/seed/clear")
def admin_clear_seed_get(db: Session = Depends(get_db)):
  rows = db.query(Discount).filter(~Discount.id.like("amap-%")).all()
  count = 0
  for r in rows:
    db.delete(r)
    count += 1
  db.commit()
  return {"deleted": count}

@app.get("/v1/admin/poi/test")
def admin_poi_test(lat: float = DEFAULT_LAT, lng: float = DEFAULT_LNG, types: str = "050000"):
  import requests
  from .config import AMAP_KEY, POI_RADIUS
  url = "https://restapi.amap.com/v3/place/around"
  params = {
    "key": AMAP_KEY,
    "location": f"{lng},{lat}",
    "types": types,
    "radius": POI_RADIUS,
    "output": "json",
    "extensions": "base",
    "page": 1,
    "offset": 50,
    "sortrule": "distance",
  }
  try:
    r = requests.get(url, params=params, timeout=10)
    data = r.json()
    return {
      "status": data.get("status"),
      "info": data.get("info"),
      "infocode": data.get("infocode"),
      "count": len(data.get("pois", [])),
    }
  except Exception as e:
    return {"error": str(e)}

@app.post("/v1/admin/promo/refresh")
def admin_promo_refresh(db: Session = Depends(get_db)):
  upsert_promotions(db)
  return {"ok": True, "feeds": PROMO_FEEDS}

@app.get("/v1/geocode/reverse")
def geocode_reverse(lat: float, lng: float):
  data = reverse_geocode(lng, lat)
  return data

@app.get("/v1/geocode/forward")
def geocode_forward(address: str):
  data = forward_geocode(address)
  return data

@app.get("/v1/discounts")
def list_discounts(
  lat: float = Query(...),
  lng: float = Query(...),
  category: Optional[str] = None,
  q: Optional[str] = None,
  openid: Optional[str] = None,
  sort: Optional[str] = None,  # distance|best
  db: Session = Depends(get_db),
):
  ds = db.query(Discount).all()
  if category:
    ds = [d for d in ds if d.category == category]
  if q:
    ds = [d for d in ds if (q in d.merchantName) or (q in d.discountContent)]
  col_map = {}
  if openid:
    cs = db.query(Collect).filter(Collect.openid == openid).all()
    for c in cs:
      col_map[c.discountId] = True
  out: list[DiscountOut] = []
  for d in ds:
    dist = to_distance_text(lat, lng, d.latitude, d.longitude)
    score = 0.0
    try:
      if d.discountType == "percent" and d.discountValue:
        score += float(d.discountValue)
      elif d.discountType == "amount" and d.discountValue:
        score += min(float(d.discountValue) / 100.0, 1.0)
    except:
      pass
    out.append(DiscountOut(
      id=d.id,
      merchantName=d.merchantName,
      discountContent=d.discountContent,
      discountType=d.discountType,
      discountValue=d.discountValue,
      category=d.category,
      address=d.address,
      phone=d.phone,
      validTime={"start": d.validStart, "end": d.validEnd},
      publishTime=d.publishTime,
      activityTags=d.activityTags,
      source=d.source,
      sourceUrl=d.sourceUrl,
      latitude=d.latitude,
      longitude=d.longitude,
      distance=dist,
      isCollected=bool(col_map.get(d.id, False)),
      publisher=d.publisher,
      score=score,
    ))
  def to_num(s: str) -> float:
    try:
      return float(s.replace("km", "")) * 1000 if "km" in s else float(s.replace("m", ""))
    except:
      return 1e12
  if sort == "best":
    out.sort(key=lambda x: (-(x.score or 0.0), to_num(x.distance)))
  else:
    out.sort(key=lambda x: to_num(x.distance))
  return {"list": [o.model_dump() for o in out]}

@app.get("/v1/discounts/{id}")
def get_discount(id: str, lat: float, lng: float, openid: Optional[str] = None, db: Session = Depends(get_db)):
  d = db.query(Discount).filter(Discount.id == id).first()
  if not d:
    raise HTTPException(status_code=404, detail="discount not found")
  dist = to_distance_text(lat, lng, d.latitude, d.longitude)
  collected = False
  if openid:
    collected = db.query(Collect).filter(Collect.openid == openid, Collect.discountId == id).first() is not None
  return {
    "item": DiscountOut(
      id=d.id,
      merchantName=d.merchantName,
      discountContent=d.discountContent,
      category=d.category,
      address=d.address,
      phone=d.phone,
      validTime={"start": d.validStart, "end": d.validEnd},
      publishTime=d.publishTime,
      latitude=d.latitude,
      longitude=d.longitude,
      distance=dist,
      isCollected=collected,
      publisher=d.publisher,
    ).model_dump()
  }

@app.post("/v1/discounts")
def create_discount(body: DiscountCreate, db: Session = Depends(get_db)):
  now = datetime.now().strftime("%Y-%m-%d %H:%M")
  rid = f"{int(datetime.now().timestamp()*1000)}"
  d = Discount(
    id=rid,
    merchantName=body.merchantName,
    discountContent=body.discountContent,
    category=body.category,
    address=body.address,
    phone=body.phone,
    validStart=body.validTimeStart,
    validEnd=body.validTimeEnd,
    publishTime=now,
    latitude=body.latitude,
    longitude=body.longitude,
    publisher=body.publisher,
  )
  db.add(d)
  db.commit()
  return {"id": rid}

@app.get("/v1/collects")
def list_collects(openid: str, db: Session = Depends(get_db)):
  cs = db.query(Collect).filter(Collect.openid == openid).all()
  ids = set(c.discountId for c in cs)
  ds = db.query(Discount).filter(Discount.id.in_(ids)).all()
  out = []
  for d in ds:
    out.append({
      "id": d.id,
      "merchantName": d.merchantName,
      "discountContent": d.discountContent,
      "category": d.category,
      "address": d.address,
      "phone": d.phone,
      "validTime": {"start": d.validStart, "end": d.validEnd},
      "publishTime": d.publishTime,
      "latitude": d.latitude,
      "longitude": d.longitude,
    })
  return {"list": out}

@app.post("/v1/collects/{id}/toggle")
def toggle_collect(id: str, body: CollectToggle, db: Session = Depends(get_db)):
  cur = db.query(Collect).filter(Collect.openid == body.openid, Collect.discountId == id).first()
  if cur:
    db.delete(cur)
    db.commit()
    return {"collected": False}
  c = Collect(openid=body.openid, discountId=id)
  db.add(c)
  db.commit()
  return {"collected": True}
