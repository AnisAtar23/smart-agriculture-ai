from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class ChatMessageCreate(BaseModel):
    sender_type: str = Field(..., description="'farmer' or 'agronomist'")
    message: str


class ChatMessageResponse(BaseModel):
    id: int
    consultation_id: int
    sender_type: str
    message: str
    sent_at: datetime

    class Config:
        from_attributes = True


class ConsultationRequestCreate(BaseModel):
    farmer_name: str
    farmer_phone: str
    crop_name: Optional[str] = None
    suspected_issue: Optional[str] = None
    diagnosis_id: Optional[int] = None
    image_url: Optional[str] = None
    trigger_reason: str = Field(..., description="e.g. 'LOW_CONFIDENCE_DIAGNOSIS', 'FARMER_QUESTION'")
    notes: Optional[str] = None


class ConsultationResponse(BaseModel):
    id: int
    ticket_id: str
    farmer_name: str
    farmer_phone: str
    crop_name: Optional[str] = None
    trigger_reason: str
    status: str = Field(..., description="'OPEN', 'ASSIGNED', 'IN_REVIEW', 'RESOLVED'")
    assigned_expert_name: Optional[str] = None
    created_at: datetime
    messages: List[ChatMessageResponse] = []

    class Config:
        from_attributes = True
