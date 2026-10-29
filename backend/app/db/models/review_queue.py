"""
Phase 5 Review Queue Database Model
Stores farmer-reported diagnosis corrections strictly with explicit consent.
Queued for human agronomist audit (never auto-trained).
"""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from app.db.base import Base


class ReviewQueueItem(Base):
    """
    Holds farmer-corrected crop and disease labels for expert review.
    Ensures safe data curation without automatic retraining on unvalidated farmer submissions.
    """
    __tablename__ = "feedback_review_queue"

    id = Column(Integer, primary_key=True, index=True)
    feedback_id = Column(String(36), unique=True, index=True, nullable=False)
    session_id = Column(String(64), index=True, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    district = Column(String(50), nullable=True)
    original_crop = Column(String(50), nullable=True)
    original_disease = Column(String(100), nullable=True)
    corrected_crop = Column(String(50), nullable=False)
    corrected_disease = Column(String(100), nullable=True)
    farmer_comment = Column(Text, nullable=True)
    consent_flag = Column(Boolean, default=False, nullable=False)
    status = Column(String(20), default="PENDING", nullable=False)  # PENDING, APPROVED, REJECTED
    reviewed_by = Column(String(100), nullable=True)
    review_notes = Column(Text, nullable=True)
    reviewed_at = Column(DateTime, nullable=True)

    def __repr__(self) -> str:
        return f"<ReviewQueueItem {self.feedback_id} ({self.corrected_crop} - {self.status})>"

