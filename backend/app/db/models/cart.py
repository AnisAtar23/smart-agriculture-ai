from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.db.base import Base


class CartItem(Base):
    """
    Shopping cart item linked to a specific seller's price listing.
    Supports both guest session IDs and authenticated user IDs.
    """
    __tablename__ = "cart_item"

    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String(128), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    listing_id = Column(Integer, ForeignKey("price_listing.id", ondelete="CASCADE"), nullable=False, index=True)
    quantity = Column(Integer, default=1, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    listing = relationship("PriceListing", back_populates="cart_items")
