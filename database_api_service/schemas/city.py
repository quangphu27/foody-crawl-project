from typing import Optional
from pydantic import BaseModel


class CityBase(BaseModel):
    Name: str


class CityCreate(CityBase):
    pass


class CityUpdate(CityBase):
    Name: Optional[str] = None


class CityRead(CityBase):
    IDCity: int
