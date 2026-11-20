import pytest
import sys
from pathlib import Path

# Ensure backend is on sys.path
backend_path = Path(__file__).resolve().parent.parent / "backend"
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from app.db.session import SessionLocal
from app.api.routes.mandi import get_mandi_prices, get_mandi_filters, COMMODITY_ALIASES


@pytest.fixture
def db():
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()


def test_case_1_soybean_alias_mapping(db):
    """
    Case 1: Spelling variant 'Soybean' vs DB 'Soyabean' at Latur APMC.
    Must return valid records via alias resolution.
    """
    res = get_mandi_prices(commodity="Soybean", market="Latur", db=db)
    assert res["total"] > 0, "Soybean query at Latur should return records via alias resolution"
    assert len(res["items"]) > 0
    first = res["items"][0]
    assert "soya" in first["commodity"].lower() or "soybean" in first["commodity"].lower()
    assert first["modal_price"] > 0


def test_case_2_corn_maize_alias_mapping(db):
    """
    Case 2: Common name 'Corn' vs DB 'Maize'.
    Must return records for Corn across Maharashtra APMCs.
    """
    res = get_mandi_prices(commodity="Corn", db=db)
    assert res["total"] > 0, "Querying for 'Corn' should return records mapped to Maize/Corn"
    assert len(res["items"]) > 0
    first = res["items"][0]
    assert any(c in first["commodity"].lower() for c in ["maize", "corn", "maka"])


def test_case_3_cascading_dropdown_filters(db):
    """
    Case 3: Selecting a commodity cascades the markets list to only APMCs that trade it,
    and selecting a market cascades the commodities to only those traded at that APMC.
    """
    # 1. Filter by commodity Onion
    onion_filters = get_mandi_filters(commodity="Onion", db=db)
    markets_trading_onion = onion_filters["markets"]
    assert len(markets_trading_onion) > 0
    assert any("lasalgaon" in m.lower() for m in markets_trading_onion), "Lasalgaon should be listed for Onion"

    # 2. Filter by market Lasalgaon
    lasalgaon_filters = get_mandi_filters(market="Lasalgaon", db=db)
    commodities_at_lasalgaon = lasalgaon_filters["commodities"]
    assert len(commodities_at_lasalgaon) > 0
    assert any("onion" in c.lower() for c in commodities_at_lasalgaon)


def test_case_4_date_fallback_when_date_has_no_arrivals(db):
    """
    Case 4: When a non-daily APMC or a requested date has no data,
    the system must fall back to the most recent arrival date for that pair
    rather than showing an empty 0-row screen.
    """
    # Use an arbitrary past date with 0 arrivals
    res = get_mandi_prices(market="Lasalgaon", commodity="Onion", date="2021-01-01", db=db)
    assert res["total"] > 0, "Should fall back to most recent arrival date instead of 0 records"
    assert res.get("fallback_notice") is not None, "Should provide an informative fallback banner"
    assert "Showing most recent" in res["fallback_notice"]
    assert len(res["items"]) > 0


def test_case_5_trailing_whitespace_and_case_insensitivity(db):
    """
    Case 5: Trailing whitespace and mixed case in user search (e.g. '  tOmAtO  ', '  pUnE  ').
    Must be trimmed and folded to match correctly.
    """
    res = get_mandi_prices(commodity="  tOmAtO  ", market="  pUnE  ", db=db)
    assert res["total"] > 0, "Query with whitespace and mixed casing must find Tomato at Pune"
    assert len(res["items"]) > 0
    first = res["items"][0]
    assert "tomato" in first["commodity"].lower()
    assert "pune" in first["market"].lower()
