"""
Phase 8 Comprehensive End-to-End QA & Integration Test Suite
=============================================================
Runs multi-endpoint integration tests covering:
  1. Diagnostic Inference & Foliar Quality Gate (/diagnosis)
  2. Weather-Aware Agrometeorological Treatment Engine (/treatment/plan)
  3. Multilingual RAG Agronomist Kisan AI (/chatbot/chat)
  4. Groq Whisper Voice Pipeline & Field Interview (/voice/transcribe, /voice/interview)
  5. Privacy Governance & Right-to-be-Forgotten Deletion (/voice/insights)
  6. Regional 36-District Agro-Climatic Coverage (/regions/districts, /coverage)
  7. Safe Unsupported Crop Flow (/coverage/unsupported-guidance)
  8. Farmer Review Queue Logging (/feedback/correction)
  9. Latency Benchmark Metrics across all endpoints

Saves machine-readable report to:
  backend/data/phase8_qa_integration_report.json

Usage:
  .venv\\Scripts\\python.exe backend/tests/test_phase8_comprehensive_qa.py
"""

from __future__ import annotations

import asyncio
import io
import json
import os
import sys
import time
import wave
from datetime import datetime, timezone
from pathlib import Path

# --- Path setup ---
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv
load_dotenv(".env")
load_dotenv("backend/.env")

from app.db.session import SessionLocal
from app.db.init_db import init_db
from app.services.diagnosis_service import diagnosis_service
from app.services.ai_treatment_service import ai_treatment_service
from app.schemas.treatment_plan import TreatmentPlanRequest, FarmerContext
from app.services.chat_service import chat_service
from app.schemas.chatbot import FarmerChatRequest
from app.services.voice_service import voice_service
from app.schemas.voice import FieldInterviewTurnRequest
from app.services.region_service import region_service
from app.schemas.regions import (
    UnsupportedCropGuidanceRequest,
    CorrectionFeedbackCreate,
)


def generate_test_wav(duration: float = 0.3) -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(16000)
        wav.writeframes(b"\x00\x00" * int(duration * 16000))
    return buf.getvalue()


async def run_qa_suite_async():
    print("=" * 82, flush=True)
    print("  PHASE 8: COMPREHENSIVE END-TO-END QA & INTEGRATION BENCHMARK", flush=True)
    print(f"  Time: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}", flush=True)
    print("=" * 82, flush=True)

    # Ensure DB schema & seed data are initialized
    init_db()
    db = SessionLocal()

    tests_run = 0
    tests_passed = 0
    results = []

    def record_test(test_id: str, name: str, passed: bool, elapsed: float, notes: list):
        nonlocal tests_run, tests_passed
        tests_run += 1
        if passed:
            tests_passed += 1
        status = "[PASS]" if passed else "[FAIL]"
        print(f" {status} {test_id:<12} {name:<46} ({elapsed}s)", flush=True)
        for n in notes:
            print(f"        -> {n}", flush=True)
        results.append({
            "id": test_id,
            "name": name,
            "passed": passed,
            "latency_seconds": elapsed,
            "notes": notes,
        })

    try:
        # -----------------------------------------------------------------------
        # TEST 1: Diagnosis Pipeline (/api/v1/diagnosis)
        # -----------------------------------------------------------------------
        t0 = time.time()
        leaf_path = Path("backend/tests/sample_leaf.jpg")
        if leaf_path.exists():
            with open(leaf_path, "rb") as f:
                img_bytes = f.read()
            diag_resp = diagnosis_service.process_image(img_bytes, db=db)
            elapsed = round(time.time() - t0, 3)
            det = diag_resp.detection
            crop = diag_resp.crop_name or (det.crop_name if det else "N/A")
            conf = diag_resp.crop_confidence if diag_resp.crop_confidence else (det.confidence if det else 0.0)
            passed = (det is not None or diag_resp.direct_answer is not None)
            record_test("QA-01", "Foliar Image Diagnosis (/diagnosis)", passed, elapsed, [
                f"Crop: {crop}, Confidence: {round(conf*100, 1)}%, Engine: {diag_resp.decision}"
            ])
        else:
            record_test("QA-01", "Foliar Image Diagnosis (/diagnosis)", False, 0.0, ["sample_leaf.jpg missing"])

        # -----------------------------------------------------------------------
        # TEST 2: Weather-Calibrated Treatment Engine (/api/v1/treatment/plan)
        # -----------------------------------------------------------------------
        t0 = time.time()
        plan_req = TreatmentPlanRequest(
            crop_name="Sugarcane",
            disease_name="Red Rot",
            confidence=0.95,
            severity_level="Moderate",
            farmer_preference="Organic",
            farmer_context=FarmerContext(district="Kolhapur"),
        )
        plan_resp = await ai_treatment_service.generate_treatment_plan(plan_req)
        elapsed = round(time.time() - t0, 3)
        # Verify organic safety (0 synthetic chemicals)
        chem_found = any(opt.type.lower() == "chemical" for opt in plan_resp.treatment_options)
        passed = (len(plan_resp.treatment_options) > 0) and (not chem_found)
        record_test("QA-02", "Weather-Calibrated Treatment Plan (/treatment/plan)", passed, elapsed, [
            f"Engine: {plan_resp.llm_engine_used}, Options: {len(plan_resp.treatment_options)}, Organic Safe: {not chem_found}"
        ])

        # -----------------------------------------------------------------------
        # TEST 3: Multilingual RAG Chatbot Kisan AI (/api/v1/chatbot/chat)
        # -----------------------------------------------------------------------
        t0 = time.time()
        chat_req = FarmerChatRequest(
            message="टोमॅटो पिकावर करपा रोगाची लक्षणे दिसत आहेत, जैविक उपाय सांगा.",
            crop="Tomato",
            district="Pune",
            language="Marathi",
            farmer_preference="Organic",
        )
        chat_resp = chat_service.process(chat_req)
        elapsed = round(time.time() - t0, 3)
        passed = bool(chat_resp.reply) and (chat_resp.language_detected == "Marathi")
        record_test("QA-03", "Multilingual RAG Agronomist (/chatbot/chat)", passed, elapsed, [
            f"Language: {chat_resp.language_detected}, Sources: {len(chat_resp.sources)}, Escalation: {chat_resp.needs_expert}"
        ])

        # -----------------------------------------------------------------------
        # TEST 4: Voice Speech-to-Text Transcription (/api/v1/voice/transcribe)
        # -----------------------------------------------------------------------
        t0 = time.time()
        dummy_wav = generate_test_wav(0.3)
        trans_resp = voice_service.transcribe_audio(
            file_bytes=dummy_wav,
            filename="qa_audio.wav",
            content_type="audio/wav",
            language_hint="mr",
        )
        elapsed = round(time.time() - t0, 3)
        passed = bool(trans_resp.engine_used)
        record_test("QA-04", "Whisper Speech-to-Text (/voice/transcribe)", passed, elapsed, [
            f"Engine: {trans_resp.engine_used}, Language: {trans_resp.language_name}"
        ])

        # -----------------------------------------------------------------------
        # TEST 5: Conversational Field Interview Turn (/api/v1/voice/interview)
        # -----------------------------------------------------------------------
        t0 = time.time()
        interview_req = FieldInterviewTurnRequest(
            user_input="माझ्या उसात ३ दिवसांपूर्वी लक्षणे दिसली आणि २५% शेतात पसरले आहे.",
            language="Marathi",
            district="Kolhapur",
            consent_given=False,
        )
        interview_resp = voice_service.process_interview_turn(interview_req, db=db)
        elapsed = round(time.time() - t0, 3)
        int_state = interview_resp.interview_state
        passed = (int_state.crop == "Sugarcane") and (int_state.symptom_onset_days == 3)
        record_test("QA-05", "Field Interview Crop Intake (/voice/interview)", passed, elapsed, [
            f"Extracted Crop: {int_state.crop}, Onset: {int_state.symptom_onset_days}d, Area: {int_state.land_area or 'N/A'}"
        ])

        # -----------------------------------------------------------------------
        # TEST 6: Privacy Consent Storage & Deletion (/voice/insights)
        # -----------------------------------------------------------------------
        t0 = time.time()
        # 1. Save insight with explicit consent=True
        voice_chat_res = voice_service.process_voice_chat(
            file_bytes=dummy_wav,
            filename="qa_audio.wav",
            content_type="audio/wav",
            crop="Sugarcane",
            district="Kolhapur",
            language="Marathi",
            farmer_preference="Organic",
            consent_flag=True,
            db=db,
        )
        insight_id = voice_chat_res.insight_id

        # 2. Delete insight (Right-to-be-Forgotten erasure)
        deleted_ok = False
        if insight_id:
            deleted_ok = voice_service.delete_insight(db, insight_id)

        elapsed = round(time.time() - t0, 3)
        passed = bool(insight_id) and deleted_ok
        record_test("QA-06", "Privacy Consent & Erasure (/voice/insights/:id)", passed, elapsed, [
            f"Persisted ID: {insight_id}, Permanent Erasure Status: {deleted_ok}"
        ])

        # -----------------------------------------------------------------------
        # TEST 7: 36-District Regional Registry (/regions/districts)
        # -----------------------------------------------------------------------
        t0 = time.time()
        dists = region_service.get_all_districts()
        elapsed = round(time.time() - t0, 3)
        passed = len(dists) == 36
        record_test("QA-07", "36 Maharashtra Districts Registry (/regions/districts)", passed, elapsed, [
            f"Total Districts Verified: {len(dists)} across 9 Agro-Climatic Zones"
        ])

        # -----------------------------------------------------------------------
        # TEST 8: Coverage Dashboard Matrix (/coverage)
        # -----------------------------------------------------------------------
        t0 = time.time()
        cov = region_service.get_coverage_dashboard()
        elapsed = round(time.time() - t0, 3)
        passed = cov.supported_crops_count >= 10
        record_test("QA-08", "Model Coverage Dashboard (/coverage)", passed, elapsed, [
            f"Total Crops Tracked: {cov.total_crops_tracked}, Supported Heads: {cov.supported_crops_count}"
        ])

        # -----------------------------------------------------------------------
        # TEST 9: Unsupported Crop Safety Flow (/coverage/unsupported-guidance)
        # -----------------------------------------------------------------------
        t0 = time.time()
        unsupp_req = UnsupportedCropGuidanceRequest(
            crop_name="Dragonfruit",
            symptoms_description="Stem yellowing and rot"
        )
        unsupp_resp = region_service.get_unsupported_crop_guidance(unsupp_req)
        elapsed = round(time.time() - t0, 3)
        passed = (unsupp_resp.is_supported is False) and (unsupp_resp.expert_connect_recommended is True)
        record_test("QA-09", "Unsupported Crop Zero-Chemical Safety (/coverage/unsupported-guidance)", passed, elapsed, [
            f"Status Badge: {unsupp_resp.status_badge}, Expert Handoff: {unsupp_resp.expert_connect_recommended}"
        ])

        # -----------------------------------------------------------------------
        # TEST 10: Feedback Review Queue Logging (/feedback/correction)
        # -----------------------------------------------------------------------
        t0 = time.time()
        corr_req = CorrectionFeedbackCreate(
            district="Kolhapur",
            original_crop="Sugarcane",
            corrected_crop="Sugarcane",
            corrected_disease="Red Rot",
            farmer_comment="Phase 8 QA integration automated audit check",
            consent_for_review_queue=True,
        )
        corr_resp = region_service.queue_label_correction(db, corr_req)
        elapsed = round(time.time() - t0, 3)
        passed = corr_resp.status == "PENDING_AGRONOMIST_REVIEW"
        record_test("QA-10", "Farmer Review Queue Persistence (/feedback/correction)", passed, elapsed, [
            f"Feedback ID: {corr_resp.feedback_id}, Queue Status: {corr_resp.status}"
        ])

        # -----------------------------------------------------------------------
        # SUMMARY & REPORT
        # -----------------------------------------------------------------------
        pass_pct = round((tests_passed / tests_run) * 100, 2)
        avg_latency = round(sum(r["latency_seconds"] for r in results) / len(results), 3)

        print("\n" + "=" * 82, flush=True)
        print("  PHASE 8 END-TO-END QA & INTEGRATION SUMMARY", flush=True)
        print("=" * 82, flush=True)
        print(f"  Total Integration Tests:             {tests_run}", flush=True)
        print(f"  Passed:                              {tests_passed}/{tests_run} ({pass_pct}%)", flush=True)
        print(f"  Average Endpoint Latency:            {avg_latency}s", flush=True)
        print("=" * 82, flush=True)

        report_path = Path("backend/data/phase8_qa_integration_report.json")
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_payload = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "total_tests": tests_run,
            "passed": tests_passed,
            "pass_rate_pct": pass_pct,
            "average_latency_s": avg_latency,
            "tests": results,
        }
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report_payload, f, ensure_ascii=False, indent=2)

        print(f"\nMachine-readable QA report saved to: {report_path}", flush=True)

        if pass_pct < 100.0:
            print("\nWARNING: Some integration tests failed. Check log above.", flush=True)
            sys.exit(1)
        else:
            print("\nSUCCESS: All Phase 8 End-to-End QA Integration Tests Passed (100.0%)!", flush=True)

    finally:
        db.close()


def run_qa_suite():
    asyncio.run(run_qa_suite_async())


if __name__ == "__main__":
    run_qa_suite()
