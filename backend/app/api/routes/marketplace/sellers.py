from typing import List
from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from app.api.deps import get_db
from app.services.marketplace_service import marketplace_service
from app.schemas.marketplace import SellerResponse

router = APIRouter(prefix="/sellers", tags=["Agri Marketplace - Sellers"])


@router.get(
    "",
    response_model=List[SellerResponse],
    summary="Discover verified agricultural input sellers ordered by proximity",
)
def get_nearby_sellers(
    latitude: float = Query(18.5204, description="Farmer GPS latitude"),
    longitude: float = Query(73.8567, description="Farmer GPS longitude"),
    radius_km: float = Query(50.0, description="Search radius in kilometers", ge=1.0, le=500.0),
    db: Session = Depends(get_db),
):
    return marketplace_service.get_sellers_nearby(latitude, longitude, radius_km, db=db)
