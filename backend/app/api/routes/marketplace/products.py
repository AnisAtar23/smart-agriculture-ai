from typing import List, Optional
from fastapi import APIRouter, Query, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.services.marketplace_service import marketplace_service
from app.schemas.marketplace import ProductResponse, PriceListingResponse

router = APIRouter(prefix="/products", tags=["Agri Marketplace - Products"])


@router.get(
    "",
    response_model=List[ProductResponse],
    summary="Get verified product catalog linked to scientifically backed management_option records",
)
def get_products(
    management_option_id: Optional[int] = Query(
        None, description="Filter products directly supporting a specific verified management option"
    ),
    category: Optional[str] = Query(None, description="Category filter (Biological, Organic, Conventional)"),
    crop_name: Optional[str] = Query(None, description="Crop filter"),
    db: Session = Depends(get_db),
):
    return marketplace_service.get_products(
        management_option_id=management_option_id,
        category=category,
        crop_name=crop_name,
        db=db,
    )


@router.get(
    "/{product_id}/prices",
    response_model=List[PriceListingResponse],
    summary="Compare seller prices and stock availability for a specific product",
)
def compare_prices(
    product_id: int,
    db: Session = Depends(get_db),
):
    listings = marketplace_service.get_product_price_comparison(product_id, db=db)
    if not listings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No price listings found for product #{product_id}.",
        )
    return listings
