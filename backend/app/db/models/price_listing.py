from sqlalchemy import Column, Integer, Numeric, Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.db.base import Base


class PriceListing(Base):
    """
    Multi-seller price and inventory listing for a product.
    Enables farmers to compare prices, availability, delivery fees, and delivery time.
    """
    __tablename__ = "price_listing"

    id = Column(Integer, primary_key=True, index=True)
    product_id = Column(Integer, ForeignKey("product.id", ondelete="CASCADE"), nullable=False, index=True)
    seller_id = Column(Integer, ForeignKey("seller.id", ondelete="CASCADE"), nullable=False, index=True)
    mrp = Column(Numeric(10, 2), nullable=False)
    selling_price = Column(Numeric(10, 2), nullable=False)
    stock_quantity = Column(Integer, default=0, nullable=False)
    is_available = Column(Boolean, default=True, nullable=False)
    delivery_available = Column(Boolean, default=True, nullable=False)
    delivery_fee = Column(Numeric(10, 2), default=0.00, nullable=False)
    estimated_delivery_days = Column(Integer, default=2, nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    # Relationships
    product = relationship("Product", back_populates="price_listings")
    seller = relationship("Seller", back_populates="price_listings")
    cart_items = relationship("CartItem", back_populates="listing", cascade="all, delete-orphan")
