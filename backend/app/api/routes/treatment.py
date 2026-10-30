import logging
from fastapi import APIRouter, HTTPException, status
from app.schemas.treatment_plan import TreatmentPlanRequest, TreatmentPlanResponse
from app.services.ai_treatment_service import ai_treatment_service

logger = logging.getLogger("smart_agriculture.api.treatment")

router = APIRouter(prefix="/treatment", tags=["Treatment Advisory Engine"])


@router.post(
    "/plan",
    response_model=TreatmentPlanResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate Weather-Aware AI Treatment Plan",
    description=(
        "Synthesizes an agronomically verified, CIB&RC compliant treatment plan using Groq LLM (primary) "
        "with Gemini fallback and local ICAR/SAU Package of Practices grounding. "
        "Strictly honors farmer preference (Organic, Biological, Chemical, IPM) and agrometeorological spray window safety."
    ),
)
async def generate_treatment_plan(request: TreatmentPlanRequest) -> TreatmentPlanResponse:
    try:
        plan = await ai_treatment_service.generate_treatment_plan(request)
        return plan
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Failed to generate treatment plan: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="An error occurred while generating the treatment plan. Please try again or consult local agricultural extension services.",
        )
