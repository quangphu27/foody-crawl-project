from typing import Optional, List
from sqlmodel import Field, SQLModel, Relationship
from datetime import datetime
import pytz
from sqlalchemy import PrimaryKeyConstraint


class City(SQLModel, table=True):
    __tablename__ = "City"

    IDCity: Optional[int] = Field(default=None, primary_key=True)
    Name: str

    stores: List["Store"] = Relationship(back_populates="city")


class Category(SQLModel, table=True):
    __tablename__ = "Category"

    IDCate: int = Field(primary_key=True)
    NameCate: str
    Value: Optional[str] = None

    stores: List["Store"] = Relationship(back_populates="category")


class Store(SQLModel, table=True):
    __tablename__ = "Store"
    __table_args__ = (PrimaryKeyConstraint("IdStore", "IDCity", "IDCate"),)

    IdStore: int = Field()
    Name: str
    Address: Optional[str] = None
    Phone: Optional[str] = None
    TotalReview: Optional[int] = Field(default=0)
    TotalView: Optional[int] = Field(default=0)
    TotalCheckins: Optional[int] = Field(default=0)
    TotalFavourite: Optional[int] = Field(default=0)
    AvgRating: str
    Latitude: Optional[float] = None
    Longitude: Optional[float] = None
    PictureCount: Optional[int] = Field(default=0)
    Status: Optional[str] = None
    UpdatedAt: datetime = Field(
        default_factory=datetime.now(pytz.timezone("Asia/Ho_Chi_Minh"))
    )

    IDCity: int = Field(foreign_key="City.IDCity")
    IDCate: int = Field(foreign_key="Category.IDCate")

    city: Optional[City] = Relationship(back_populates="stores")
    category: Optional[Category] = Relationship(back_populates="stores")
