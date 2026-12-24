from fastapi import APIRouter
from app.api.routes.marketplace.sellers import router as sellers_router
from app.api.routes.marketplace.products import router as products_router
from app.api.routes.marketplace.cart import router as cart_router
from app.api.routes.marketplace.orders import router as orders_router

marketplace_router = APIRouter(prefix="/marketplace")
marketplace_router.include_router(sellers_router)
marketplace_router.include_router(products_router)
marketplace_router.include_router(cart_router)
marketplace_router.include_router(orders_router)

__all__ = ["marketplace_router"]
