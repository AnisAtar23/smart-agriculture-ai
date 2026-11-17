from typing import List, Optional
from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    x1: float
    y1: float
    x2: float
    y2: float
    confidence: float
    label: str


class TopPrediction(BaseModel):
    label: str
    confidence: float


class DiseaseDetection(BaseModel):
    crop_name: str
    disease_name: str
    label: Optional[str] = None
    pathogen: Optional[str] = None
    confidence: float = Field(..., ge=0.0, le=1.0)
    top3: List[TopPrediction] = []
    severity_level: str = Field(..., description="None, Low, Moderate, High, Severe")
    severity_percentage: float = Field(..., ge=0.0, le=100.0)
    bounding_boxes: List[BoundingBox] = []
    direct_answer: Optional[str] = None
    treatment: Optional[str] = None
    status_type: Optional[str] = None
    is_healthy: Optional[bool] = None


class DiagnosisResponse(BaseModel):
    success: bool = True
    detection: DiseaseDetection
    needs_expert: bool = False
    needs_expert_review: bool = False
    review_reason: Optional[str] = None
    annotated_image_url: Optional[str] = None
    management_option_ids: List[int] = []
    direct_answer: Optional[str] = None
    treatment: Optional[str] = None
    supported_crops_notice: Optional[str] = None
    crop_name: Optional[str] = None
    crop_confidence: Optional[float] = None
    supported: bool = True
    quality_warnings: List[str] = []
    decision: str = "accept"  # accept | ask_better_photo | route_to_expert | unsupported_crop | reject
    rejection_reason: Optional[str] = None
    is_person: Optional[bool] = None
    diagnostic_engine: Optional[str] = None

