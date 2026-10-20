from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class ChatMessageItem(BaseModel):
    role: str = Field(..., description="'user' or 'assistant'")
    content: str


class FarmerChatRequest(BaseModel):
    message: str = Field(..., min_length=1, description="Question or symptom description from farmer")
    crop: Optional[str] = Field("General", description="Optional crop focus (e.g., Tomato, Rice, Potato, Wheat)")
    language: Optional[str] = Field("English", description="Response language: English, Hindi, or Marathi")
    diagnosis_context: Optional[str] = Field(None, description="Active diagnosis context if farmer just uploaded an image")
    conversation_history: List[ChatMessageItem] = Field(default_factory=list, description="Prior conversation turns")


class FarmerChatResponse(BaseModel):
    success: bool = True
    reply: str
    language: str
    crop: Optional[str] = "General"
    audio_hint: Optional[str] = None
    sources: List[str] = []
    suggested_followups: List[str] = []
