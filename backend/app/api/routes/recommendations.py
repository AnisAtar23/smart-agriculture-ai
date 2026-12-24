from fastapi import APIRouter, Query, Depends
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.services.recommendation_service import recommendation_service
from app.schemas.recommendations import RecommendationResponse

router = APIRouter(prefix="/recommendations", tags=["Smart Guidance & Recommendations"])


@router.get(
    "",
    response_model=RecommendationResponse,
    summary="Get evidence-ranked management options (organic, biological, conventional) for crop and disease",
)
def get_recommendations(
    crop_name: str = Query("Tomato", description="Crop name"),
    disease_name: str = Query("Early Blight", description="Diagnosed disease name"),
    severity_level: str = Query("Moderate", description="Observed disease severity (Low, Moderate, High, Severe)"),
    db: Session = Depends(get_db),
):
    return recommendation_service.get_recommendations(
        crop_name=crop_name,
        disease_name=disease_name,
        severity_level=severity_level,
        db=db,
    )
