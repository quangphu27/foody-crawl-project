from typing import Optional
from pydantic import BaseModel


class CategoryBase(BaseModel):
    NameCate: str
    Value: Optional[str] = None


class CategoryCreate(CategoryBase):
    IDCate: int


class CategoryUpdate(CategoryBase):
    NameCate: Optional[str] = None


class CategoryRead(CategoryBase):
    IDCate: int
