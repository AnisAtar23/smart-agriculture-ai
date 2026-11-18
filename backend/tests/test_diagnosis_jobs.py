import os
import sys
import time
import pytest
from fastapi.testclient import TestClient

backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

# Ensure offline SQLite for test isolation
os.environ["DATABASE_URL"] = "sqlite:///./backend/tests/test_jobs.db"
os.environ["YOLO_VERBOSE"] = "False"

from unittest.mock import patch
from fastapi import FastAPI
from app.api.routes.diagnosis import router as diagnosis_router
from app.services.diagnosis_jobs_service import diagnosis_jobs_service, JOB_TTL_SECONDS, MAX_CONCURRENT_ACTIVE_JOBS

app = FastAPI()
app.include_router(diagnosis_router, prefix="/api/v1")
client = TestClient(app)
tests_dir = os.path.dirname(__file__)
leaf_path = os.path.join(tests_dir, "sample_leaf.jpg")
non_leaf_path = os.path.join(tests_dir, "sample_non_leaf.jpg")

# Disable external WAN calls during test so tests run instantly and deterministically offline
patcher_gemini = patch("app.services.diagnosis_service.gemini_vision_diagnose", return_value=None)
patcher_crop_health = patch("app.services.diagnosis_service.crop_health_service.is_configured", return_value=False)
patcher_plant_id = patch("app.services.diagnosis_service.plant_id_service.is_configured", return_value=False)
patcher_botanical = patch("app.services.diagnosis_service.botanical_api_service.identify_species", return_value=None)
patcher_perenual = patch("app.services.diagnosis_service.botanical_api_service.query_disease_treatment", return_value=None)
patcher_gemini.start()
patcher_crop_health.start()
patcher_plant_id.start()
patcher_botanical.start()
patcher_perenual.start()


def test_diagnosis_jobs_lifecycle_leaf():
    """Verify full job creation, polling through real stages, and completion."""
    print("\n--- Starting test_diagnosis_jobs_lifecycle_leaf ---", flush=True)
    with open(leaf_path, "rb") as f:
        response = client.post(
            "/api/v1/diagnosis/jobs",
            files={"file": ("sample_leaf.jpg", f, "image/jpeg")},
            data={"crop_name": "Potato"}
        )
    print(f"POST /jobs response status: {response.status_code}", flush=True)
    assert response.status_code == 202, f"Expected 202 Accepted, got {response.status_code}: {response.text}"
    job_data = response.json()
    print(f"Job created: {job_data['job_id']}, initial status: {job_data['status']}", flush=True)
    assert "job_id" in job_data
    assert job_data["status"] in ("pending", "processing")
    assert len(job_data["stages"]) == 5
    stage_ids = [s["id"] for s in job_data["stages"]]
    assert stage_ids == ["photo_quality", "crop_id", "disease_analysis", "weather_check", "treatment_advice"]

    job_id = job_data["job_id"]

    # Poll GET /jobs/{job_id} until completed (up to 20s)
    start_time = time.time()
    final_data = None
    poll_count = 0
    while time.time() - start_time < 20.0:
        poll_count += 1
        get_res = client.get(f"/api/v1/diagnosis/jobs/{job_id}")
        assert get_res.status_code == 200
        current = get_res.json()
        print(f"Poll #{poll_count} ({round(time.time() - start_time, 2)}s): status={current['status']}, stage={current['stage']}", flush=True)
        if current["status"] in ("completed", "failed"):
            final_data = current
            break
        time.sleep(0.5)

    assert final_data is not None, "Job timed out before reaching a terminal status"
    assert final_data["status"] == "completed", f"Job failed with: {final_data.get('error')}"
    assert final_data["result"] is not None
    assert final_data["result"]["crop_name"] in ("Potato", "Unidentified Crop")
    assert "photo_quality" in [s["id"] for s in final_data["stages"] if s["state"] == "done"]
    assert "treatment_advice" in [s["id"] for s in final_data["stages"] if s["state"] in ("done", "skipped")]


def test_diagnosis_jobs_cancel():
    """Verify job cancellation updates status and marks pending/active stages as skipped."""
    with open(leaf_path, "rb") as f:
        response = client.post(
            "/api/v1/diagnosis/jobs",
            files={"file": ("sample_leaf.jpg", f, "image/jpeg")}
        )
    assert response.status_code == 202
    job_id = response.json()["job_id"]

    # Cancel immediately
    cancel_res = client.post(f"/api/v1/diagnosis/jobs/{job_id}/cancel")
    assert cancel_res.status_code == 200
    cancel_data = cancel_res.json()
    assert cancel_data["status"] in ("cancelled", "completed")
    if cancel_data["status"] == "cancelled":
        skipped_or_done = [s["state"] in ("skipped", "done", "failed") for s in cancel_data["stages"]]
        assert all(skipped_or_done)


def test_diagnosis_jobs_not_found():
    """Verify 404 for nonexistent job ID."""
    res = client.get("/api/v1/diagnosis/jobs/nonexistent-uuid-1234")
    assert res.status_code == 404
    assert "not found" in res.json()["detail"].lower()


def test_diagnosis_jobs_concurrency_cap():
    """Verify server returns 429 when concurrent active jobs reach cap."""
    with diagnosis_jobs_service._lock:
        original_jobs = dict(diagnosis_jobs_service._jobs)
        # Synthesize active jobs up to cap
        for i in range(MAX_CONCURRENT_ACTIVE_JOBS):
            diagnosis_jobs_service._jobs[f"fake-active-job-{i}"] = {
                "job_id": f"fake-active-job-{i}",
                "status": "processing",
                "stage": "disease_analysis",
                "stages": diagnosis_jobs_service._build_initial_stages(),
                "result": None,
                "error": None,
                "created_at": time.time(),
                "updated_at": time.time(),
            }

    try:
        with open(leaf_path, "rb") as f:
            res = client.post(
                "/api/v1/diagnosis/jobs",
                files={"file": ("sample_leaf.jpg", f, "image/jpeg")}
            )
        assert res.status_code == 429
        assert "busy" in res.json()["detail"].lower()
    finally:
        with diagnosis_jobs_service._lock:
            diagnosis_jobs_service._jobs = original_jobs


def test_diagnosis_jobs_expiry_cleanup():
    """Verify expired jobs are cleaned up after TTL."""
    with diagnosis_jobs_service._lock:
        expired_id = "test-expired-job-id"
        diagnosis_jobs_service._jobs[expired_id] = {
            "job_id": expired_id,
            "status": "completed",
            "stage": "treatment_advice",
            "stages": diagnosis_jobs_service._build_initial_stages(),
            "result": None,
            "error": None,
            "created_at": time.time() - (JOB_TTL_SECONDS + 60),  # expired
            "updated_at": time.time() - (JOB_TTL_SECONDS + 60),
        }

    # Calling get_job triggers _cleanup_expired_jobs_locked
    res = client.get(f"/api/v1/diagnosis/jobs/{expired_id}")
    assert res.status_code == 404


def test_original_diagnosis_endpoint_backward_compatibility():
    """Verify existing synchronous POST /api/v1/diagnosis continues to work unmodified."""
    with open(leaf_path, "rb") as f:
        res = client.post(
            "/api/v1/diagnosis",
            files={"file": ("sample_leaf.jpg", f, "image/jpeg")},
            data={"crop_name": "Potato"}
        )
    assert res.status_code == 200
    data = res.json()
    assert "detection" in data
    assert "crop_name" in data
    assert data["success"] in (True, False)


if __name__ == "__main__":
    test_diagnosis_jobs_lifecycle_leaf()
    test_diagnosis_jobs_cancel()
    test_diagnosis_jobs_not_found()
    test_diagnosis_jobs_concurrency_cap()
    test_diagnosis_jobs_expiry_cleanup()
    test_original_diagnosis_endpoint_backward_compatibility()
    print("ALL TESTS PASSED SUCCESSFULLY!", flush=True)
