from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.db.base import Base


class Product(Base):
    """
    Agri-Input Product Catalog.
    Strictly linked via management_option_id to verified knowledge base treatments.
    """
    __tablename__ = "product"

    id = Column(Integer, primary_key=True, index=True)
    # KEY LINKAGE: Must correspond to verified scientific management option record
    management_option_id = Column(
        Integer,
        ForeignKey("management_option.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )
    commercial_name = Column(String(255), nullable=False, index=True)
    brand_name = Column(String(255), nullable=False)
    formulation = Column(String(100), nullable=True)  # WP, SC, EC, Granules
    active_ingredient = Column(String(255), nullable=False)
    package_size = Column(String(50), nullable=False)  # e.g., 1 Kg, 500 ml, 250 g
    manufacturer = Column(String(255), nullable=False)
    cibrc_registration = Column(String(100), nullable=True)  # Official government registration
    description = Column(Text, nullable=True)
    image_url = Column(String(500), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    # Relationships
    management_option = relationship("ManagementOption", back_populates="products")
    price_listings = relationship("PriceListing", back_populates="product", cascade="all, delete-orphan")
