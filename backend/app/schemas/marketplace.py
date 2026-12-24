from typing import List, Optional
from datetime import datetime
from pydantic import BaseModel, Field


class SellerBase(BaseModel):
    name: str
    contact_phone: str
    business_license: Optional[str] = None
    is_verified: bool = False
    latitude: float
    longitude: float
    address: str
    city: str
    state: str


class SellerResponse(SellerBase):
    id: int
    distance_km: Optional[float] = None

    class Config:
        from_attributes = True


class PriceListingResponse(BaseModel):
    id: int
    seller: SellerResponse
    price: float
    unit: str  # e.g., "1 L", "500 ml", "1 kg"
    stock_quantity: int
    is_in_stock: bool
    last_updated: datetime

    class Config:
        from_attributes = True


class ProductResponse(BaseModel):
    id: int
    name: str
    brand: str
    management_option_id: int  # Linked directly to verified knowledge base
    active_ingredient: str
    category: str  # Biological, Organic, Conventional
    image_url: Optional[str] = None
    listings: List[PriceListingResponse] = []
    min_price: Optional[float] = None
    max_price: Optional[float] = None

    class Config:
        from_attributes = True


class CartItemCreate(BaseModel):
    listing_id: int
    quantity: int = Field(..., ge=1)


class CartItemResponse(BaseModel):
    id: int
    listing_id: int
    product_name: str
    brand: str
    seller_name: str
    unit_price: float
    unit: str
    quantity: int
    subtotal: float

    class Config:
        from_attributes = True


class CartResponse(BaseModel):
    items: List[CartItemResponse]
    total_amount: float
    item_count: int


class OrderCreate(BaseModel):
    farmer_name: str
    farmer_phone: str
    delivery_address: str
    notes: Optional[str] = None


class OrderItemResponse(BaseModel):
    id: int
    product_name: str
    seller_name: str
    unit_price: float
    quantity: int
    subtotal: float

    class Config:
        from_attributes = True


class OrderResponse(BaseModel):
    id: int
    order_number: str
    farmer_name: str
    farmer_phone: str
    delivery_address: str
    status: str  # "PENDING_SELLER_CONFIRMATION", "ACCEPTED", "DISPATCHED", "DELIVERED", "CANCELLED"
    total_amount: float
    created_at: datetime
    items: List[OrderItemResponse] = []

    class Config:
        from_attributes = True
