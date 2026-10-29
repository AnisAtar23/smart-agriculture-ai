"""
Farmer Insight Database Model
Stores anonymized agronomic interview insights strictly with explicit farmer consent.
Provides full deletion capability per privacy compliance mandate.
"""

from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from app.db.base import Base


class FarmerInsight(Base):
    """
    Anonymized agronomic insight record extracted during field-interview mode.
    Raw audio is never stored by default.
    """
    __tablename__ = "farmer_insights"

    id = Column(Integer, primary_key=True, index=True)
    insight_id = Column(String(36), unique=True, index=True, nullable=False)
    session_id = Column(String(64), index=True, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    consent_flag = Column(Boolean, default=False, nullable=False)
    language = Column(String(20), default="English", nullable=False)
    district = Column(String(50), nullable=True)
    crop = Column(String(50), nullable=True)
    extracted_fields = Column(Text, nullable=True)  # JSON-encoded dictionary
    transcript = Column(Text, nullable=True)
    audio_stored = Column(Boolean, default=False, nullable=False)

    def __repr__(self) -> str:
        return f"<FarmerInsight {self.insight_id} ({self.crop} - {self.district})>"

