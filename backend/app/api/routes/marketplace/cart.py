from fastapi import APIRouter, Header, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_optional_current_user
from app.db.models.user import User
from app.services.marketplace_service import marketplace_service
from app.schemas.marketplace import CartItemCreate, CartResponse

router = APIRouter(prefix="/cart", tags=["Agri Marketplace - Cart"])


@router.get(
    "",
    response_model=CartResponse,
    summary="Retrieve current session's shopping cart",
)
def get_cart(
    x_session_id: str = Header("default-farmer-session"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_optional_current_user),
):
    user_id = current_user.id if current_user else None
    return marketplace_service.get_cart(x_session_id, user_id=user_id, db=db)


@router.post(
    "/items",
    response_model=CartResponse,
    summary="Add an agricultural input price listing to cart",
)
def add_to_cart(
    item: CartItemCreate,
    x_session_id: str = Header("default-farmer-session"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_optional_current_user),
):
    try:
        user_id = current_user.id if current_user else None
        return marketplace_service.add_to_cart(
            session_id=x_session_id,
            listing_id=item.listing_id,
            quantity=item.quantity,
            user_id=user_id,
            db=db,
        )
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete(
    "/items/{listing_id}",
    response_model=CartResponse,
    summary="Remove a listing item from the cart",
)
def remove_from_cart(
    listing_id: int,
    x_session_id: str = Header("default-farmer-session"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_optional_current_user),
):
    user_id = current_user.id if current_user else None
    return marketplace_service.remove_from_cart(x_session_id, listing_id, user_id=user_id, db=db)


@router.delete(
    "",
    response_model=CartResponse,
    summary="Clear all items from current cart",
)
def clear_cart(
    x_session_id: str = Header("default-farmer-session"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_optional_current_user),
):
    user_id = current_user.id if current_user else None
    return marketplace_service.clear_cart(x_session_id, user_id=user_id, db=db)
