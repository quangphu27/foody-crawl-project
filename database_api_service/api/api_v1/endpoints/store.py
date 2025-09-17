from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, and_, func

from core.db import get_session
import crud
from schemas.store import StoreRead, StoreCreate, StoresBulkCreate
from schemas.models import Store
from schemas.pagination import PaginatedResponse, PaginationInfo

# Cấu hình cho router cửa hàng
STORE_TAG = "stores"
DEFAULT_PAGE = 1
DEFAULT_SIZE = 10
MAX_PAGE_SIZE = 100
ERROR_STORE_NOT_FOUND = "Cửa hàng không tìm thấy"
HTTP_NOT_FOUND = 404

router = APIRouter(tags=[STORE_TAG])


@router.get("", response_model=PaginatedResponse[StoreRead])
def read_stores(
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
    """Lấy danh sách cửa hàng với phân trang."""
    skip = (page - 1) * size

    # Đếm tổng số bản ghi
    total = db.exec(select(func.count()).select_from(Store)).one()

    # Lấy dữ liệu của trang hiện tại
    stores = crud.store.get_multi(db=db, skip=skip, limit=size)

    # Tính tổng số trang
    total_pages = (total + size - 1) // size

    # Tạo đối tượng phân trang
    pagination = PaginationInfo(
        total=total, page=page, size=size, total_pages=total_pages
    )

    return PaginatedResponse(items=stores, pagination=pagination)


@router.get("/search", response_model=PaginatedResponse[StoreRead])
def search_stores(
    *,
    db: Session = Depends(get_session),
    name: Optional[str] = Query(
        None, description="Tên cửa hàng để tìm kiếm"
    ),
    city_id: Optional[int] = Query(None, description="ID thành phố"),
    category_id: Optional[int] = Query(None, description="ID danh mục"),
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
    """Tìm kiếm cửa hàng theo tên, thành phố, hoặc danh mục với phân trang."""
    skip = (page - 1) * size

    # Tạo base query
    base_query = select(Store)
    conditions = []

    # Thêm các điều kiện tìm kiếm
    if name:
        conditions.append(Store.Name.contains(name))
    if city_id:
        conditions.append(Store.IDCity == city_id)
    if category_id:
        conditions.append(Store.IDCate == category_id)

    if conditions:
        base_query = base_query.where(and_(*conditions))

    # Đếm tổng số bản ghi thỏa mãn điều kiện
    count_query = select(func.count()).select_from(base_query.subquery())
    total = db.exec(count_query).one()

    # Lấy dữ liệu của trang hiện tại
    query = base_query.offset(skip).limit(size)
    items = db.exec(query).all()

    # Tính tổng số trang
    total_pages = (total + size - 1) // size

    # Tạo đối tượng phân trang
    pagination = PaginationInfo(
        total=total, page=page, size=size, total_pages=total_pages
    )

    return PaginatedResponse(items=items, pagination=pagination)


@router.get("/{store_id}", response_model=StoreRead)
def read_store(
    *,
    db: Session = Depends(get_session),
    store_id: int,
):
    """Lấy thông tin chi tiết của một cửa hàng theo ID."""
    store = crud.store.get(db=db, store_id=store_id)
    if not store:
        raise HTTPException(
            status_code=HTTP_NOT_FOUND, detail=ERROR_STORE_NOT_FOUND
        )
    return store


@router.post("", response_model=StoreRead)
def create_store(
    *,
    db: Session = Depends(get_session),
    store_in: StoreCreate,
):
    """Tạo một cửa hàng mới."""
    return crud.store.create(db=db, obj_in=store_in)


@router.post("/sync")
def sync_stores(
    *,
    db: Session = Depends(get_session),
    data: List[StoresBulkCreate],
):
    """Đồng bộ danh sách cửa hàng vào cơ sở dữ liệu."""
    return crud.store.sync_stores(db=db, stores_data=data)
