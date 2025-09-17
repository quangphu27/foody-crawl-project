from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func

from core.db import get_session
import crud
from schemas.city import CityRead
from schemas.models import City
from schemas.pagination import PaginatedResponse, PaginationInfo

# Cấu hình cho router thành phố
CITY_TAG = "cities"
DEFAULT_PAGE = 1
DEFAULT_SIZE = 100
MAX_PAGE_SIZE = 100
ERROR_CITY_NOT_FOUND = "Thành phố không tìm thấy"
HTTP_NOT_FOUND = 404

router = APIRouter(tags=[CITY_TAG])


@router.get("", response_model=PaginatedResponse[CityRead])
def read_cities(
    *,
    db: Session = Depends(get_session),
    page: int = Query(
        DEFAULT_PAGE, ge=1, description="Số trang, bắt đầu từ 1"
    ),
    size: int = Query(
        DEFAULT_SIZE,
        ge=1,
        le=MAX_PAGE_SIZE,
        description="Số bản ghi mỗi trang, tối đa 100",
    ),
):
    """Lấy danh sách thành phố với phân trang."""
    skip = (page - 1) * size

    # Đếm tổng số bản ghi
    total = db.exec(select(func.count()).select_from(City)).one()

    # Lấy dữ liệu của trang hiện tại
    cities = crud.city.get_multi(db=db, skip=skip, limit=size)

    # Tính tổng số trang
    total_pages = (total + size - 1) // size

    # Tạo đối tượng phân trang
    pagination = PaginationInfo(
        total=total, page=page, size=size, total_pages=total_pages
    )

    return PaginatedResponse(items=cities, pagination=pagination)


@router.get("/{city_id}", response_model=CityRead)
def read_city(
    *,
    db: Session = Depends(get_session),
    city_id: int,
):
    """Lấy thông tin chi tiết của một thành phố theo ID."""
    city = crud.city.get(db=db, city_id=city_id)
    if not city:
        raise HTTPException(
            status_code=HTTP_NOT_FOUND, detail=ERROR_CITY_NOT_FOUND
        )
    return city
