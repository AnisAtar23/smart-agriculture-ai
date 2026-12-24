from typing import List, Optional
from fastapi import APIRouter, Header, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_optional_current_user
from app.db.models.user import User
from app.services.marketplace_service import marketplace_service
from app.schemas.marketplace import OrderCreate, OrderResponse

router = APIRouter(prefix="/orders", tags=["Agri Marketplace - Orders"])


@router.post(
    "",
    response_model=OrderResponse,
    summary="Submit order request for products in cart directly to sellers",
)
def submit_order(
    order_data: OrderCreate,
    x_session_id: str = Header("default-farmer-session"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_optional_current_user),
):
    try:
        user_id = current_user.id if current_user else None
        return marketplace_service.create_order(
            session_id=x_session_id,
            farmer_name=order_data.farmer_name,
            farmer_phone=order_data.farmer_phone,
            delivery_address=order_data.delivery_address,
            notes=order_data.notes,
            user_id=user_id,
            db=db,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/{order_number}",
    response_model=OrderResponse,
    summary="Retrieve order details and fulfillment status by order number",
)
def get_order_by_number(
    order_number: str,
    db: Session = Depends(get_db),
):
    order = marketplace_service.get_order(order_number, db=db)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order {order_number} not found.",
        )
    return order
