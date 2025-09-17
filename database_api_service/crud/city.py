from typing import Optional
from sqlmodel import Session, select
from crud.base import CRUDBase
from schemas.models import City
from schemas.city import CityCreate, CityUpdate


class CRUDCity(CRUDBase[City, CityCreate, CityUpdate]):
    def get(self, db: Session, city_id: int) -> Optional[City]:
        statement = select(City).where(City.IDCity == city_id)
        return db.exec(statement).first()

    def get_by_name(self, db: Session, name: str) -> Optional[City]:
        statement = select(City).where(City.Name == name)
        return db.exec(statement).first()


city = CRUDCity(City)
