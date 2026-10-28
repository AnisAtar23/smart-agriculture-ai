"""
Phase 3 Chatbot Pydantic v2 Schemas
Farmer-facing conversational RAG advisory with multilingual support,
session memory, structured answer format, and thumbs-up/down feedback.
"""
from __future__ import annotations

from typing import List, Optional, Literal
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Shared message item used in conversation_history
# ---------------------------------------------------------------------------

class ChatMessageItem(BaseModel):
    """Single turn in a conversation thread."""
    role: Literal["user", "assistant"] = Field(..., description="'user' or 'assistant'")
    content: str = Field(..., min_length=1)


# ---------------------------------------------------------------------------
# Request
# ---------------------------------------------------------------------------

class FarmerChatRequest(BaseModel):
    """
    All fields a farmer client sends for one conversational turn.
    session_id allows the backend to maintain cross-request memory.
    """
    message: str = Field(..., min_length=1, max_length=2000,
                         description="Question or symptom description from farmer (text or STT transcript)")
    session_id: Optional[str] = Field(
        None,
        description="Opaque client-generated UUID for server-side session memory. "
                    "If absent, a stateless single-turn response is returned.")
    crop: Optional[str] = Field(
        "General",
        description="Crop being discussed (e.g., Tomato, Sugarcane). Helps RAG retrieval.")
    language: Optional[Literal["English", "Hindi", "Marathi", "auto"]] = Field(
        "auto",
        description="Reply language. 'auto' detects from farmer's message.")
    district: Optional[str] = Field(
        None,
        description="Farmer's district (e.g., Kolhapur) for zone-specific advice.")
    agro_climatic_zone: Optional[str] = Field(
        None,
        description="Agro-climatic zone, derived from district if omitted.")
    farmer_preference: Optional[Literal["Organic", "Biological", "Chemical", "IPM", "All"]] = Field(
        "All",
        description="Treatment preference to filter advice just like the diagnosis engine.")
    diagnosis_context: Optional[str] = Field(
        None,
        description="Active diagnosis result JSON or plain summary if farmer just uploaded a photo.")
    conversation_history: List[ChatMessageItem] = Field(
        default_factory=list,
        description="Prior turns from this session (last N turns). "
                    "Client should pass these for stateless deployments.")


# ---------------------------------------------------------------------------
# Clarifying question sub-model
# ---------------------------------------------------------------------------

class ClarifyingQuestion(BaseModel):
    """Structured clarifying question the bot wants to ask before giving advice."""
    question: str
    reason: str = Field(description="Why this information is needed for a safe recommendation.")


# ---------------------------------------------------------------------------
# Structured answer sub-model (Phase 3 format spec)
# ---------------------------------------------------------------------------

class StructuredAnswer(BaseModel):
    """
    Short-answer-first formatted response required by Phase 3 spec:
    1. Short direct answer
    2. Step-by-step advice
    3. Cautions / safety notes
    4. Sources
    """
    short_answer: str = Field(description="One or two sentence direct answer to the farmer's question.")
    steps: List[str] = Field(default_factory=list, description="Ordered action steps the farmer should take.")
    cautions: List[str] = Field(default_factory=list, description="Safety warnings, PHI, mixing hazards, etc.")
    sources: List[str] = Field(default_factory=list, description="Cited ICAR/SAU/CIB&RC sources.")


# ---------------------------------------------------------------------------
# Response
# ---------------------------------------------------------------------------

class FarmerChatResponse(BaseModel):
    """Structured response from Kisan AI Agronomist chatbot."""
    success: bool = True
    session_id: Optional[str] = Field(None, description="Echo back session_id for client tracking.")
    reply: str = Field(description="Full human-readable reply in the detected/requested language.")
    language_detected: str = Field("English", description="Language the reply was generated in.")
    crop: Optional[str] = "General"
    district: Optional[str] = None
    agro_climatic_zone: Optional[str] = None
    structured_answer: Optional[StructuredAnswer] = Field(
        None,
        description="Parsed structured answer when available (short_answer, steps, cautions, sources).")
    clarifying_questions: List[ClarifyingQuestion] = Field(
        default_factory=list,
        description="If information is insufficient, bot returns questions instead of advice.")
    needs_expert: bool = Field(
        False,
        description="True when bot determines the case is high-risk or outside its competence. "
                    "Client should surface Expert Connect CTA.")
    expert_reason: Optional[str] = Field(
        None,
        description="Explanation of why the case is escalated to a human expert.")
    suggested_followups: List[str] = Field(
        default_factory=list,
        description="Contextual follow-up questions the farmer can tap.")
    engine_used: str = Field("unknown", description="Which LLM/fallback generated this reply.")
    sources: List[str] = Field(default_factory=list)
    audio_hint: Optional[str] = Field(
        None,
        description="Short TTS-friendly plain-text version of the reply for voice output.")


# ---------------------------------------------------------------------------
# Feedback endpoint
# ---------------------------------------------------------------------------

class ChatFeedbackRequest(BaseModel):
    """Farmer thumbs-up / thumbs-down signal for RLHF logging."""
    session_id: str
    turn_index: int = Field(ge=0, description="Zero-indexed turn number within the session.")
    rating: Literal["up", "down"] = Field(description="'up' = helpful, 'down' = not helpful.")
    comment: Optional[str] = Field(None, max_length=500,
                                   description="Optional text comment from the farmer.")


class ChatFeedbackResponse(BaseModel):
    success: bool = True
    message: str = "Feedback recorded. Thank you!"
