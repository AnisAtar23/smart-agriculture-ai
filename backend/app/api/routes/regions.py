"""
Phase 5 Regional Coverage & Feedback Review Routes
Endpoints:
- GET  /api/v1/regions/districts               (All 36 Maharashtra Districts & Coordinates)
- GET  /api/v1/regions/districts/{name}        (Single District & Zone Details)
- GET  /api/v1/regions/zones                   (All 9 Agro-Climatic Zones)
- GET  /api/v1/regions/calendar                (Sowing & Harvesting Crop Windows)
- GET  /api/v1/regions/priors                  (Transparent Regional Candidate Re-Ranking Priors)
- GET  /api/v1/coverage                        (Coverage Dashboard: Supported / Beta / Unsupported)
- POST /api/v1/coverage/unsupported-guidance   (Safe Unsupported Crop Flow)
- POST /api/v1/feedback/correction             (Farmer Label Correction Submission to Review Queue)
- GET  /api/v1/feedback/review-queue           (Agronomist Audit Queue)
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.regions import (
    AgroClimaticZoneInfo,
    CorrectionFeedbackCreate,
    CorrectionFeedbackResponse,
    CoverageDashboardResponse,
    CropCalendarItem,
    DistrictInfo,
    ReviewQueueItemOut,
    UnsupportedCropGuidanceRequest,
    UnsupportedCropGuidanceResponse,
)
from app.services.region_service import region_service

logger = logging.getLogger("smart_agriculture.api.regions")

router = APIRouter(tags=["Phase 5: Maharashtra Coverage & Regional Agronomy"])


# ---------------------------------------------------------------------------
# 1. District Endpoints
# ---------------------------------------------------------------------------

@router.get(
    "/regions/districts",
    response_model=List[DistrictInfo],
    status_code=status.HTTP_200_OK,
    summary="List all 36 Maharashtra districts with agro-climatic zones and coordinates",
)
def get_all_districts() -> List[DistrictInfo]:
    return region_service.get_all_districts()


@router.get(
    "/regions/districts/{district_name}",
    response_model=DistrictInfo,
    status_code=status.HTTP_200_OK,
    summary="Get detailed agro-climatic and weather profile for a specific district",
)
def get_district_details(district_name: str) -> DistrictInfo:
    d = region_service.get_district_info(district_name)
    if not d:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"District '{district_name}' not found in Maharashtra registry.",
        )
    return d


# ---------------------------------------------------------------------------
# 2. Agro-Climatic Zones Endpoint
# ---------------------------------------------------------------------------

@router.get(
    "/regions/zones",
    response_model=List[AgroClimaticZoneInfo],
    status_code=status.HTTP_200_OK,
    summary="List 9 ICAR-CRIDA verified agro-climatic zones of Maharashtra",
)
def get_agro_climatic_zones() -> List[AgroClimaticZoneInfo]:
    return region_service.get_agro_climatic_zones()


# ---------------------------------------------------------------------------
# 3. Crop Calendar Endpoint
# ---------------------------------------------------------------------------

@router.get(
    "/regions/calendar",
    response_model=List[CropCalendarItem],
    status_code=status.HTTP_200_OK,
    summary="Get seasonal crop sowing and harvesting windows",
)
def get_crop_calendar(
    district: Optional[str] = Query(None, description="Filter by district"),
    season: Optional[str] = Query(None, description="Kharif, Rabi, Summer, or Annual"),
) -> List[CropCalendarItem]:
    return region_service.get_crop_calendar(district=district, season=season)


# ---------------------------------------------------------------------------
# 4. Regional Priors Endpoint (for Diagnostic Re-ranking)
# ---------------------------------------------------------------------------

@router.get(
    "/regions/priors",
    response_model=Dict[str, float],
    status_code=status.HTTP_200_OK,
    summary="Calculate normalized crop prior probability distribution for candidate re-ranking",
)
def get_regional_priors(
    district: str = Query(..., description="Farmer district (e.g. Kolhapur)"),
    month: Optional[int] = Query(None, ge=1, le=12, description="Month of year (1-12)"),
) -> Dict[str, float]:
    return region_service.calculate_regional_priors(district=district, month=month)


# ---------------------------------------------------------------------------
# 5. Coverage Dashboard (/coverage)
# ---------------------------------------------------------------------------

@router.get(
    "/coverage",
    response_model=CoverageDashboardResponse,
    status_code=status.HTTP_200_OK,
    summary="Coverage dashboard: crop x classes x images x measured accuracy x status",
)
def get_coverage_dashboard() -> CoverageDashboardResponse:
    return region_service.get_coverage_dashboard()


# ---------------------------------------------------------------------------
# 6. Safe Unsupported Crop Guidance
# ---------------------------------------------------------------------------

@router.post(
    "/coverage/unsupported-guidance",
    response_model=UnsupportedCropGuidanceResponse,
    status_code=status.HTTP_200_OK,
    summary="Safe guidance for unverified crops (Zero synthetic chemical dosages, Expert Connect CTA)",
)
def get_unsupported_crop_guidance(
    request: UnsupportedCropGuidanceRequest,
) -> UnsupportedCropGuidanceResponse:
    return region_service.get_unsupported_crop_guidance(request)


# ---------------------------------------------------------------------------
# 7. Farmer Correction Review Queue
# ---------------------------------------------------------------------------

@router.post(
    "/feedback/correction",
    response_model=CorrectionFeedbackResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit a farmer/scout label correction to the expert review queue",
)
def submit_label_correction(
    request: CorrectionFeedbackCreate,
    db: Session = Depends(get_db),
) -> CorrectionFeedbackResponse:
    try:
        return region_service.queue_label_correction(db, request)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        logger.error(f"Error queueing label correction: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to log correction: {str(e)}",
        )


@router.get(
    "/feedback/review-queue",
    response_model=List[ReviewQueueItemOut],
    status_code=status.HTTP_200_OK,
    summary="List queued label corrections for agronomist review (Never auto-trained)",
)
def list_review_queue(
    status_filter: Optional[str] = Query(None, description="PENDING, APPROVED, or REJECTED"),
    limit: int = 50,
    db: Session = Depends(get_db),
) -> List[ReviewQueueItemOut]:
    return region_service.list_review_queue(db, status=status_filter, limit=limit)

