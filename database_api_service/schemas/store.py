from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime


class StoreBase(BaseModel):
    Name: str
    Address: Optional[str] = None
    Phone: Optional[str] = None
    TotalReview: Optional[int] = 0
    TotalView: Optional[int] = 0
    TotalCheckins: Optional[int] = 0
    TotalFavourite: Optional[int] = 0
    AvgRating: str
    Latitude: Optional[float] = None
    Longitude: Optional[float] = None
    PictureCount: Optional[int] = 0
    Status: Optional[str] = None
    IDCity: Optional[int] = None
    IDCate: Optional[int] = None


class StoreCreate(StoreBase):
    pass


class StoreUpdate(StoreBase):
    Name: Optional[str] = None


class StoreRead(StoreBase):
    IdStore: int
    UpdatedAt: Optional[datetime] = None


class StoresBulkCreate(BaseModel):
    city_id: int
    category_id: int
    stores: List[StoreRead]
