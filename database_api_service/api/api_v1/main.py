from fastapi import APIRouter
from api.api_v1.endpoints import store, city, category

api_router = APIRouter()
api_router.include_router(store.router, prefix="/stores")
api_router.include_router(city.router, prefix="/cities")
api_router.include_router(category.router, prefix="/categories")
