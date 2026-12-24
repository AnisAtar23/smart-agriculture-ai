import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.api.routes.treatment_review import router as treatment_review_router
from app.db.session import SessionLocal
from app.db.models.treatment_knowledge import ManagementItem, Problem, Source
from app.db.models.knowledge import Crop


@pytest.fixture
def client():
    app = FastAPI()
    app.include_router(treatment_review_router, prefix="/api/v1")
    return TestClient(app)


@pytest.fixture
def test_item():
    db = SessionLocal()
    # Find any management item
    item = db.query(ManagementItem).first()
    item_id = item.id if item else None
    db.close()
    return item_id


def test_list_review_queue(client):
    res = client.get("/api/v1/treatment-review/queue?limit=10")
    assert res.status_code == 200
    data = res.json()
    assert "total" in data
    assert "items" in data
    assert len(data["items"]) <= 10


def test_approve_item(client, test_item):
    if not test_item:
        pytest.skip("No management items in DB to test approval")

    res = client.post(
        f"/api/v1/treatment-review/{test_item}/approve",
        json={"reviewer_name": "Dr. V. K. Patil (Agronomist)", "notes": "Verified against MPKV package"}
    )
    assert res.status_code == 200
    data = res.json()
    assert data["review_status"] == "approved"
    assert data["evidence_tier"] == "A"
    assert data["reviewed_by"] == "Dr. V. K. Patil (Agronomist)"
    assert data["valid_until"] is not None


def test_edit_item_quote_constraint(client, test_item):
    if not test_item:
        pytest.skip("No management items in DB to test editing")

    # Try setting a quote with > 25 words - must fail with 400
    long_quote = "word " * 26
    res = client.post(
        f"/api/v1/treatment-review/{test_item}/edit",
        json={
            "reviewer_name": "Dr. Patil",
            "text": "Valid advice text here.",
            "quote": long_quote.strip(),
            "page": 12
        }
    )
    assert res.status_code == 400
    assert "exceeds maximum allowed 25 words" in res.json()["detail"]


def test_edit_item_valid(client, test_item):
    if not test_item:
        pytest.skip("No management items in DB to test editing")

    valid_quote = "Spray NSKE 5% at early vegetative stage."
    res = client.post(
        f"/api/v1/treatment-review/{test_item}/edit",
        json={
            "reviewer_name": "Dr. Patil",
            "text": "Apply 5% Neem Seed Kernel Extract during early vegetative phase.",
            "quote": valid_quote,
            "page": 15
        }
    )
    assert res.status_code == 200
    data = res.json()
    assert data["review_status"] == "approved"
    assert data["evidence_tier"] == "A"
    assert data["quote"] == valid_quote


def test_export_csv(client):
    res = client.get("/api/v1/treatment-review/export-csv?status_filter=all")
    assert res.status_code == 200
    assert res.headers["content-type"] == "text/csv; charset=utf-8"
    assert "Crop,Problem,Category" in res.text


def test_expiry_report(client):
    res = client.get("/api/v1/treatment-review/expiry-report?days_threshold=60")
    assert res.status_code == 200
    data = res.json()
    assert "summary" in data
    assert "recheck_due_flag" in data["summary"]
