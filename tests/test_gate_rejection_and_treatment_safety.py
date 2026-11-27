import pytest
import sys
from pathlib import Path

# Ensure backend on sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.services.image_gate import image_gate_service
from app.ml.multihead_classifier import multihead_classifier
from app.services.diagnosis_service import diagnosis_service
from app.schemas.treatment_plan import TreatmentPlanRequest
from fastapi import HTTPException
import asyncio


def test_person_photo_rejected_by_stage0_gate():
    """Verify that a photo with a human face is rejected immediately by the local gate."""
    person_path = Path("scratch/cropped_person.jpg")
    if not person_path.exists():
        pytest.skip("Test fixture scratch/cropped_person.jpg not present")

    b = person_path.read_bytes()
    gate_eval = image_gate_service.evaluate_image(b)

    assert not gate_eval["is_acceptable"], "Person photo must NOT be acceptable"
    assert gate_eval["is_person"] is True, "Must be flagged as a person"
    assert gate_eval["decision"] == "reject", "Decision must be reject"
    assert gate_eval["reason"] == "person_photo", "Reason must be person_photo"


def test_person_photo_pipeline_returns_clean_rejection():
    """Verify diagnosis_service returns clean rejection with zero disease detection for a person."""
    person_path = Path("scratch/cropped_person.jpg")
    if not person_path.exists():
        pytest.skip("Test fixture scratch/cropped_person.jpg not present")
    b = person_path.read_bytes()

    resp = diagnosis_service.process_image(b)

    assert resp.success is False
    assert resp.decision == "reject"
    assert resp.rejection_reason == "person_photo"
    assert resp.is_person is True
    assert resp.detection.crop_name == "Not a Plant Photo"
    assert resp.detection.disease_name == "Photo Not Accepted"
    assert resp.detection.confidence == 0.0
    assert resp.needs_expert is False
    assert resp.needs_expert_review is False
    assert "person or face" in resp.direct_answer.lower()


def test_synthetic_green_and_non_plant_rejected():
    """Verify dyed green surfaces (t-shirt) and animals (cat) are rejected."""
    tshirt_path = Path("scratch/gate_probes/10_green_tshirt.jpg")
    cat_path = Path("scratch/gate_probes/04_cat.jpg")

    if tshirt_path.exists():
        resp_tshirt = diagnosis_service.process_image(tshirt_path.read_bytes())
        assert resp_tshirt.decision == "reject"
        assert resp_tshirt.rejection_reason == "not_a_plant"

    if cat_path.exists():
        resp_cat = diagnosis_service.process_image(cat_path.read_bytes())
        assert resp_cat.decision == "reject"
        assert resp_cat.detection.crop_name == "Not a Plant Photo"


def test_legitimate_leaf_accepted_by_gate():
    """Verify a legitimate field leaf held in a hand is accepted by Stage 0."""
    leaf_path = Path("scratch/gate_probes/12_leaf_held_in_hand.jpg")
    if not leaf_path.exists():
        leaf_path = Path("backend/tests/sample_leaf.jpg")

    b = leaf_path.read_bytes()
    gate_eval = image_gate_service.evaluate_image(b)

    assert gate_eval["is_acceptable"] is True, "Legitimate leaf must be accepted"
    assert gate_eval["is_person"] is False, "Leaf held in hand must NOT be flagged as a person"
    assert gate_eval["decision"] == "accept"


def test_treatment_endpoint_safety_rejects_non_plant():
    """Verify /treatment/plan strictly refuses to generate plans for non-plant/rejected photos."""
    from app.api.routes.treatment import generate_treatment_plan

    bad_request = TreatmentPlanRequest(
        crop_name="Not a Plant Photo",
        disease_name="Photo Not Accepted",
        confidence=0.0,
        severity_level="None",
        is_severity_simulated=True,
        farmer_preference="Chemical",
    )

    with pytest.raises(HTTPException) as exc_info:
        loop = asyncio.new_event_loop()
        try:
            loop.run_until_complete(generate_treatment_plan(bad_request))
        finally:
            loop.close()

    assert exc_info.value.status_code == 400
    assert "cannot be generated for non-plant" in exc_info.value.detail.lower()
