from typing import List, Optional
from pydantic import BaseModel, Field


class EvidenceMetadata(BaseModel):
    id: int
    source_type: str = Field(..., description="Field trial, University Extension, ICAR, peer-reviewed journal")
    citation: str
    trial_count: Optional[int] = None
    efficacy_rate_pct: Optional[float] = None
    confidence_grade: str = Field(..., description="Grade A (High), Grade B (Moderate), Grade C (Preliminary)")


class ManagementOption(BaseModel):
    id: int
    category: str = Field(..., description="Organic, Biological, Conventional Chemical, Cultural")
    title: str
    active_ingredient_or_method: str
    dosage_and_application: str
    timing_guidelines: str
    safety_interval_days: Optional[int] = None
    evidence: Optional[EvidenceMetadata] = None
    suitability_score: float = Field(..., description="Calculated rank based on crop, severity, and evidence quality")


class RecommendationResponse(BaseModel):
    crop_name: str
    disease_name: str
    severity_level: str
    options: List[ManagementOption]
    total_options: int
    disclaimer: str = "Recommendations are ranked according to scientific field trial evidence and registered agricultural management guidelines."
