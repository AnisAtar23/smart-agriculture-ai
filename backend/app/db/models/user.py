from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from sqlalchemy.orm import relationship
from app.db.base import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=True)
    role = Column(String(50), default="FARMER", nullable=False)  # FARMER, SELLER, EXPERT, ADMIN
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    seller_profile = relationship("Seller", back_populates="user", uselist=False)
    orders = relationship("Order", back_populates="user")
    consultations = relationship("ConsultationRequest", back_populates="farmer", foreign_keys="ConsultationRequest.farmer_id")
    assigned_consultations = relationship("ConsultationRequest", back_populates="assigned_expert", foreign_keys="ConsultationRequest.assigned_expert_id")
