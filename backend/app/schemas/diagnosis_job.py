from typing import List, Optional, Literal, Dict, Any
from pydantic import BaseModel, Field
from app.schemas.diagnosis import DiagnosisResponse


StageState = Literal["pending", "active", "done", "skipped", "failed"]
JobStatus = Literal["pending", "processing", "completed", "failed", "cancelled"]


class StageItem(BaseModel):
    id: str = Field(..., description="Unique stage identifier")
    state: StageState = Field(..., description="Current state of the stage")
    label: str = Field(..., description="User-facing descriptive stage label")
    details: Optional[str] = Field(None, description="Optional brief explanation or warning message")


class DiagnosisJobResponse(BaseModel):
    job_id: str = Field(..., description="Unique UUID for this diagnosis job")
    status: JobStatus = Field(..., description="High-level job execution status")
    stage: Optional[str] = Field(None, description="Currently active stage ID")
    stages: List[StageItem] = Field(default_factory=list, description="Ordered list of pipeline stages with states")
    result: Optional[DiagnosisResponse] = Field(None, description="Complete DiagnosisResponse once completed")
    error: Optional[str] = Field(None, description="Sanitized error description if failed")
    created_at: float = Field(..., description="Unix timestamp of job creation")
    updated_at: float = Field(..., description="Unix timestamp of last state transition")
    elapsed_seconds: float = Field(..., description="Elapsed runtime in seconds")

