from typing import Optional
from fastapi import APIRouter, File, UploadFile, HTTPException, Query, Header, Depends, status, Form
from sqlalchemy.orm import Session
from app.core.config import settings
from app.api.deps import get_db
from app.services.diagnosis_service import diagnosis_service
from app.services.diagnosis_jobs_service import diagnosis_jobs_service
from app.schemas.diagnosis import DiagnosisResponse
from app.schemas.diagnosis_job import DiagnosisJobResponse

router = APIRouter(prefix="/diagnosis", tags=["AI Crop Diagnosis"])


@router.post(
    "/jobs",
    response_model=DiagnosisJobResponse,
    status_code=status.HTTP_202_ACCEPTED,
    summary="Create background asynchronous diagnosis job with stage tracking",
)
async def create_diagnosis_job(
    file: UploadFile = File(..., description="Crop leaf photograph (JPEG/PNG)"),
    crop_name: Optional[str] = Form(None, description="Optional user-selected crop hint (e.g. Sugarcane, Tomato)"),
    crop_hint: Optional[str] = Query(None, description="Optional crop hint via query parameter"),
    mock_scenario: Optional[str] = Query(None, description="Optional simulation scenario"),
    x_mock_scenario: Optional[str] = Header(None, alias="X-Mock-Scenario"),
):
    # 1. Content-type check
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type '{file.content_type}'. Uploaded file must be an image (JPEG, PNG, WebP).",
        )

    # 2. Read bytes and enforce size constraint
    contents = await file.read()
    max_bytes = getattr(settings, "MAX_IMAGE_SIZE_BYTES", 15 * 1024 * 1024)
    if len(contents) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Uploaded file exceeds maximum limit of {max_bytes // (1024 * 1024)} MB ({len(contents)} bytes received).",
        )

    # 3. Validate image payload integrity with PIL
    import io
    from PIL import Image, UnidentifiedImageError
    try:
        with Image.open(io.BytesIO(contents)) as img:
            img.verify()
    except (UnidentifiedImageError, Exception) as img_err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid or corrupt image file: Unable to decode image data ({str(img_err)}).",
        )

    scenario = mock_scenario or x_mock_scenario
    effective_crop = crop_name or crop_hint
    return diagnosis_jobs_service.create_job(
        image_bytes=contents,
        crop_name=effective_crop,
        mock_scenario=scenario,
    )


@router.get(
    "/jobs/{job_id}",
    response_model=DiagnosisJobResponse,
    summary="Get progress and current status of an ongoing or completed diagnosis job",
)
async def get_diagnosis_job(job_id: str):
    job = diagnosis_jobs_service.get_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Diagnosis job '{job_id}' not found or expired.",
        )
    return job


@router.post(
    "/jobs/{job_id}/cancel",
    response_model=DiagnosisJobResponse,
    summary="Cancel an active or pending diagnosis job",
)
async def cancel_diagnosis_job(job_id: str):
    job = diagnosis_jobs_service.cancel_job(job_id)
    if not job:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Diagnosis job '{job_id}' not found or expired.",
        )
    return job



@router.post(
    "",
    response_model=DiagnosisResponse,
    summary="Upload crop leaf image for CNN disease classification & YOLO infected region localization",
)
async def diagnose_crop(
    file: UploadFile = File(..., description="Crop leaf photograph (JPEG/PNG)"),
    crop_name: Optional[str] = Form(None, description="Optional user-selected crop hint (e.g. Sugarcane, Tomato)"),
    crop_hint: Optional[str] = Query(None, description="Optional crop hint via query parameter"),
    mock_scenario: Optional[str] = Query(
        None,
        description="Optional simulation scenario, e.g. 'low_confidence' to test expert escalation",
    ),
    x_mock_scenario: Optional[str] = Header(None, alias="X-Mock-Scenario"),
    db: Session = Depends(get_db),
):
    # 1. Content-type check
    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid file type '{file.content_type}'. Uploaded file must be an image (JPEG, PNG, WebP).",
        )

    # 2. Read bytes and enforce size constraint
    contents = await file.read()
    max_bytes = getattr(settings, "MAX_IMAGE_SIZE_BYTES", 15 * 1024 * 1024)
    if len(contents) > max_bytes:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"Uploaded file exceeds maximum limit of {max_bytes // (1024 * 1024)} MB ({len(contents)} bytes received).",
        )

    # 3. Validate image payload integrity with PIL
    import io
    from PIL import Image, UnidentifiedImageError
    try:
        with Image.open(io.BytesIO(contents)) as img:
            img.verify()
    except (UnidentifiedImageError, Exception) as img_err:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid or corrupt image file: Unable to decode image data ({str(img_err)}).",
        )

    # 4. Execute diagnosis pipeline
    try:
        scenario = mock_scenario or x_mock_scenario
        effective_crop = crop_name or crop_hint
        return diagnosis_service.process_image(contents, mock_scenario=scenario, db=db, crop_name=effective_crop)
    except HTTPException:
        raise
    except Exception as e:
        import logging
        logging.getLogger("smart_agriculture.api.diagnosis").error(
            f"Diagnosis pipeline processing failed: {e}", exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Diagnosis pipeline processing failed due to an internal error. Please try again or submit the sample for expert consultation.",
        )
