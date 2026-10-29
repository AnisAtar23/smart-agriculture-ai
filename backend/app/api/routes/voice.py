"""
Phase 4 Voice API Routes
Endpoints:
- POST   /api/v1/voice/transcribe          (Groq Whisper STT: mr, hi, en)
- POST   /api/v1/voice/chat                (End-to-End Voice Chat with RAG Advisory)
- POST   /api/v1/voice/interview           (Conversational Field Interview Mode)
- GET    /api/v1/voice/insights            (List Anonymized Insights - Consent Governed)
- DELETE /api/v1/voice/insights/{insight_id} (Privacy Erase per Right-to-be-Forgotten)
- GET    /api/v1/voice/capabilities        (System STT/TTS Technical Specifications)
"""

from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.voice import (
    FarmerFieldInterview,
    FarmerInsightOut,
    FieldInterviewTurnRequest,
    FieldInterviewTurnResponse,
    InsightDeleteResponse,
    TranscriptionResponse,
    VoiceChatResponse,
)
from app.services.voice_service import voice_service

logger = logging.getLogger("smart_agriculture.api.voice")

router = APIRouter(prefix="/voice", tags=["Phase 4: Voice Agent & Field Interview"])


# ---------------------------------------------------------------------------
# 1. Speech-to-Text Transcription Endpoint
# ---------------------------------------------------------------------------

@router.post(
    "/transcribe",
    response_model=TranscriptionResponse,
    status_code=status.HTTP_200_OK,
    summary="Transcribe farmer speech using Groq Whisper (mr, hi, en)",
    description=(
        "Upload audio recorded via browser MediaRecorder or native audio recorder. "
        "Max 25MB. Supports wav, mp3, m4a, webm, ogg, flac, aac. "
        "Returns transcription text, detected language, duration, and engine metadata."
    ),
)
async def transcribe_audio_endpoint(
    file: UploadFile = File(..., description="Recorded audio file (max 25MB)"),
    language_hint: Optional[str] = Form(None, description="Language hint: mr, hi, en, or auto"),
) -> TranscriptionResponse:
    try:
        file_bytes = await file.read()
        return voice_service.transcribe_audio(
            file_bytes=file_bytes,
            filename=file.filename or "recording.wav",
            content_type=file.content_type or "audio/wav",
            language_hint=language_hint,
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        logger.error(f"Voice transcribe error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Speech transcription error: {str(e)}",
        )


# ---------------------------------------------------------------------------
# 2. End-to-End Voice Chat Endpoint
# ---------------------------------------------------------------------------

@router.post(
    "/chat",
    response_model=VoiceChatResponse,
    status_code=status.HTTP_200_OK,
    summary="End-to-End voice conversation: Whisper STT -> Kisan AI RAG -> TTS audio hint",
    description=(
        "Takes raw farmer audio, transcribes it via Whisper, retrieves agronomic package of practices, "
        "formats a clean audio_hint for native client speech synthesis, and optionally persists "
        "an anonymized insight if explicit consent is granted."
    ),
)
async def voice_chat_endpoint(
    file: UploadFile = File(..., description="Recorded audio question"),
    session_id: Optional[str] = Form(None),
    crop: Optional[str] = Form("General"),
    district: Optional[str] = Form(None),
    language: Optional[str] = Form("auto"),
    farmer_preference: Optional[str] = Form("All"),
    consent_flag: bool = Form(False, description="Consent to store anonymized agronomic query"),
    db: Session = Depends(get_db),
) -> VoiceChatResponse:
    try:
        file_bytes = await file.read()
        return voice_service.process_voice_chat(
            file_bytes=file_bytes,
            filename=file.filename or "recording.wav",
            content_type=file.content_type or "audio/wav",
            session_id=session_id,
            crop=crop,
            district=district,
            language=language,
            farmer_preference=farmer_preference,
            consent_flag=consent_flag,
            db=db,
        )
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    except Exception as e:
        logger.error(f"Voice chat endpoint error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Voice chat error: {str(e)}",
        )


# ---------------------------------------------------------------------------
# 3. Conversational Field Interview Turn
# ---------------------------------------------------------------------------

@router.post(
    "/interview",
    response_model=FieldInterviewTurnResponse,
    status_code=status.HTTP_200_OK,
    summary="Interactive field interview to extract structured crop context",
    description=(
        "Farmer provides natural answers in Marathi, Hindi, or English. "
        "The agent progressively extracts crop, stage, area, irrigation, onset, and spread %. "
        "When complete, structured context can pre-fill diagnosis and treatment engines."
    ),
)
def field_interview_turn(
    request: FieldInterviewTurnRequest,
    db: Session = Depends(get_db),
) -> FieldInterviewTurnResponse:
    try:
        return voice_service.process_interview_turn(request, db=db)
    except Exception as e:
        logger.error(f"Field interview error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Field interview error: {str(e)}",
        )


# ---------------------------------------------------------------------------
# 4. Insights Listing (Consent-governed)
# ---------------------------------------------------------------------------

@router.get(
    "/insights",
    response_model=List[FarmerInsightOut],
    status_code=status.HTTP_200_OK,
    summary="List anonymized farmer insights recorded with explicit consent",
)
def list_farmer_insights(
    limit: int = 50,
    db: Session = Depends(get_db),
) -> List[FarmerInsightOut]:
    try:
        records = voice_service.list_insights(db, limit=limit)
        results = []
        for r in records:
            extracted = None
            if r.extracted_fields:
                try:
                    extracted = json.loads(r.extracted_fields)
                except Exception:
                    extracted = {"raw": r.extracted_fields}
            results.append(
                FarmerInsightOut(
                    insight_id=r.insight_id,
                    session_id=r.session_id,
                    created_at=r.created_at,
                    consent_flag=r.consent_flag,
                    language=r.language,
                    district=r.district,
                    crop=r.crop,
                    extracted_fields=extracted,
                    transcript=r.transcript,
                    audio_stored=r.audio_stored,
                )
            )
        return results
    except Exception as e:
        logger.error(f"List insights error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to list insights: {str(e)}",
        )


# ---------------------------------------------------------------------------
# 5. Right-to-be-Forgotten Deletion Endpoint
# ---------------------------------------------------------------------------

@router.delete(
    "/insights/{insight_id}",
    response_model=InsightDeleteResponse,
    status_code=status.HTTP_200_OK,
    summary="Permanently delete a farmer insight record per privacy compliance",
)
def delete_farmer_insight(
    insight_id: str,
    db: Session = Depends(get_db),
) -> InsightDeleteResponse:
    try:
        deleted = voice_service.delete_insight(db, insight_id=insight_id)
        if not deleted:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Farmer insight with ID '{insight_id}' not found.",
            )
        return InsightDeleteResponse(
            success=True,
            message="Farmer insight permanently deleted per privacy policy.",
            insight_id=insight_id,
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Delete insight error: {e}", exc_info=True)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete insight: {str(e)}",
        )


# ---------------------------------------------------------------------------
# 6. Honest Capabilities Endpoint
# ---------------------------------------------------------------------------

@router.get(
    "/capabilities",
    response_model=Dict[str, Any],
    status_code=status.HTTP_200_OK,
    summary="Report voice agent technical specifications and Indic language capabilities",
)
def get_voice_capabilities() -> Dict[str, Any]:
    return voice_service.get_capabilities()

