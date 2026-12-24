from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.api.deps import get_db, get_optional_current_user
from app.db.models.user import User
from app.services.expert_service import expert_service
from app.schemas.experts import (
    ConsultationRequestCreate,
    ConsultationResponse,
    ChatMessageCreate,
    ChatMessageResponse,
)

router = APIRouter(prefix="/consultations", tags=["Expert Connect"])


@router.post(
    "",
    response_model=ConsultationResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create an expert consultation ticket (automated trigger or farmer initiated)",
)
def create_consultation(
    request: ConsultationRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_optional_current_user),
):
    user_id = current_user.id if current_user else None
    return expert_service.create_consultation(request, user_id=user_id, db=db)


@router.get(
    "",
    response_model=List[ConsultationResponse],
    summary="List all consultation requests and advisory tickets",
)
def list_consultations(db: Session = Depends(get_db)):
    return expert_service.get_consultations(db=db)


@router.get(
    "/{consultation_id}",
    response_model=ConsultationResponse,
    summary="Get consultation ticket details and full discussion transcript",
)
def get_consultation(consultation_id: int, db: Session = Depends(get_db)):
    consultation = expert_service.get_consultation(consultation_id, db=db)
    if not consultation:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Consultation #{consultation_id} not found",
        )
    return consultation


@router.post(
    "/{consultation_id}/messages",
    response_model=ChatMessageResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Send a message in the consultation chat thread",
)
def send_chat_message(
    consultation_id: int,
    message: ChatMessageCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_optional_current_user),
):
    try:
        user_id = current_user.id if current_user else None
        return expert_service.add_message(consultation_id, message, user_id=user_id, db=db)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
