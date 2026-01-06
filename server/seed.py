from sqlalchemy.orm import Session
from datetime import datetime
from .db import engine, SessionLocal, Base
from .models import Discount

def seed():
  Base.metadata.create_all(bind=engine)
  db: Session = SessionLocal()
  try:
    if db.query(Discount).count() == 0:
      now = datetime.now().strftime("%Y-%m-%d %H:%M")
      ds = [
        Discount(
          id=f"{int(datetime.now().timestamp()*1000)}-1",
          merchantName="街角奶茶店",
          discountContent="第二杯半价",
          category="餐饮",
          address="XX路12号",
          phone="010-88888888",
          validStart="2026-01-01",
          validEnd="2026-01-31",
          publishTime=now,
          latitude=39.9042,
          longitude=116.4074,
          publisher="系统",
        ),
        Discount(
          id=f"{int(datetime.now().timestamp()*1000)}-2",
          merchantName="社区生鲜店",
          discountContent="蔬菜满20减5",
          category="生鲜",
          address="XX街45号",
          phone=None,
          validStart="2026-01-05",
          validEnd="2026-02-05",
          publishTime=now,
          latitude=39.90,
          longitude=116.40,
          publisher="系统",
        ),
      ]
      for d in ds:
        db.add(d)
      db.commit()
  finally:
    db.close()

if __name__ == "__main__":
  seed()
