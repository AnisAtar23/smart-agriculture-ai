from sqlalchemy import Column, Integer, String, Text, Numeric, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.db.base import Base


class Order(Base):
    """
    Purchase Order / Reservation request placed by a farmer.
    """
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    order_number = Column(String(50), unique=True, index=True, nullable=False)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    farmer_name = Column(String(255), nullable=False)
    farmer_phone = Column(String(20), nullable=False)
    delivery_address = Column(Text, nullable=False)
    city = Column(String(100), nullable=False)
    pincode = Column(String(10), nullable=False)
    total_amount = Column(Numeric(10, 2), nullable=False)
    payment_method = Column(String(50), default="Cash on Delivery / Store Pickup", nullable=False)
    status = Column(String(50), default="PENDING", nullable=False)  # PENDING, CONFIRMED, DISPATCHED, DELIVERED, CANCELLED
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    user = relationship("User", back_populates="orders")
    items = relationship("OrderItem", back_populates="order", cascade="all, delete-orphan")


class OrderItem(Base):
    """
    Individual product line item within an order, capturing snapshot pricing.
    """
    __tablename__ = "order_item"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="CASCADE"), nullable=False, index=True)
    listing_id = Column(Integer, ForeignKey("price_listing.id", ondelete="SET NULL"), nullable=True)
    product_name = Column(String(255), nullable=False)
    seller_name = Column(String(255), nullable=False)
    unit_price = Column(Numeric(10, 2), nullable=False)
    quantity = Column(Integer, nullable=False)
    subtotal = Column(Numeric(10, 2), nullable=False)

    # Relationships
    order = relationship("Order", back_populates="items")
