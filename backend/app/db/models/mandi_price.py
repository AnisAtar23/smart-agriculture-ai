from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime, UniqueConstraint, Index, func
from app.db.base import Base


class MandiPrice(Base):
    """
    Local persistent table storing APMC Mandi daily commodity prices.
    Synchronized from Agmarknet (data.gov.in resource 9ef84268-d588-465a-a308-a864a43d0070).
    """
    __tablename__ = "mandi_price"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    state = Column(String(100), nullable=False, index=True)
    district = Column(String(100), nullable=False, index=True)
    market = Column(String(150), nullable=False, index=True)
    commodity = Column(String(100), nullable=False, index=True)
    variety = Column(String(100), nullable=False, default="Other")
    grade = Column(String(50), nullable=False, default="FAQ")
    arrival_date = Column(String(10), nullable=False, index=True)  # Format: YYYY-MM-DD
    min_price = Column(Float, nullable=True)
    max_price = Column(Float, nullable=True)
    modal_price = Column(Float, nullable=True)
    unit = Column(String(50), nullable=False, default="Rs/Quintal")
    source = Column(String(100), nullable=False, default="data.gov.in")
    is_anomaly = Column(Boolean, nullable=False, default=False)
    anomaly_reason = Column(String(255), nullable=True)
    fetched_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)

    __table_args__ = (
        UniqueConstraint(
            "state", "district", "market", "commodity", "variety", "grade", "arrival_date",
            name="uq_mandi_price_record"
        ),
        Index("ix_mandi_state_commodity", "state", "commodity"),
        Index("ix_mandi_commodity_date", "commodity", "arrival_date"),
        Index("ix_mandi_market_commodity", "market", "commodity"),
    )

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "state": self.state,
            "district": self.district,
            "market": self.market,
            "commodity": self.commodity,
            "variety": self.variety,
            "grade": self.grade,
            "arrival_date": self.arrival_date,
            "min_price": self.min_price,
            "max_price": self.max_price,
            "modal_price": self.modal_price,
            "unit": self.unit,
            "source": self.source,
            "is_anomaly": self.is_anomaly,
            "anomaly_reason": self.anomaly_reason,
            "fetched_at": self.fetched_at.isoformat() if self.fetched_at else None,
        }

