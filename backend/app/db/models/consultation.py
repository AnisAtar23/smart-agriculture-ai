from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.db.base import Base


class ConsultationRequest(Base):
    """
    Expert consultation ticket routed when disease diagnosis confidence is low (< 0.70)
    or when a farmer requests specialist guidance.
    """
    __tablename__ = "consultation_request"

    id = Column(Integer, primary_key=True, index=True)
    ticket_id = Column(String(50), unique=True, index=True, nullable=False)
    farmer_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    farmer_name = Column(String(255), nullable=False)
    farmer_phone = Column(String(20), nullable=False)
    crop_name = Column(String(100), nullable=False)
    suspected_disease = Column(String(255), nullable=True)
    diagnosis_confidence = Column(Float, nullable=True)
    trigger_reason = Column(String(255), nullable=False)
    notes = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)
    assigned_expert_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    assigned_expert_name = Column(String(255), nullable=True)
    status = Column(String(50), default="OPEN", nullable=False)  # OPEN, ASSIGNED, RESOLVED, CLOSED
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    farmer = relationship("User", foreign_keys=[farmer_id], back_populates="consultations")
    assigned_expert = relationship("User", foreign_keys=[assigned_expert_id], back_populates="assigned_consultations")
    messages = relationship("ConsultationMessage", back_populates="consultation", cascade="all, delete-orphan")


class ConsultationMessage(Base):
    """
    Message history for real-time and asynchronous expert consultation tickets.
    """
    __tablename__ = "consultation_message"

    id = Column(Integer, primary_key=True, index=True)
    consultation_id = Column(Integer, ForeignKey("consultation_request.id", ondelete="CASCADE"), nullable=False, index=True)
    sender_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    sender_type = Column(String(50), nullable=False)  # FARMER, EXPERT, SYSTEM
    sender_name = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    sent_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    consultation = relationship("ConsultationRequest", back_populates="messages")
