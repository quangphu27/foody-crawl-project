from typing import List, Optional
from sqlmodel import Session, select, delete
from crud.base import CRUDBase
from schemas.models import Store
from schemas.store import StoreCreate, StoreUpdate, StoresBulkCreate


class CRUDStore(CRUDBase[Store, StoreCreate, StoreUpdate]):
    def get(self, db: Session, store_id: int) -> Optional[Store]:
        statement = select(Store).where(Store.IdStore == store_id)
        return db.exec(statement).first()

    def get_by_city(
        self, db: Session, city_id: int, skip: int = 0, limit: int = 100
    ) -> List[Store]:
        statement = (
            select(Store)
            .where(Store.IDCity == city_id)
            .offset(skip)
            .limit(limit)
        )
        return db.exec(statement).all()

    def get_by_category(
        self,
        db: Session,
        category_id: int,
        skip: int = 0,
        limit: int = 100,
    ) -> List[Store]:
        statement = (
            select(Store)
            .where(Store.IDCate == category_id)
            .offset(skip)
            .limit(limit)
        )
        return db.exec(statement).all()

    def remove_for_city_and_category(
        self, db: Session, city_id: int, category_id: int
    ) -> int:
        deleted = db.exec(
            delete(Store).where(
                Store.IDCity == city_id, Store.IDCate == category_id
            )
        ).rowcount
        db.commit()
        return deleted

    def create(self, db: Session, *, obj_in: StoreCreate) -> Store:
        obj_in_data = dict(obj_in)
        db_obj = Store(**obj_in_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def sync_stores(
        self, db: Session, stores_data: List[StoresBulkCreate]
    ) -> int:
        for item in stores_data:
            self.remove_for_city_and_category(
                db=db, city_id=item.city_id, category_id=item.category_id
            )
            for store in item.stores:
                self.create(db=db, obj_in=store)
        return len(stores_data)


store = CRUDStore(Store)
