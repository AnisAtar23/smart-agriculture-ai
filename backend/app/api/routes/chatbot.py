"""
Phase 3 Chatbot API Route
POST /api/v1/chatbot/chat      — multilingual conversational RAG advisory
POST /api/v1/chatbot/feedback  — thumbs-up / thumbs-down feedback logging
GET  /api/v1/chatbot/session/{session_id} — session history (last N turns)
"""

from __future__ import annotations

import logging
from typing import List

from fastapi import APIRouter, HTTPException, status

from app.schemas.chatbot import (
    ChatFeedbackRequest,
    ChatFeedbackResponse,
    ChatMessageItem,
    FarmerChatRequest,
    FarmerChatResponse,
)
from app.services.chat_service import chat_service, _get_session_history

logger = logging.getLogger("smart_agriculture.api.chatbot")

router = APIRouter(prefix="/chatbot", tags=["Phase 3: Multilingual RAG Chatbot"])


# ---------------------------------------------------------------------------
# Main chat endpoint
# ---------------------------------------------------------------------------

@router.post(
    "/chat",
    response_model=FarmerChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Kisan AI: Multilingual RAG agronomist chat (English / Hindi / Marathi)",
    description=(
        "Send a farming question in English, Marathi, or Hindi. "
        "The system auto-detects language, retrieves verified Package of Practices knowledge, "
        "checks for clarifying information gaps, enforces farmer preference and CIB&RC rules, "
        "generates a structured reply (short answer → steps → cautions → sources), "
        "and maintains cross-request session memory via session_id."
    ),
)
def chat_with_agronomist(request: FarmerChatRequest) -> FarmerChatResponse:
    try:
        return chat_service.process(request)
    except Exception as e:
        logger.error("Chat endpoint error: %s", e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Kisan AI chatbot error: {str(e)}",
        )


# ---------------------------------------------------------------------------
# Feedback endpoint
# ---------------------------------------------------------------------------

@router.post(
    "/feedback",
    response_model=ChatFeedbackResponse,
    status_code=status.HTTP_200_OK,
    summary="Submit thumbs-up or thumbs-down feedback for a chat turn",
)
def submit_feedback(request: ChatFeedbackRequest) -> ChatFeedbackResponse:
    try:
        chat_service.record_feedback(
            session_id=request.session_id,
            turn_index=request.turn_index,
            rating=request.rating,
            comment=request.comment,
        )
        return ChatFeedbackResponse(success=True, message="Feedback recorded. Thank you!")
    except Exception as e:
        logger.error("Feedback endpoint error: %s", e, exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Feedback recording error: {str(e)}",
        )


# ---------------------------------------------------------------------------
# Session history retrieval
# ---------------------------------------------------------------------------

@router.get(
    "/session/{session_id}",
    response_model=List[ChatMessageItem],
    status_code=status.HTTP_200_OK,
    summary="Retrieve the conversation history for a session",
)
def get_session_history(session_id: str) -> List[ChatMessageItem]:
    history = _get_session_history(session_id)
    if not history:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No session found for session_id={session_id}. "
                   "Sessions expire when the server restarts.",
        )
    return [ChatMessageItem(role=t["role"], content=t["content"]) for t in history]
