import time
import uuid
import logging
import threading
from typing import Dict, Any, Optional, List
from concurrent.futures import ThreadPoolExecutor
from fastapi import HTTPException, status

from app.schemas.diagnosis_job import DiagnosisJobResponse, StageItem, JobStatus, StageState
from app.schemas.diagnosis import DiagnosisResponse

logger = logging.getLogger("smart_agriculture.services.diagnosis_jobs")

MAX_CONCURRENT_ACTIVE_JOBS = 20
JOB_TTL_SECONDS = 600  # 10 minutes expiry


class JobCancelledException(Exception):
    """Raised when a diagnosis job has been cancelled by the user."""
    pass


class DiagnosisJobsService:
    """
    Manages asynchronous background diagnosis jobs with real stage progress tracking,
    thread-safe concurrent capacity limits, cancellation, and job TTL expiry.
    """

    def __init__(self, max_workers: int = 4):
        self._jobs: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()
        self.executor = ThreadPoolExecutor(max_workers=max_workers, thread_name_prefix="diagnosis_job_")

    def _cleanup_expired_jobs_locked(self, now: float):
        expired_ids = [
            jid for jid, j in self._jobs.items()
            if now - j["created_at"] > JOB_TTL_SECONDS
        ]
        for jid in expired_ids:
            del self._jobs[jid]
        if expired_ids:
            logger.info(f"Cleaned up {len(expired_ids)} expired diagnosis jobs.")

    def _get_active_jobs_count_locked(self) -> int:
        return sum(1 for j in self._jobs.values() if j["status"] in ("pending", "processing"))

    def _build_initial_stages(self) -> List[Dict[str, Any]]:
        return [
            {"id": "photo_quality", "state": "pending", "label": "Photo quality check", "details": None},
            {"id": "crop_id", "state": "pending", "label": "Crop identification", "details": None},
            {"id": "disease_analysis", "state": "pending", "label": "Disease analysis", "details": None},
            {"id": "weather_check", "state": "pending", "label": "Local weather check", "details": None},
            {"id": "treatment_advice", "state": "pending", "label": "Treatment advice", "details": None},
        ]

    def create_job(
        self,
        image_bytes: bytes,
        crop_name: Optional[str] = None,
        mock_scenario: Optional[str] = None,
    ) -> DiagnosisJobResponse:
        now = time.time()
        with self._lock:
            self._cleanup_expired_jobs_locked(now)

            active_count = self._get_active_jobs_count_locked()
            if active_count >= MAX_CONCURRENT_ACTIVE_JOBS:
                logger.warning(f"Active diagnosis jobs ({active_count}) exceeded cap ({MAX_CONCURRENT_ACTIVE_JOBS}).")
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail="Server is busy processing concurrent diagnosis requests. Please retry in a few seconds.",
                )

            job_id = str(uuid.uuid4())
            cancel_event = threading.Event()
            job_data = {
                "job_id": job_id,
                "status": "pending",
                "stage": "photo_quality",
                "stages": self._build_initial_stages(),
                "result": None,
                "error": None,
                "created_at": now,
                "updated_at": now,
                "cancel_event": cancel_event,
            }
            self._jobs[job_id] = job_data

        # Submit blocking work off the event loop
        self.executor.submit(
            self._execute_job,
            job_id=job_id,
            image_bytes=image_bytes,
            crop_name=crop_name,
            mock_scenario=mock_scenario,
            cancel_event=cancel_event,
        )

        return self._format_response(job_data)

    def get_job(self, job_id: str) -> Optional[DiagnosisJobResponse]:
        now = time.time()
        with self._lock:
            self._cleanup_expired_jobs_locked(now)
            job_data = self._jobs.get(job_id)
            if not job_data:
                return None
            return self._format_response(job_data)

    def cancel_job(self, job_id: str) -> Optional[DiagnosisJobResponse]:
        now = time.time()
        with self._lock:
            job_data = self._jobs.get(job_id)
            if not job_data:
                return None

            if job_data["status"] not in ("completed", "failed"):
                job_data["status"] = "cancelled"
                job_data["updated_at"] = now
                job_data["cancel_event"].set()

                # Mark remaining active or pending stages as skipped
                for st in job_data["stages"]:
                    if st["state"] in ("pending", "active"):
                        st["state"] = "skipped"
                        st["details"] = "Cancelled by user"

            return self._format_response(job_data)

    def _update_stage(
        self,
        job_id: str,
        stage_id: str,
        state: StageState,
        details: Optional[str] = None,
    ):
        with self._lock:
            job_data = self._jobs.get(job_id)
            if not job_data or job_data["status"] == "cancelled":
                return

            if job_data["status"] == "pending" and state == "active":
                job_data["status"] = "processing"

            job_data["stage"] = stage_id
            job_data["updated_at"] = time.time()

            for st in job_data["stages"]:
                if st["id"] == stage_id:
                    st["state"] = state
                    if details is not None:
                        st["details"] = details
                    break

    def _execute_job(
        self,
        job_id: str,
        image_bytes: bytes,
        crop_name: Optional[str],
        mock_scenario: Optional[str],
        cancel_event: threading.Event,
    ):
        from app.services.diagnosis_service import diagnosis_service

        def stage_callback(stage_id: str, state: str, details: Optional[str] = None):
            self._update_stage(job_id, stage_id, state, details)

        def cancel_check() -> bool:
            return cancel_event.is_set()

        try:
            if cancel_event.is_set():
                raise JobCancelledException("Job was cancelled before execution began.")

            # Process image through real diagnostic pipeline with stage notifications
            response = diagnosis_service.process_image(
                image_bytes=image_bytes,
                mock_scenario=mock_scenario,
                crop_name=crop_name,
                stage_callback=stage_callback,
                cancel_check=cancel_check,
            )

            with self._lock:
                job_data = self._jobs.get(job_id)
                if job_data and job_data["status"] != "cancelled":
                    job_data["status"] = "completed"
                    job_data["result"] = response
                    job_data["updated_at"] = time.time()

        except JobCancelledException:
            logger.info(f"Diagnosis job {job_id} cancelled successfully.")
            with self._lock:
                job_data = self._jobs.get(job_id)
                if job_data:
                    job_data["status"] = "cancelled"
                    job_data["updated_at"] = time.time()

        except Exception as e:
            logger.error(f"Diagnosis job {job_id} failed with internal error: {e}", exc_info=True)
            with self._lock:
                job_data = self._jobs.get(job_id)
                if job_data and job_data["status"] != "cancelled":
                    job_data["status"] = "failed"
                    # Safe, sanitized error message - never leak file paths or stack traces
                    job_data["error"] = (
                        "Diagnosis analysis could not be completed. "
                        "Please verify the photo is clear and retry, or submit for specialist consultation."
                    )
                    job_data["updated_at"] = time.time()
                    for st in job_data["stages"]:
                        if st["state"] == "active":
                            st["state"] = "failed"
                        elif st["state"] == "pending":
                            st["state"] = "skipped"

    def _format_response(self, job_data: Dict[str, Any]) -> DiagnosisJobResponse:
        now = time.time()
        elapsed = round(now - job_data["created_at"], 2)
        stages = [StageItem(**st) for st in job_data["stages"]]
        return DiagnosisJobResponse(
            job_id=job_data["job_id"],
            status=job_data["status"],
            stage=job_data["stage"],
            stages=stages,
            result=job_data.get("result"),
            error=job_data.get("error"),
            created_at=job_data["created_at"],
            updated_at=job_data["updated_at"],
            elapsed_seconds=elapsed,
        )


diagnosis_jobs_service = DiagnosisJobsService()

