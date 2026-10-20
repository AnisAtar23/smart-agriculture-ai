import logging
from fastapi import APIRouter, HTTPException, status
from app.schemas.chatbot import FarmerChatRequest, FarmerChatResponse
from app.services.gemini_service import gemini_service

logger = logging.getLogger("smart_agriculture.api.chatbot")

router = APIRouter(prefix="/chatbot", tags=["AI Agronomist Voice & Chatbot"])


@router.post(
    "/chat",
    response_model=FarmerChatResponse,
    status_code=status.HTTP_200_OK,
    summary="Ask Kisan AI Agronomist questions via speech or text in Marathi, Hindi, or English",
)
def chat_with_agronomist(request: FarmerChatRequest):
    try:
        history_dicts = [
            {"role": turn.role, "content": turn.content}
            for turn in request.conversation_history
        ]
        result = gemini_service.chat(
            message=request.message,
            crop=request.crop,
            language=request.language or "English",
            diagnosis_context=request.diagnosis_context,
            conversation_history=history_dicts,
        )
        return FarmerChatResponse(
            success=True,
            reply=result["reply"],
            language=result["language"],
            crop=result.get("crop", "General"),
            sources=result.get("sources", []),
            suggested_followups=result.get("suggested_followups", []),
        )
    except Exception as e:
        logger.error(f"Chatbot error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Farmer AI chatbot error: {str(e)}",
        )
