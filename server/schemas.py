from pydantic import BaseModel
from typing import Optional

class DiscountCreate(BaseModel):
  merchantName: str
  discountContent: str
  category: str
  address: str = ""
  phone: Optional[str] = None
  validTimeStart: str
  validTimeEnd: str
  latitude: float
  longitude: float
  publisher: Optional[str] = None

class DiscountOut(BaseModel):
  id: str
  merchantName: str
  discountContent: str
  discountType: Optional[str] = None
  discountValue: Optional[float] = None
  category: str
  address: str
  phone: Optional[str]
  validTime: dict
  publishTime: str
  activityTags: Optional[str] = None
  source: Optional[str] = None
  sourceUrl: Optional[str] = None
  latitude: float
  longitude: float
  distance: str
  isCollected: bool
  publisher: Optional[str] = None
  score: Optional[float] = None

class CollectToggle(BaseModel):
  openid: str
