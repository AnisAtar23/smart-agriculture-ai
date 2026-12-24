from fastapi import APIRouter, Query, HTTPException, status
from app.services.risk_service import risk_service
from app.schemas.risk import RiskResponse

router = APIRouter(prefix="/risk", tags=["Environmental Risk"])


@router.get(
    "",
    response_model=RiskResponse,
    summary="Predict environmental disease outbreak risk using NASA POWER weather parameters and XGBoost",
)
async def get_environmental_risk(
    latitude: float = Query(28.6139, description="Field latitude coordinate", ge=-90.0, le=90.0),
    longitude: float = Query(77.2090, description="Field longitude coordinate", ge=-180.0, le=180.0),
    crop_name: str = Query("Tomato", description="Cultivated crop name"),
):
    try:
        return await risk_service.calculate_environmental_risk(latitude, longitude, crop_name)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Environmental risk computation failed: {str(e)}",
        )
