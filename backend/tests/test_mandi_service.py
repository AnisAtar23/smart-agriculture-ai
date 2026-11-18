import os
import sys

# Ensure backend root is in sys.path
backend_path = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.db.base import Base
from app.db.models.mandi_price import MandiPrice
from app.db.session import get_db
from app.api.routes.mandi import router as mandi_router
from app.services.mandi_sync_service import (
    normalize_record,
    upsert_mandi_records,
    _parse_arrival_date,
    _parse_price,
)

# In-memory SQLite engine with StaticPool for fast, isolated testing
SQLALCHEMY_TEST_URL = "sqlite:///:memory:"
engine = create_engine(
    SQLALCHEMY_TEST_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

app = FastAPI()
app.include_router(mandi_router, prefix="/api/v1")


@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client(db_session):
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


class TestMandiNormalization:
    """Test Mandi record normalization, edge cases, and anomaly handling."""

    def test_parse_arrival_date_formats(self):
        assert _parse_arrival_date("06/11/2026") == "2026-11-06"
        assert _parse_arrival_date("06-11-2026") == "2026-11-06"
        assert _parse_arrival_date("2026-11-06") == "2026-11-06"
        assert _parse_arrival_date("06/11/2026 10:30:00") == "2026-11-06"
        assert _parse_arrival_date("invalid-date") is None
        assert _parse_arrival_date("") is None
        assert _parse_arrival_date(None) is None

    def test_parse_price_edge_cases(self):
        assert _parse_price(1800) == 1800.0
        assert _parse_price("2400.50") == 2400.50
        assert _parse_price("3,200") == 3200.0
        assert _parse_price("NR") is None
        assert _parse_price("N.R.") is None
        assert _parse_price("NA") is None
        assert _parse_price("-") is None
        assert _parse_price("") is None
        assert _parse_price(None) is None

    def test_normalize_valid_record_standard_spelling(self):
        raw = {
            "state": "Maharashtra",
            "district": "Nashik",
            "market": "Pimpalgaon Baswant APMC",
            "commodity": "Tomato",
            "variety": "Hybrid",
            "grade": "FAQ",
            "arrival_date": "06/11/2026",
            "min_price": 1800,
            "max_price": 3200,
            "modal_price": 2600,
            "unit": "Rs/Quintal",
        }
        norm, err = normalize_record(raw)
        assert err is None
        assert norm is not None
        assert norm["state"] == "Maharashtra"
        assert norm["district"] == "Nashik"
        assert norm["commodity"] == "Tomato"
        assert norm["arrival_date"] == "2026-11-06"
        assert norm["min_price"] == 1800.0
        assert norm["max_price"] == 3200.0
        assert norm["modal_price"] == 2600.0
        assert norm["is_anomaly"] is False
        assert norm["anomaly_reason"] is None

    def test_normalize_alternative_spellings_min_x0020_price(self):
        raw = {
            "State": "maharashtra",
            "District": "pune",
            "Market": "Pune APMC (Gultekdi)",
            "Commodity": "potato",
            "Variety": "Jyoti",
            "Grade": "FAQ",
            "Arrival_Date": "06/11/2026",
            "Min_x0020_Price": "1600",
            "Max_x0020_Price": "2400",
            "Modal_x0020_Price": "2050",
        }
        norm, err = normalize_record(raw)
        assert err is None
        assert norm["state"] == "Maharashtra"
        assert norm["district"] == "Pune"
        assert norm["commodity"] == "Potato"
        assert norm["min_price"] == 1600.0
        assert norm["max_price"] == 2400.0
        assert norm["modal_price"] == 2050.0
        assert norm["is_anomaly"] is False

    def test_anomaly_min_greater_than_max(self):
        raw = {
            "state": "Maharashtra",
            "district": "Solapur",
            "market": "Solapur APMC",
            "commodity": "Pomegranate",
            "variety": "Bhagwa",
            "arrival_date": "06/11/2026",
            "min_price": 12000,
            "max_price": 6000,  # Min > Max
            "modal_price": 8000,
        }
        norm, err = normalize_record(raw)
        assert err is None
        assert norm["is_anomaly"] is True
        assert "min_price (12000.0) > max_price (6000.0)" in norm["anomaly_reason"]

    def test_anomaly_modal_outside_min_max_bounds(self):
        raw = {
            "state": "Maharashtra",
            "district": "Nagpur",
            "market": "Nagpur APMC",
            "commodity": "Orange",
            "variety": "Nagpur Mandarin",
            "arrival_date": "06/11/2026",
            "min_price": 3000,
            "max_price": 5000,
            "modal_price": 6500,  # Modal > Max
        }
        norm, err = normalize_record(raw)
        assert err is None
        assert norm["is_anomaly"] is True
        assert "modal_price (6500.0) > max_price (5000.0)" in norm["anomaly_reason"]

    def test_reject_missing_required_fields(self):
        norm, err = normalize_record({"state": "Maharashtra"})
        assert norm is None
        assert "market" in err or "commodity" in err

    def test_reject_all_nr_prices(self):
        raw = {
            "state": "Maharashtra",
            "district": "Pune",
            "market": "Pune APMC",
            "commodity": "Onion",
            "arrival_date": "06/11/2026",
            "min_price": "NR",
            "max_price": "NR",
            "modal_price": "NR",
        }
        norm, err = normalize_record(raw)
        assert norm is None
        assert "missing or NR" in err


class TestMandiUpsertAndIdempotency:
    """Test database upsert, unique constraints, and idempotency."""

    def test_idempotent_sync(self, db_session):
        records = [
            {
                "state": "Maharashtra",
                "district": "Nashik",
                "market": "Lasalgaon APMC",
                "commodity": "Onion",
                "variety": "Red",
                "grade": "FAQ",
                "arrival_date": "06/11/2026",
                "min_price": 1400,
                "max_price": 2750,
                "modal_price": 2200,
            },
            {
                "state": "Maharashtra",
                "district": "Pune",
                "market": "Pune APMC",
                "commodity": "Tomato",
                "variety": "Hybrid",
                "grade": "FAQ",
                "arrival_date": "06/11/2026",
                "min_price": 1800,
                "max_price": 3000,
                "modal_price": 2500,
            },
        ]

        # First run: 2 inserted
        stats1 = upsert_mandi_records(db_session, records)
        assert stats1["inserted"] == 2
        assert stats1["updated"] == 0
        assert db_session.query(MandiPrice).count() == 2

        # Second run: 0 inserted, 0 updated (idempotent!)
        stats2 = upsert_mandi_records(db_session, records)
        assert stats2["inserted"] == 0
        assert stats2["updated"] == 0
        assert db_session.query(MandiPrice).count() == 2

        # Third run with updated price: 1 updated
        records[0]["modal_price"] = 2300
        stats3 = upsert_mandi_records(db_session, records)
        assert stats3["inserted"] == 0
        assert stats3["updated"] == 1
        assert db_session.query(MandiPrice).count() == 2


class TestMandiEndpoints:
    """Test /api/v1/mandi endpoints."""

    def test_get_mandi_prices_and_filters(self, client, db_session):
        # Seed test records
        records = [
            {
                "state": "Maharashtra",
                "district": "Nashik",
                "market": "Lasalgaon APMC",
                "commodity": "Onion",
                "variety": "Red",
                "grade": "FAQ",
                "arrival_date": "06/11/2026",
                "min_price": 1400,
                "max_price": 2800,
                "modal_price": 2200,
            },
            {
                "state": "Maharashtra",
                "district": "Pune",
                "market": "Pune APMC",
                "commodity": "Tomato",
                "variety": "Hybrid",
                "grade": "FAQ",
                "arrival_date": "06/11/2026",
                "min_price": 1800,
                "max_price": 3200,
                "modal_price": 2600,
            },
            {
                "state": "Gujarat",
                "district": "Surat",
                "market": "Surat APMC",
                "commodity": "Banana",
                "variety": "Robusta",
                "grade": "FAQ",
                "arrival_date": "05/11/2026",
                "min_price": 1200,
                "max_price": 1900,
                "modal_price": 1600,
            },
            {
                "state": "Maharashtra",
                "district": "Latur",
                "market": "Latur APMC",
                "commodity": "Soyabean",
                "variety": "Yellow",
                "grade": "FAQ",
                "arrival_date": "06/11/2026",
                "min_price": 6500,
                "max_price": 7000,
                "modal_price": 6800,
            },
        ]
        upsert_mandi_records(db_session, records)

        # 1. GET /api/v1/mandi/prices with state filter
        res = client.get("/api/v1/mandi/prices?state=Maharashtra")
        assert res.status_code == 200
        data = res.json()
        assert data["total"] == 3
        assert len(data["items"]) == 3
        assert len(data["records"]) == 3
        assert all(item["state"] == "Maharashtra" for item in data["items"])

        # 2. GET /api/v1/mandi/prices with commodity filter
        res2 = client.get("/api/v1/mandi/prices?commodity=Tomato")
        assert res2.status_code == 200
        assert res2.json()["total"] == 1
        assert res2.json()["items"][0]["commodity"] == "Tomato"

        # 2b. GET /api/v1/mandi/prices with alias resolution (Soybean -> Soyabean)
        res_alias = client.get("/api/v1/mandi/prices?commodity=Soybean")
        assert res_alias.status_code == 200
        assert res_alias.json()["total"] == 1
        assert res_alias.json()["items"][0]["commodity"] == "Soyabean"
        assert len(res_alias.json()["records"]) == 1

        # 3. GET /api/v1/mandi/prices with text search
        res3 = client.get("/api/v1/mandi/prices?search=lasalgaon")
        assert res3.status_code == 200
        assert res3.json()["total"] == 1
        assert res3.json()["items"][0]["market"] == "Lasalgaon APMC"

        # 4. GET /api/v1/mandi/filters cascading
        res_filters = client.get("/api/v1/mandi/filters?state=Maharashtra")
        assert res_filters.status_code == 200
        fdata = res_filters.json()
        assert "Maharashtra" in fdata["states"]
        assert "Nashik" in fdata["districts"]
        assert "Pune" in fdata["districts"]
        assert "Onion" in fdata["commodities"]
        assert "Tomato" in fdata["commodities"]

        # 5. GET /api/v1/mandi/summary
        res_summary = client.get("/api/v1/mandi/summary")
        assert res_summary.status_code == 200
        sdata = res_summary.json()
        assert sdata["states_count"] == 2
        assert sdata["commodities_count"] == 4
        assert sdata["total_records"] == 4

        # 6. GET /api/v1/mandi/trend
        res_trend = client.get("/api/v1/mandi/trend?commodity=Onion")
        assert res_trend.status_code == 200
        tdata = res_trend.json()
        assert len(tdata["data_points"]) >= 1

        # 6b. GET /api/v1/mandi/trend with alias (Soybean -> Soyabean)
        res_trend_alias = client.get("/api/v1/mandi/trend?commodity=Soybean")
        assert res_trend_alias.status_code == 200
        assert len(res_trend_alias.json()["data_points"]) >= 1
        assert tdata["commodity"] == "Onion"
        assert tdata["history_available_since"] == "2026-11-06"
        assert len(tdata["data_points"]) >= 1
        assert tdata["data_points"][0]["avg_modal_price"] == 2200.0


def run_all_tests():
    import sys
    print("Running Mandi Test Suite...")
    norm_tests = TestMandiNormalization()
    norm_tests.test_parse_arrival_date_formats()
    print("  [PASS] test_parse_arrival_date_formats")
    norm_tests.test_parse_price_edge_cases()
    print("  [PASS] test_parse_price_edge_cases")
    norm_tests.test_normalize_valid_record_standard_spelling()
    print("  [PASS] test_normalize_valid_record_standard_spelling")
    norm_tests.test_normalize_alternative_spellings_min_x0020_price()
    print("  [PASS] test_normalize_alternative_spellings_min_x0020_price")
    norm_tests.test_anomaly_min_greater_than_max()
    print("  [PASS] test_anomaly_min_greater_than_max")
    norm_tests.test_anomaly_modal_outside_min_max_bounds()
    print("  [PASS] test_anomaly_modal_outside_min_max_bounds")
    norm_tests.test_reject_missing_required_fields()
    print("  [PASS] test_reject_missing_required_fields")
    norm_tests.test_reject_all_nr_prices()
    print("  [PASS] test_reject_all_nr_prices")

    # Idempotency
    upsert_tests = TestMandiUpsertAndIdempotency()
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        upsert_tests.test_idempotent_sync(session)
        print("  [PASS] test_idempotent_sync")
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)

    # Endpoints
    endpoint_tests = TestMandiEndpoints()
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    def override_get_db():
        try:
            yield session
        finally:
            pass
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            endpoint_tests.test_get_mandi_prices_and_filters(test_client, session)
            print("  [PASS] test_get_mandi_prices_and_filters")
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)
        app.dependency_overrides.clear()

    print("\nALL MANDI BACKEND TESTS PASSED SUCCESSFULLY! (10/10)")


if __name__ == "__main__":
    run_all_tests()
