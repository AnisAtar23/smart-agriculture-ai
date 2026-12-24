import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from app.schemas.experts import (
    ConsultationRequestCreate,
    ConsultationResponse,
    ChatMessageCreate,
    ChatMessageResponse,
)

logger = logging.getLogger("smart_agriculture.services.experts")


class ExpertService:
    """
    Manages consultation tickets routed automatically from low-confidence diagnoses (< 0.70)
    or raised manually by farmers, and powers the real-time expert advisory discussion thread.
    """

    def __init__(self):
        self._consultations: Dict[int, ConsultationResponse] = {}
        self._messages: Dict[int, List[ChatMessageResponse]] = {}
        self._seed_initial_tickets()

    def _seed_initial_tickets(self):
        ticket_id = 1
        created_time = datetime.utcnow()
        ticket = ConsultationResponse(
            id=ticket_id,
            ticket_id="TKT-AGRI-001",
            farmer_name="Ramesh Patel",
            farmer_phone="+91-9876543210",
            crop_name="Tomato",
            trigger_reason="Low diagnosis confidence (0.53) - Early Blight Suspected",
            status="ASSIGNED",
            assigned_expert_name="Dr. S. K. Deshmukh (Plant Pathologist)",
            created_at=created_time,
            messages=[],
        )
        self._consultations[ticket_id] = ticket
        self._messages[ticket_id] = [
            ChatMessageResponse(
                id=1,
                consultation_id=ticket_id,
                sender_type="farmer",
                message="Diagnosed as potential Early Blight, but confidence was 53%. Leaves have irregular chlorotic halos.",
                sent_at=created_time,
            ),
            ChatMessageResponse(
                id=2,
                consultation_id=ticket_id,
                sender_type="expert",
                message="Hello Ramesh. Looking at the lesion margins, the concentric rings are faint. I recommend starting with Trichoderma biological spray and avoiding nitrogen surplus.",
                sent_at=created_time,
            ),
        ]
        ticket.messages = self._messages[ticket_id]

    def create_consultation(
        self, req: ConsultationRequestCreate, user_id: Optional[int] = None, db: Optional[Session] = None
    ) -> ConsultationResponse:
        created_at = datetime.utcnow()

        if db is not None:
            try:
                from app.db.models.consultation import ConsultationRequest as DBConsultation, ConsultationMessage as DBMessage

                new_count = db.query(DBConsultation).count() + 1
                ticket_code = f"TKT-AGRI-{new_count:03d}"

                db_ticket = DBConsultation(
                    ticket_id=ticket_code,
                    farmer_id=user_id,
                    farmer_name=req.farmer_name,
                    farmer_phone=req.farmer_phone,
                    crop_name=req.crop_name,
                    trigger_reason=req.trigger_reason,
                    notes=req.notes,
                    status="OPEN",
                    assigned_expert_name="Agricultural Extension Desk",
                )
                db.add(db_ticket)
                db.flush()

                initial_text = f"Consultation ticket opened: {req.trigger_reason}." + (f" Notes: {req.notes}" if req.notes else "")
                db_msg = DBMessage(
                    consultation_id=db_ticket.id,
                    sender_id=user_id,
                    sender_type="farmer",
                    sender_name=req.farmer_name,
                    message=initial_text,
                )
                db.add(db_msg)
                db.commit()
                db.refresh(db_ticket)

                msg_resp = [
                    ChatMessageResponse(
                        id=db_msg.id,
                        consultation_id=db_ticket.id,
                        sender_type=db_msg.sender_type,
                        message=db_msg.message,
                        sent_at=db_msg.sent_at or created_at,
                    )
                ]

                return ConsultationResponse(
                    id=db_ticket.id,
                    ticket_id=db_ticket.ticket_id,
                    farmer_name=db_ticket.farmer_name,
                    farmer_phone=db_ticket.farmer_phone,
                    crop_name=db_ticket.crop_name,
                    trigger_reason=db_ticket.trigger_reason,
                    status=db_ticket.status,
                    assigned_expert_name=db_ticket.assigned_expert_name,
                    created_at=db_ticket.created_at,
                    messages=msg_resp,
                )
            except Exception as e:
                logger.warning(f"Database consultation creation failed: {e}")

        # In-memory fallback
        new_id = len(self._consultations) + 1
        ticket_id = f"TKT-AGRI-{new_id:03d}"

        ticket = ConsultationResponse(
            id=new_id,
            ticket_id=ticket_id,
            farmer_name=req.farmer_name,
            farmer_phone=req.farmer_phone,
            crop_name=req.crop_name,
            trigger_reason=req.trigger_reason,
            status="OPEN",
            assigned_expert_name="Agricultural Extension Desk",
            created_at=created_at,
            messages=[],
        )

        initial_msg = f"Consultation ticket opened: {req.trigger_reason}." + (f" Notes: {req.notes}" if req.notes else "")
        msg_obj = ChatMessageResponse(
            id=1,
            consultation_id=new_id,
            sender_type="farmer",
            message=initial_msg,
            sent_at=created_at,
        )

        self._consultations[new_id] = ticket
        self._messages[new_id] = [msg_obj]
        ticket.messages = [msg_obj]
        return ticket

    def get_consultations(self, db: Optional[Session] = None) -> List[ConsultationResponse]:
        if db is not None:
            try:
                from app.db.models.consultation import ConsultationRequest as DBConsultation
                tickets = db.query(DBConsultation).order_by(DBConsultation.created_at.desc()).all()
                results = []
                for t in tickets:
                    msgs = [
                        ChatMessageResponse(
                            id=m.id,
                            consultation_id=t.id,
                            sender_type=m.sender_type,
                            message=m.message,
                            sent_at=m.sent_at,
                        )
                        for m in t.messages
                    ]
                    results.append(
                        ConsultationResponse(
                            id=t.id,
                            ticket_id=t.ticket_id,
                            farmer_name=t.farmer_name,
                            farmer_phone=t.farmer_phone,
                            crop_name=t.crop_name,
                            trigger_reason=t.trigger_reason,
                            status=t.status,
                            assigned_expert_name=t.assigned_expert_name,
                            created_at=t.created_at,
                            messages=msgs,
                        )
                    )
                if results:
                    return results
            except Exception as e:
                logger.warning(f"Database consultations query failed: {e}")

        results = []
        for c in self._consultations.values():
            c.messages = self._messages.get(c.id, [])
            results.append(c)
        return results

    def get_consultation(self, consultation_id: int, db: Optional[Session] = None) -> Optional[ConsultationResponse]:
        if db is not None:
            try:
                from app.db.models.consultation import ConsultationRequest as DBConsultation
                t = db.query(DBConsultation).filter(DBConsultation.id == consultation_id).first()
                if t:
                    msgs = [
                        ChatMessageResponse(
                            id=m.id,
                            consultation_id=t.id,
                            sender_type=m.sender_type,
                            message=m.message,
                            sent_at=m.sent_at,
                        )
                        for m in t.messages
                    ]
                    return ConsultationResponse(
                        id=t.id,
                        ticket_id=t.ticket_id,
                        farmer_name=t.farmer_name,
                        farmer_phone=t.farmer_phone,
                        crop_name=t.crop_name,
                        trigger_reason=t.trigger_reason,
                        status=t.status,
                        assigned_expert_name=t.assigned_expert_name,
                        created_at=t.created_at,
                        messages=msgs,
                    )
            except Exception as e:
                logger.warning(f"Database consultation retrieval failed: {e}")

        c = self._consultations.get(consultation_id)
        if c:
            c.messages = self._messages.get(consultation_id, [])
        return c

    def add_message(
        self, consultation_id: int, msg: ChatMessageCreate, user_id: Optional[int] = None, db: Optional[Session] = None
    ) -> ChatMessageResponse:
        sent_time = datetime.utcnow()

        if db is not None:
            try:
                from app.db.models.consultation import ConsultationRequest as DBConsultation, ConsultationMessage as DBMessage
                t = db.query(DBConsultation).filter(DBConsultation.id == consultation_id).first()
                if not t:
                    raise ValueError(f"Consultation ticket #{consultation_id} not found.")

                db_msg = DBMessage(
                    consultation_id=t.id,
                    sender_id=user_id,
                    sender_type=msg.sender_type,
                    sender_name="Participant",
                    message=msg.message,
                )
                db.add(db_msg)
                db.commit()
                db.refresh(db_msg)

                return ChatMessageResponse(
                    id=db_msg.id,
                    consultation_id=consultation_id,
                    sender_type=db_msg.sender_type,
                    message=db_msg.message,
                    sent_at=db_msg.sent_at or sent_time,
                )
            except Exception as e:
                logger.warning(f"Database chat message save failed: {e}")

        if consultation_id not in self._consultations:
            raise ValueError(f"Consultation ticket #{consultation_id} not found.")

        msg_list = self._messages.setdefault(consultation_id, [])
        new_msg = ChatMessageResponse(
            id=len(msg_list) + 1,
            consultation_id=consultation_id,
            sender_type=msg.sender_type,
            message=msg.message,
            sent_at=sent_time,
        )
        msg_list.append(new_msg)
        return new_msg


expert_service = ExpertService()
