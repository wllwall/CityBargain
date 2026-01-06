from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase
from sqlalchemy import text

DATABASE_URL = "sqlite:///./server/data.db"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

class Base(DeclarativeBase):
  pass

def ensure_schema():
  try:
    with engine.connect() as conn:
      res = conn.execute(text("PRAGMA table_info(discounts)"))
      cols = [row[1] for row in res]
      if "updatedAt" not in cols:
        conn.execute(text("ALTER TABLE discounts ADD COLUMN updatedAt DATETIME"))
      if "discountType" not in cols:
        conn.execute(text("ALTER TABLE discounts ADD COLUMN discountType TEXT"))
      if "discountValue" not in cols:
        conn.execute(text("ALTER TABLE discounts ADD COLUMN discountValue REAL"))
      if "activityTags" not in cols:
        conn.execute(text("ALTER TABLE discounts ADD COLUMN activityTags TEXT"))
      if "source" not in cols:
        conn.execute(text("ALTER TABLE discounts ADD COLUMN source TEXT"))
      if "sourceUrl" not in cols:
        conn.execute(text("ALTER TABLE discounts ADD COLUMN sourceUrl TEXT"))
      if "fetchedAt" not in cols:
        conn.execute(text("ALTER TABLE discounts ADD COLUMN fetchedAt TEXT"))
      conn.commit()
  except Exception:
    pass
