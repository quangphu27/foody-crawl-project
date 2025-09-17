from fastapi import APIRouter, Depends, HTTPException, Query
from sqlmodel import Session, select, func

from core.db import get_session
import crud
from schemas.category import CategoryRead
from schemas.models import Category
from schemas.pagination import PaginatedResponse, PaginationInfo

# Cấu hình cho router danh mục
CATEGORY_TAG = "categories"
DEFAULT_PAGE = 1
DEFAULT_SIZE = 10
MAX_PAGE_SIZE = 100
ERROR_CATEGORY_NOT_FOUND = "Danh mục không tìm thấy"
HTTP_NOT_FOUND = 404

router = APIRouter(tags=[CATEGORY_TAG])


@router.get("", response_model=PaginatedResponse[CategoryRead])
def read_categories(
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
    """Lấy danh sách danh mục với phân trang."""
    skip = (page - 1) * size

    # Đếm tổng số bản ghi
    total = db.exec(select(func.count()).select_from(Category)).one()

    # Lấy dữ liệu của trang hiện tại
    categories = crud.category.get_multi(db=db, skip=skip, limit=size)

    # Tính tổng số trang
    total_pages = (total + size - 1) // size

    # Tạo đối tượng phân trang
    pagination = PaginationInfo(
        total=total, page=page, size=size, total_pages=total_pages
    )

    return PaginatedResponse(items=categories, pagination=pagination)


@router.get("/{category_id}", response_model=CategoryRead)
def read_category(
    *,
    db: Session = Depends(get_session),
    category_id: int,
):
    """Lấy thông tin chi tiết của một danh mục theo ID."""
    category = crud.category.get(db=db, category_id=category_id)
    if not category:
        raise HTTPException(
            status_code=HTTP_NOT_FOUND, detail=ERROR_CATEGORY_NOT_FOUND
        )
    return category
