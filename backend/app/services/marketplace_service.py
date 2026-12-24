import math
import logging
from typing import List, Optional, Dict, Any
from datetime import datetime
from sqlalchemy.orm import Session
from app.schemas.marketplace import (
    SellerResponse,
    ProductResponse,
    PriceListingResponse,
    CartItemResponse,
    CartResponse,
    OrderResponse,
    OrderItemResponse,
)

logger = logging.getLogger("smart_agriculture.services.marketplace")


def haversine_distance_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """
    Computes great-circle distance between two GPS coordinates in kilometers.
    """
    R = 6371.0  # Earth's radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = (
        math.sin(dlat / 2) ** 2
        + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2) ** 2
    )
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return round(R * c, 2)


class MarketplaceService:
    """
    Handles verified seller discovery via GPS geolocation, product catalog linked directly
    to verified management_option records, multi-seller price comparison, and cart/order requests.
    """

    def __init__(self):
        # In-memory storage fallback for offline dev/tests
        self._cart_storage: Dict[str, List[Dict[str, Any]]] = {}
        self._order_storage: Dict[str, OrderResponse] = {}

    def get_sellers_nearby(
        self, latitude: float, longitude: float, radius_km: float = 50.0, db: Optional[Session] = None
    ) -> List[SellerResponse]:
        results = []
        if db is not None:
            try:
                from app.db.models.seller import Seller
                sellers = db.query(Seller).filter(Seller.is_verified == True).all()
                for s in sellers:
                    dist = haversine_distance_km(latitude, longitude, s.latitude, s.longitude)
                    if dist <= radius_km:
                        results.append(
                            SellerResponse(
                                id=s.id,
                                name=s.business_name,
                                contact_phone=s.phone,
                                business_license=s.license_number,
                                is_verified=s.is_verified,
                                latitude=s.latitude,
                                longitude=s.longitude,
                                address=s.address,
                                city=s.city,
                                state=s.state,
                                distance_km=dist,
                            )
                        )
                results.sort(key=lambda x: x.distance_km or 0)
                if results:
                    return results
            except Exception as e:
                logger.warning(f"Database seller query failed: {e}")

        # Fallback demo sellers
        fallback_sellers = [
            {"id": 1, "name": "Kisan Seva Kendra & Agro Agencies", "contact_phone": "+91-9823101122", "business_license": "MH-PUN-FERT-2023-0841", "is_verified": True, "latitude": 18.5204, "longitude": 73.8567, "address": "APMC Market Yard", "city": "Pune", "state": "Maharashtra"},
            {"id": 2, "name": "Sahyadri Krishi Vikas Kendra", "contact_phone": "+91-9822409988", "business_license": "MH-NSK-PEST-2022-1190", "is_verified": True, "latitude": 19.9975, "longitude": 73.7898, "address": "Station Road", "city": "Nashik", "state": "Maharashtra"},
            {"id": 3, "name": "Green Harvest Inputs & Bio Solutions", "contact_phone": "+91-9890215544", "business_license": "MH-BRM-BIO-2024-3401", "is_verified": True, "latitude": 18.1517, "longitude": 74.5772, "address": "MIDC Agro Cluster", "city": "Baramati", "state": "Maharashtra"},
        ]
        for s in fallback_sellers:
            dist = haversine_distance_km(latitude, longitude, s["latitude"], s["longitude"])
            if dist <= radius_km:
                s_copy = dict(s)
                s_copy["distance_km"] = dist
                results.append(SellerResponse(**s_copy))
        results.sort(key=lambda x: x.distance_km or 0)
        return results

    def get_products(
        self,
        management_option_id: Optional[int] = None,
        category: Optional[str] = None,
        crop_name: Optional[str] = None,
        db: Optional[Session] = None,
    ) -> List[ProductResponse]:
        products_out = []
        if db is not None:
            try:
                from app.db.models.product import Product
                from app.db.models.price_listing import PriceListing
                from app.db.models.knowledge import ManagementOption
                query = db.query(Product).filter(Product.is_active == True)
                if management_option_id is not None:
                    query = query.filter(Product.management_option_id == management_option_id)

                rows = query.all()
                for prod in rows:
                    cat = prod.management_option.category if prod.management_option else "General"
                    if category and cat.lower() != category.lower():
                        continue

                    listings_schema = []
                    prices = []
                    for l in prod.price_listings:
                        if l.is_available:
                            prices.append(float(l.selling_price))
                            seller_schema = SellerResponse(
                                id=l.seller.id,
                                name=l.seller.business_name,
                                contact_phone=l.seller.phone,
                                business_license=l.seller.license_number,
                                is_verified=l.seller.is_verified,
                                latitude=l.seller.latitude,
                                longitude=l.seller.longitude,
                                address=l.seller.address,
                                city=l.seller.city,
                                state=l.seller.state,
                                distance_km=None,
                            )
                            listings_schema.append(
                                PriceListingResponse(
                                    id=l.id,
                                    seller=seller_schema,
                                    price=float(l.selling_price),
                                    unit=prod.package_size,
                                    stock_quantity=l.stock_quantity,
                                    is_in_stock=l.stock_quantity > 0,
                                    last_updated=l.updated_at or datetime.utcnow(),
                                )
                            )

                    # Sort listings by selling price ascending (lowest price first!)
                    listings_schema.sort(key=lambda x: x.price)

                    products_out.append(
                        ProductResponse(
                            id=prod.id,
                            name=prod.commercial_name,
                            brand=prod.brand_name,
                            management_option_id=prod.management_option_id,
                            active_ingredient=prod.active_ingredient,
                            category=cat,
                            image_url=prod.image_url,
                            min_price=min(prices) if prices else 0.0,
                            max_price=max(prices) if prices else 0.0,
                            listings=listings_schema,
                        )
                    )
                if products_out:
                    return products_out
            except Exception as e:
                logger.warning(f"Database products query failed: {e}")

        # Fallback static catalog if DB is empty
        seller1 = SellerResponse(id=1, name="Kisan Seva Kendra & Agro Agencies", contact_phone="+91-9823101122", is_verified=True, latitude=18.5204, longitude=73.8567, address="APMC Market Yard", city="Pune", state="Maharashtra", distance_km=2.4)
        seller2 = SellerResponse(id=2, name="Sahyadri Krishi Vikas Kendra", contact_phone="+91-9822409988", is_verified=True, latitude=19.9975, longitude=73.7898, address="Station Road", city="Nashik", state="Maharashtra", distance_km=3.8)
        seller3 = SellerResponse(id=3, name="Green Harvest Inputs & Bio Solutions", contact_phone="+91-9890215544", is_verified=True, latitude=18.1517, longitude=74.5772, address="MIDC Agro Cluster", city="Baramati", state="Maharashtra", distance_km=5.1)

        catalog = [
            ProductResponse(
                id=1,
                name="Dr. Bacto's Dermus Bio-Fungicide",
                brand="Anand Agro Care",
                management_option_id=1,
                active_ingredient="Trichoderma viride / harzianum (2x10^6 CFU/g)",
                category="Biological",
                image_url="https://images.unsplash.com/photo-1592417817098-8f3d6910985c?auto=format&fit=crop&w=400&q=80",
                min_price=365.0,
                max_price=380.0,
                listings=[
                    PriceListingResponse(id=1, seller=seller3, price=365.0, unit="1 Kg Pack", stock_quantity=80, is_in_stock=True, last_updated=datetime.utcnow()),
                    PriceListingResponse(id=2, seller=seller1, price=380.0, unit="1 Kg Pack", stock_quantity=45, is_in_stock=True, last_updated=datetime.utcnow()),
                ],
            ),
            ProductResponse(
                id=2,
                name="Neem Gold Organic Anti-Foliar Concentrate",
                brand="Godrej Agrovet",
                management_option_id=2,
                active_ingredient="Cold-Pressed Azadirachtin 10000 PPM",
                category="Organic",
                image_url="https://images.unsplash.com/photo-1530595467537-0b5996c41f2d?auto=format&fit=crop&w=400&q=80",
                min_price=540.0,
                max_price=560.0,
                listings=[
                    PriceListingResponse(id=3, seller=seller2, price=540.0, unit="1 Liter Bottle", stock_quantity=15, is_in_stock=True, last_updated=datetime.utcnow()),
                    PriceListingResponse(id=4, seller=seller1, price=560.0, unit="1 Liter Bottle", stock_quantity=30, is_in_stock=True, last_updated=datetime.utcnow()),
                ],
            ),
            ProductResponse(
                id=3,
                name="Custodia Systemic Fungicide",
                brand="ADAMA India",
                management_option_id=3,
                active_ingredient="Azoxystrobin 18.2% + Difenoconazole 11.4% SC",
                category="Conventional Chemical",
                image_url="https://images.unsplash.com/photo-1585314062340-f1a5a7c9328d?auto=format&fit=crop&w=400&q=80",
                min_price=960.0,
                max_price=990.0,
                listings=[
                    PriceListingResponse(id=5, seller=seller2, price=960.0, unit="250 ml Pack", stock_quantity=40, is_in_stock=True, last_updated=datetime.utcnow()),
                    PriceListingResponse(id=6, seller=seller1, price=990.0, unit="250 ml Pack", stock_quantity=22, is_in_stock=True, last_updated=datetime.utcnow()),
                ],
            ),
        ]

        if management_option_id is not None:
            catalog = [p for p in catalog if p.management_option_id == management_option_id]
        if category:
            catalog = [p for p in catalog if p.category.lower() == category.lower()]
        return catalog

    def get_product_price_comparison(self, product_id: int, db: Optional[Session] = None) -> List[PriceListingResponse]:
        products = self.get_products(db=db)
        for p in products:
            if p.id == product_id:
                # Return listings sorted by lowest price
                return sorted(p.listings, key=lambda x: x.price)
        return []

    def add_to_cart(
        self, session_id: str, listing_id: int, quantity: int = 1, user_id: Optional[int] = None, db: Optional[Session] = None
    ) -> CartResponse:
        if db is not None:
            try:
                from app.db.models.cart import CartItem
                from app.db.models.price_listing import PriceListing
                listing = db.query(PriceListing).filter(PriceListing.id == listing_id).first()
                if not listing:
                    raise ValueError(f"Price listing #{listing_id} not found.")

                item = db.query(CartItem).filter(
                    CartItem.session_id == session_id,
                    CartItem.listing_id == listing_id,
                ).first()

                if item:
                    item.quantity += quantity
                else:
                    item = CartItem(
                        session_id=session_id,
                        user_id=user_id,
                        listing_id=listing_id,
                        quantity=quantity,
                    )
                    db.add(item)
                db.commit()
                return self.get_cart(session_id, user_id=user_id, db=db)
            except Exception as e:
                logger.warning(f"Database cart insertion failed: {e}")

        # In-memory fallback
        if session_id not in self._cart_storage:
            self._cart_storage[session_id] = []

        matched_listing = None
        matched_product = None
        for p in self.get_products(db=db):
            for l in p.listings:
                if l.id == listing_id:
                    matched_listing = l
                    matched_product = p
                    break
        if not matched_listing:
            raise ValueError(f"Listing ID {listing_id} not found.")

        existing = next((i for i in self._cart_storage[session_id] if i["listing_id"] == listing_id), None)
        if existing:
            existing["quantity"] += quantity
            existing["subtotal"] = round(existing["quantity"] * existing["unit_price"], 2)
        else:
            self._cart_storage[session_id].append({
                "id": len(self._cart_storage[session_id]) + 1,
                "listing_id": listing_id,
                "product_name": matched_product.name,
                "brand": matched_product.brand,
                "seller_name": matched_listing.seller.name,
                "unit_price": matched_listing.price,
                "unit": matched_listing.unit,
                "quantity": quantity,
                "subtotal": round(matched_listing.price * quantity, 2),
            })
        return self.get_cart(session_id, db=db)

    def get_cart(self, session_id: str, user_id: Optional[int] = None, db: Optional[Session] = None) -> CartResponse:
        if db is not None:
            try:
                from app.db.models.cart import CartItem
                items_db = db.query(CartItem).filter(CartItem.session_id == session_id).all()
                cart_items = []
                for item in items_db:
                    listing = item.listing
                    prod = listing.product
                    subtotal = round(float(listing.selling_price) * item.quantity, 2)
                    cart_items.append(
                        CartItemResponse(
                            id=item.id,
                            listing_id=listing.id,
                            product_name=prod.commercial_name,
                            brand=prod.brand_name,
                            seller_name=listing.seller.business_name,
                            unit_price=float(listing.selling_price),
                            unit=prod.package_size,
                            quantity=item.quantity,
                            subtotal=subtotal,
                        )
                    )
                total = round(sum(i.subtotal for i in cart_items), 2)
                return CartResponse(items=cart_items, total_amount=total, item_count=sum(i.quantity for i in cart_items))
            except Exception as e:
                logger.warning(f"Database cart retrieval failed: {e}")

        # In-memory fallback
        items_raw = self._cart_storage.get(session_id, [])
        items = [CartItemResponse(**i) for i in items_raw]
        total = round(sum(i.subtotal for i in items), 2)
        return CartResponse(items=items, total_amount=total, item_count=sum(i.quantity for i in items))

    def remove_from_cart(self, session_id: str, listing_id: int, user_id: Optional[int] = None, db: Optional[Session] = None) -> CartResponse:
        if db is not None:
            try:
                from app.db.models.cart import CartItem
                db.query(CartItem).filter(
                    CartItem.session_id == session_id,
                    CartItem.listing_id == listing_id,
                ).delete()
                db.commit()
                return self.get_cart(session_id, user_id=user_id, db=db)
            except Exception as e:
                logger.warning(f"Database cart removal failed: {e}")

        if session_id in self._cart_storage:
            self._cart_storage[session_id] = [i for i in self._cart_storage[session_id] if i["listing_id"] != listing_id]
        return self.get_cart(session_id, db=db)

    def clear_cart(self, session_id: str, user_id: Optional[int] = None, db: Optional[Session] = None) -> CartResponse:
        if db is not None:
            try:
                from app.db.models.cart import CartItem
                db.query(CartItem).filter(CartItem.session_id == session_id).delete()
                db.commit()
                return self.get_cart(session_id, user_id=user_id, db=db)
            except Exception as e:
                logger.warning(f"Database cart clearing failed: {e}")

        self._cart_storage[session_id] = []
        return self.get_cart(session_id, db=db)

    def create_order(
        self,
        session_id: str,
        farmer_name: str,
        farmer_phone: str,
        delivery_address: str,
        notes: Optional[str] = None,
        user_id: Optional[int] = None,
        db: Optional[Session] = None,
    ) -> OrderResponse:
        cart = self.get_cart(session_id, user_id=user_id, db=db)
        if not cart.items:
            raise ValueError("Cannot place an order with an empty cart.")

        order_num = f"AGRI-ORD-{datetime.utcnow().strftime('%Y%m%d')}-{abs(hash(session_id + str(datetime.utcnow()))) % 10000:04d}"

        if db is not None:
            try:
                from app.db.models.order import Order as DBOrder, OrderItem as DBOrderItem
                from app.db.models.cart import CartItem

                new_order = DBOrder(
                    order_number=order_num,
                    user_id=user_id,
                    farmer_name=farmer_name,
                    farmer_phone=farmer_phone,
                    delivery_address=delivery_address,
                    city="Delivery Area",
                    pincode="411037",
                    total_amount=cart.total_amount,
                    status="PENDING_SELLER_CONFIRMATION",
                )
                db.add(new_order)
                db.flush()

                order_items_resp = []
                for item in cart.items:
                    db_item = DBOrderItem(
                        order_id=new_order.id,
                        listing_id=item.listing_id,
                        product_name=item.product_name,
                        seller_name=item.seller_name,
                        unit_price=item.unit_price,
                        quantity=item.quantity,
                        subtotal=item.subtotal,
                    )
                    db.add(db_item)
                    order_items_resp.append(
                        OrderItemResponse(
                            id=item.id,
                            product_name=item.product_name,
                            seller_name=item.seller_name,
                            unit_price=item.unit_price,
                            quantity=item.quantity,
                            subtotal=item.subtotal,
                        )
                    )

                # Clear cart
                db.query(CartItem).filter(CartItem.session_id == session_id).delete()
                db.commit()

                return OrderResponse(
                    id=new_order.id,
                    order_number=order_num,
                    farmer_name=farmer_name,
                    farmer_phone=farmer_phone,
                    delivery_address=delivery_address,
                    status="PENDING_SELLER_CONFIRMATION",
                    total_amount=cart.total_amount,
                    created_at=datetime.utcnow(),
                    items=order_items_resp,
                )
            except Exception as e:
                logger.warning(f"Database order placement failed: {e}")

        # In-memory fallback
        order_items = [
            OrderItemResponse(
                id=idx + 1,
                product_name=item.product_name,
                seller_name=item.seller_name,
                unit_price=item.unit_price,
                quantity=item.quantity,
                subtotal=item.subtotal,
            )
            for idx, item in enumerate(cart.items)
        ]

        order = OrderResponse(
            id=len(self._order_storage) + 1,
            order_number=order_num,
            farmer_name=farmer_name,
            farmer_phone=farmer_phone,
            delivery_address=delivery_address,
            status="PENDING_SELLER_CONFIRMATION",
            total_amount=cart.total_amount,
            created_at=datetime.utcnow(),
            items=order_items,
        )
        self._order_storage[order_num] = order
        self._cart_storage[session_id] = []
        return order

    def get_order(self, order_number: str, db: Optional[Session] = None) -> Optional[OrderResponse]:
        if db is not None:
            try:
                from app.db.models.order import Order as DBOrder
                order = db.query(DBOrder).filter(DBOrder.order_number == order_number).first()
                if order:
                    items = [
                        OrderItemResponse(
                            id=item.id,
                            product_name=item.product_name,
                            seller_name=item.seller_name,
                            unit_price=float(item.unit_price),
                            quantity=item.quantity,
                            subtotal=float(item.subtotal),
                        )
                        for item in order.items
                    ]
                    return OrderResponse(
                        id=order.id,
                        order_number=order.order_number,
                        farmer_name=order.farmer_name,
                        farmer_phone=order.farmer_phone,
                        delivery_address=order.delivery_address,
                        status=order.status,
                        total_amount=float(order.total_amount),
                        created_at=order.created_at,
                        items=items,
                    )
            except Exception as e:
                logger.warning(f"Database order lookup failed: {e}")

        return self._order_storage.get(order_number)


marketplace_service = MarketplaceService()
