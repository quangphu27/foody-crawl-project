from typing import Optional
from sqlmodel import Session, select
from crud.base import CRUDBase
from schemas.models import Category
from schemas.category import CategoryCreate, CategoryUpdate


class CRUDCategory(CRUDBase[Category, CategoryCreate, CategoryUpdate]):
    def get(self, db: Session, category_id: int) -> Optional[Category]:
        statement = select(Category).where(Category.IDCate == category_id)
        return db.exec(statement).first()

    def get_by_name(self, db: Session, name: str) -> Optional[Category]:
        statement = select(Category).where(Category.NameCate == name)
        return db.exec(statement).first()

    def get_by_value(self, db: Session, value: str) -> Optional[Category]:
        statement = select(Category).where(Category.Value == value)
        return db.exec(statement).first()


category = CRUDCategory(Category)
