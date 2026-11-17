import logging
from fastapi import APIRouter, HTTPException, status
from app.schemas.treatment_plan import TreatmentPlanRequest, TreatmentPlanResponse

logger = logging.getLogger("smart_agriculture.api.treatment")

router = APIRouter(prefix="/treatment", tags=["Treatment Advisory Engine"])


@router.post(
    "/plan",
    response_model=TreatmentPlanResponse,
    status_code=status.HTTP_200_OK,
    summary="Generate Source-Grounded Treatment Plan",
    description=(
        "Synthesizes an agronomically verified, CIB&RC and NIPHM compliant treatment plan. "
        "Strictly honors farmer preference (Organic, Biological, Chemical, IPM) and agrometeorological spray window safety."
    ),
)
async def generate_treatment_plan(request: TreatmentPlanRequest) -> TreatmentPlanResponse:
    # Safety Check: Never generate treatments or prescribe chemical dosages for non-plant / rejected images
    non_plant_crops = {"not a plant photo", "unclear photo", "non-plant", "unknown", "unidentified", "unidentified plant / foliage"}
    non_plant_diseases = {"photo not accepted", "no crop leaf found", "not a crop leaf", "unclear photo", "photo needs retake"}
    if request.crop_name.lower().strip() in non_plant_crops or request.disease_name.lower().strip() in non_plant_diseases:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Treatment plans cannot be generated for non-plant or rejected photos. Please upload a clear photo of a crop leaf."
        )

    try:
        # Primary: Source-Grounded Treatment Knowledge Engine
        from app.services.treatment_knowledge_engine import treatment_knowledge_engine
        plan = await treatment_knowledge_engine.generate_treatment_plan(request)
        return plan
    except Exception as e:
        logger.warning(f"Treatment knowledge engine encountered error, trying fallback: {e}")
        try:
            from app.services.ai_treatment_service import ai_treatment_service
            plan = await ai_treatment_service.generate_treatment_plan(request)
            return plan
        except Exception as err:
            logger.error(f"Failed to generate treatment plan: {err}", exc_info=True)
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="An error occurred while generating the treatment plan. Please consult local agricultural extension services.",
            )
