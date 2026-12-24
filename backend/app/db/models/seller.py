from sqlalchemy import Column, Integer, String, Text, Float, Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.db.base import Base


class Seller(Base):
    __tablename__ = "seller"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    business_name = Column(String(255), nullable=False)
    license_number = Column(String(100), unique=True, nullable=False, index=True)  # CIBRC / State Dealer License
    phone = Column(String(20), nullable=False)
    email = Column(String(255), nullable=True)
    is_verified = Column(Boolean, default=True, nullable=False)
    rating = Column(Float, default=4.5, nullable=False)

    # Geolocation coordinates for nearby radius queries
    latitude = Column(Float, nullable=False, index=True)
    longitude = Column(Float, nullable=False, index=True)

    address = Column(Text, nullable=False)
    city = Column(String(100), nullable=False, index=True)
    state = Column(String(100), nullable=False)
    pincode = Column(String(10), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="seller_profile")
    price_listings = relationship("PriceListing", back_populates="seller", cascade="all, delete-orphan")
