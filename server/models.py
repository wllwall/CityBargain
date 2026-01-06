from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .db import Base

class Discount(Base):
  __tablename__ = "discounts"
  id = Column(String, primary_key=True, index=True)
  merchantName = Column(String, nullable=False)
  discountContent = Column(String, nullable=False)
  discountType = Column(String, nullable=True)  # percent/amount
  discountValue = Column(Float, nullable=True)  # e.g. 0.3 for 30%, or 50 for ¥50
  category = Column(String, nullable=False)
  address = Column(String, default="")
  phone = Column(String, nullable=True)
  validStart = Column(String, nullable=False)
  validEnd = Column(String, nullable=False)
  publishTime = Column(String, default="")
  latitude = Column(Float, nullable=False)
  longitude = Column(Float, nullable=False)
  publisher = Column(String, nullable=True)
  activityTags = Column(String, nullable=True)  # comma separated
  source = Column(String, nullable=True)
  sourceUrl = Column(String, nullable=True)
  fetchedAt = Column(String, nullable=True)
  updatedAt = Column(DateTime, default=datetime.utcnow)

class Collect(Base):
  __tablename__ = "collects"
  id = Column(Integer, primary_key=True, index=True, autoincrement=True)
  openid = Column(String, index=True)
  discountId = Column(String, ForeignKey("discounts.id"))
