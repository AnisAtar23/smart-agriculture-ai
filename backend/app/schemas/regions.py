"""
Phase 5 Regional Coverage & Feedback Review Schemas
Covers:
- 36 Maharashtra Districts & 9 Agro-Climatic Zones
- Regional Crop Calendars (Kharif, Rabi, Summer)
- Model Coverage Dashboard (Supported / Beta / Unsupported)
- Unsupported Crop Safe Guidance (Zero synthetic chemical advice, Expert Connect routing)
- Farmer Label Correction Review Queue
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Optional, Literal
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# District & Agro-Climatic Zones
# ---------------------------------------------------------------------------

class DistrictInfo(BaseModel):
    name: str = Field(..., description="English district name (e.g. Kolhapur)")
    marathi_name: str = Field(..., description="Marathi district name (e.g. कोल्हापूर)")
    zone_id: int = Field(..., description="Agro-climatic zone ID (1 to 9)")
    zone_name: str = Field(..., description="Agro-climatic zone name")
    rainfall_range_mm: str = Field(..., description="Average annual rainfall range in mm")
    soil_type: str = Field(..., description="Predominant soil type")
    major_crops: List[str] = Field(default_factory=list, description="Top crops cultivated in district")
    latitude: float = Field(..., description="Representative latitude for weather forecasting")
    longitude: float = Field(..., description="Representative longitude for weather forecasting")


class AgroClimaticZoneInfo(BaseModel):
    id: int
    name: str
    marathi_name: str
    rainfall_range_mm: str
    soil: str
    districts: List[str]
    major_crops: List[str] = Field(default_factory=list)
    key_challenges: List[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Crop Calendar
# ---------------------------------------------------------------------------

class CropCalendarItem(BaseModel):
    crop_name: str
    marathi_name: str
    season: Literal["Kharif", "Rabi", "Summer", "Annual"]
    sowing_window: str = Field(description="Optimal sowing/planting window (e.g., 15 June - 15 July)")
    harvest_window: str = Field(description="Typical harvest window (e.g., October - November)")
    key_diseases: List[str] = Field(default_factory=list)
    recommended_varieties: List[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Coverage Dashboard
# ---------------------------------------------------------------------------

class CoverageItem(BaseModel):
    crop_name: str
    marathi_name: str
    classes_count: int
    dataset_images: int
    measured_accuracy_pct: Optional[float] = None
    status: Literal["Supported", "Beta", "Unsupported"]
    model_architecture: str = Field(description="MobileNetV3 backbone + ResNet50 head / Generic")
    clinical_notes: Optional[str] = None


class CoverageDashboardResponse(BaseModel):
    state: str = "Maharashtra"
    total_crops_tracked: int
    supported_crops_count: int
    beta_crops_count: int
    unsupported_crops_count: int
    crops: List[CoverageItem]
    treatment_kb_coverage: Optional[Dict[str, Any]] = Field(
        None, description="Dynamic Treatment Knowledge Engine coverage: crops x problems x tier x CIB&RC rows"
    )
    last_updated: datetime


# ---------------------------------------------------------------------------
# Unsupported Crop Flow (Safe Guidance without hallucinated doses)
# ---------------------------------------------------------------------------

class UnsupportedCropGuidanceRequest(BaseModel):
    crop_name: str = Field(..., description="Identified or farmer-stated crop outside supported heads")
    symptoms_description: Optional[str] = Field(None, description="Visual description from farmer")
    district: Optional[str] = None


class UnsupportedCropGuidanceResponse(BaseModel):
    crop_name: str
    is_supported: bool = False
    status_badge: str = "Unsupported - Unverified AI Suggestion"
    disclaimer: str = (
        "This crop is currently in our Unsupported catalog. Deep learning diagnostic heads have not yet "
        "been calibrated on field-validated Maharashtra datasets for this crop. No chemical dosages or "
        "commercial pesticide recommendations will be issued to prevent phytotoxicity."
    )
    observational_advice: str = Field(description="Purely cultural / sanitation observations")
    expert_connect_recommended: bool = True
    expert_connect_cta: str = "Consult an accredited KVK or SAU Agronomist on Expert Connect"
    suggested_steps: List[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Farmer Label Correction Review Queue
# ---------------------------------------------------------------------------

class CorrectionFeedbackCreate(BaseModel):
    session_id: Optional[str] = None
    district: Optional[str] = None
    original_crop: Optional[str] = None
    original_disease: Optional[str] = None
    corrected_crop: str = Field(..., min_length=2, description="What the farmer or local scout identifies as the true crop")
    corrected_disease: Optional[str] = Field(None, description="What the farmer identifies as the true disease")
    farmer_comment: Optional[str] = Field(None, max_length=500)
    consent_for_review_queue: bool = Field(..., description="Farmer consent to store correction in expert review queue")


class CorrectionFeedbackResponse(BaseModel):
    success: bool = True
    feedback_id: str
    status: str = "PENDING_AGRONOMIST_REVIEW"
    message: str = "Feedback logged to review queue. Thank you for contributing to Maharashtra crop health data."


class ReviewQueueItemOut(BaseModel):
    id: int
    feedback_id: str
    session_id: Optional[str]
    created_at: datetime
    district: Optional[str]
    original_crop: Optional[str]
    original_disease: Optional[str]
    corrected_crop: str
    corrected_disease: Optional[str]
    farmer_comment: Optional[str]
    status: str
    reviewed_by: Optional[str] = None
    review_notes: Optional[str] = None

    class Config:
        from_attributes = True

