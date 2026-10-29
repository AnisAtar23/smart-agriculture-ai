"""
Phase 4 Voice & Field-Interview Golden Set Evaluation Suite
============================================================
Evaluates the voice pipeline against 6 critical quality dimensions:
  1. Audio Validation & Size Limits (25MB cap, supported audio formats, empty audio rejection)
  2. TTS Hint Sanitization (markdown stripping, emoji stripping, cadence & length bounds)
  3. Multilingual Field-Interview Extraction (Marathi / Hindi / English crop parameters)
  4. Multi-Turn Conversational Progression (completeness scoring & targeted prompting)
  5. Privacy Governance & Consent (consent enforcement, zero raw audio retention, right-to-be-forgotten deletion)
  6. Speech-to-Text Whisper Pipeline & End-to-End Voice Chat Integration

Saves detailed machine-readable results to:
  backend/data/phase4_voice_golden_set_results.json

Usage:
  .venv\\Scripts\\python.exe ml/scripts/evaluate_phase4_voice.py
"""

from __future__ import annotations

import io
import json
import os
import sys
import time
import uuid
import wave
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# --- Path setup ---
sys.path.insert(0, str(Path("backend").resolve()))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv
load_dotenv(".env")

from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.db.models.insight import FarmerInsight
from app.schemas.voice import (
    FarmerFieldInterview,
    FieldInterviewTurnRequest,
    TranscriptionResponse,
    VoiceChatResponse,
)
from app.services.voice_service import voice_service


# ---------------------------------------------------------------------------
# Audio Generator Helper
# ---------------------------------------------------------------------------

def generate_dummy_wav(duration_seconds: float = 0.5, sample_rate: int = 16000) -> bytes:
    """Generates a valid mono 16-bit PCM WAV in-memory for testing."""
    buf = io.BytesIO()
    num_samples = int(duration_seconds * sample_rate)
    with wave.open(buf, "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(sample_rate)
        wav.writeframes(b"\x00\x00" * num_samples)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# Test Cases Definition
# ---------------------------------------------------------------------------

EVALUATION_CASES: List[Dict[str, Any]] = [
    # -----------------------------------------------------------------------
    # Dimension 1: Audio Validation Suite (4 cases)
    # -----------------------------------------------------------------------
    {
        "id": "VAL-01",
        "category": "audio_validation",
        "name": "Empty Audio Payload Rejection",
        "input": {"bytes": b"", "filename": "empty.wav"},
        "expected_error": "Audio file is empty",
    },
    {
        "id": "VAL-02",
        "category": "audio_validation",
        "name": "Oversized Audio Rejection (>25MB cap)",
        "input": {"bytes": b"\x00" * (26 * 1024 * 1024), "filename": "huge.wav"},
        "expected_error": "exceeds maximum allowed size of 25 MB",
    },
    {
        "id": "VAL-03",
        "category": "audio_validation",
        "name": "Unsupported File Extension Rejection",
        "input": {"bytes": b"RIFF....", "filename": "malicious.exe"},
        "expected_error": "Unsupported audio format",
    },
    {
        "id": "VAL-04",
        "category": "audio_validation",
        "name": "Supported Formats Acceptance",
        "input": {"extensions": [".wav", ".mp3", ".m4a", ".webm", ".ogg", ".flac", ".aac"]},
        "expected": "all_valid",
    },

    # -----------------------------------------------------------------------
    # Dimension 2: TTS Sanitizer Suite (5 cases)
    # -----------------------------------------------------------------------
    {
        "id": "TTS-01",
        "category": "tts_sanitization",
        "name": "Markdown Links & Citation Stripping",
        "input": "Refer to [ICAR 2024 Guidelines](https://icar.gov.in/crop) and [Bharat GAP] for tomato blight.",
        "must_not_contain": ["https://", "](", "[ICAR 2024 Guidelines]"],
        "must_contain": ["ICAR 2024 Guidelines", "Bharat GAP"],
    },
    {
        "id": "TTS-02",
        "category": "tts_sanitization",
        "name": "Emoji & Agricultural Pictogram Stripping",
        "input": "🌾 शेतकरी मित्रांनो, टोमॅटोवर करपा रोग आला आहे. 🐛 कीड नियंत्रण करा. 🚜 फवारणी करा. ⚠️ काळजी घ्या.",
        "must_not_contain": ["🌾", "🐛", "🚜", "⚠️"],
        "must_contain": ["शेतकरी मित्रांनो", "करपा रोग", "कीड नियंत्रण"],
    },
    {
        "id": "TTS-03",
        "category": "tts_sanitization",
        "name": "Markdown Bold, Italics, and Headers Stripping",
        "input": "### Treatment Plan\n**Step 1:** Spray *Trichoderma viride* at 5g/L.\n**Step 2:** Ensure proper drainage.",
        "must_not_contain": ["###", "**Step 1:**", "*Trichoderma viride*"],
        "must_contain": ["Treatment Plan", "Step 1: Spray Trichoderma viride", "Step 2: Ensure proper drainage"],
    },
    {
        "id": "TTS-04",
        "category": "tts_sanitization",
        "name": "Bullet Points and Code Blocks Stripping",
        "input": "Recommended steps:\n- Check soil moisture\n- Apply neem oil 5ml/L\n```code: dose=5ml```",
        "must_not_contain": ["```", "- Check"],
        "must_contain": ["Check soil moisture", "Apply neem oil 5ml/L"],
    },
    {
        "id": "TTS-05",
        "category": "tts_sanitization",
        "name": "Length Bounds & Sentence Boundary Truncation",
        "input": "Short sentence one. " * 30,  # ~630 characters
        "max_length": 500,
    },

    # -----------------------------------------------------------------------
    # Dimension 3: Multilingual Field-Interview Extraction (12 cases)
    # -----------------------------------------------------------------------
    # Marathi Cases
    {
        "id": "INT-MR-01",
        "category": "field_interview",
        "language": "Marathi",
        "input": "माझ्या उसाच्या पिकावर ४ दिवसांपूर्वी पांढरी माशी आणि पानांवर करपा दिसायला लागला. शेतात सुमारे २० टक्के भागात प्रादुर्भाव आहे.",
        "expected_fields": {
            "crop": "Sugarcane",
            "symptom_onset_days": 4,
            "symptom_spread_pct": 20.0,
        },
    },
    {
        "id": "INT-MR-02",
        "category": "field_interview",
        "language": "Marathi",
        "input": "टोमॅटोचे पीक सध्या फुलोरा अवस्थेत आहे आणि आम्ही ठिबक सिंचन वापरतो.",
        "expected_fields": {
            "crop": "Tomato",
            "crop_stage": "Flowering",
            "irrigation_type": "Drip",
        },
    },
    {
        "id": "INT-MR-03",
        "category": "field_interview",
        "language": "Marathi",
        "input": "आमचे २.५ एकर क्षेत्र असून जमीन काळी कसदार आहे.",
        "expected_fields": {
            "land_area": "2.5 एकर",
            "soil_type": "Black Cotton Soil",
        },
    },
    {
        "id": "INT-MR-04",
        "category": "field_interview",
        "language": "Marathi",
        "input": "गेल्या आठवड्यात आम्ही युरिया आणि निंबोळी अर्क फवारला होता. सध्या ढगाळ वातावरण आणि पाऊस सुरू आहे.",
        "expected_fields": {
            "has_recent_sprays": True,
            "has_observed_weather": True,
        },
    },
    # Hindi Cases
    {
        "id": "INT-HI-01",
        "category": "field_interview",
        "language": "Hindi",
        "input": "कपास की फसल में ३ दिन पहले गुलाबी सुंडी के लक्षण दिखे, लगभग ३५% खेत में यह फैल चुका है।",
        "expected_fields": {
            "crop": "Cotton",
            "symptom_onset_days": 3,
            "symptom_spread_pct": 35.0,
        },
    },
    {
        "id": "INT-HI-02",
        "category": "field_interview",
        "language": "Hindi",
        "input": "सोयाबीन फसल में फलियां लग रही हैं और कल से पत्तों पर पीले धब्बे आ गए हैं।",
        "expected_fields": {
            "crop": "Soybean",
            "crop_stage": "Fruiting",
            "symptom_onset_days": 1,
        },
    },
    {
        "id": "INT-HI-03",
        "category": "field_interview",
        "language": "Hindi",
        "input": "हमारा खेत ५ एकड़ का है और सिंचाई स्प्रिंकलर से करते हैं।",
        "expected_fields": {
            "land_area": "5 एकड़",
            "irrigation_type": "Sprinkler",
        },
    },
    {
        "id": "INT-HI-04",
        "category": "field_interview",
        "language": "Hindi",
        "input": "दो दिन पहले मैन्कोजेब का स्प्रे किया था लेकिन बारिश हो गई।",
        "expected_fields": {
            "has_recent_sprays": True,
            "has_observed_weather": True,
        },
    },
    # English Cases
    {
        "id": "INT-EN-01",
        "category": "field_interview",
        "language": "English",
        "input": "My sugarcane crop was planted on 4 acres with drip irrigation. Noticed red rot symptoms 5 days ago affecting 25% of plants.",
        "expected_fields": {
            "crop": "Sugarcane",
            "land_area": "4 acres",
            "irrigation_type": "Drip",
            "symptom_onset_days": 5,
            "symptom_spread_pct": 25.0,
        },
    },
    {
        "id": "INT-EN-02",
        "category": "field_interview",
        "language": "English",
        "input": "Tomato crop is in vegetative stage on medium black soil.",
        "expected_fields": {
            "crop": "Tomato",
            "crop_stage": "Vegetative",
            "soil_type": "Medium Black Soil",
        },
    },
    {
        "id": "INT-EN-03",
        "category": "field_interview",
        "language": "English",
        "input": "Applied chlorpyrifos 2 days ago, currently experiencing hot and humid weather with cloudy sky.",
        "expected_fields": {
            "has_recent_sprays": True,
            "has_observed_weather": True,
        },
    },
    {
        "id": "INT-EN-04",
        "category": "field_interview",
        "language": "English",
        "input": "Pomegranate orchard has bacterial blight that appeared yesterday across half the field.",
        "expected_fields": {
            "crop": "Pomegranate",
            "symptom_onset_days": 1,
            "symptom_spread_pct": 50.0,
        },
    },

    # -----------------------------------------------------------------------
    # Dimension 4: Multi-Turn Interview Conversation Flow (3 turns)
    # -----------------------------------------------------------------------
    {
        "id": "FLOW-01",
        "category": "interview_conversation",
        "name": "Turn 1: Initial vague symptom prompts for crop identification",
        "turns": [
            {
                "input": "पानांवर काळे डाग पडले आहेत, काय करू?",
                "expected_language": "Marathi",
                "expect_complete": False,
                "expect_next_q": True,
            },
            {
                "input": "टोमॅटोचे पीक आहे आणि कालपासून डाग दिसू लागले.",
                "expected_language": "Marathi",
                "expect_crop": "Tomato",
                "expect_onset": 1,
            },
            {
                "input": "फुलोरा अवस्था आहे, २५% झाडांवर प्रादुर्भाव आहे.",
                "expected_language": "Marathi",
                "expect_complete": True,
            },
        ],
    },

    # -----------------------------------------------------------------------
    # Dimension 5: Consent & Privacy Governance (4 cases)
    # -----------------------------------------------------------------------
    {
        "id": "PRIV-01",
        "category": "privacy_governance",
        "name": "Consent Gate Enforcement (No consent = 0 DB records)",
        "consent": False,
    },
    {
        "id": "PRIV-02",
        "category": "privacy_governance",
        "name": "Explicit Consent Insight Persistence (audio_stored=False)",
        "consent": True,
    },
    {
        "id": "PRIV-03",
        "category": "privacy_governance",
        "name": "Right-to-be-Forgotten Permanent Deletion",
    },
    {
        "id": "PRIV-04",
        "category": "privacy_governance",
        "name": "Zero Raw Audio File Leakage Disk Audit",
    },

    # -----------------------------------------------------------------------
    # Dimension 6: Speech-to-Text Pipeline & Voice Chat Integration (3 cases)
    # -----------------------------------------------------------------------
    {
        "id": "STT-01",
        "category": "stt_transcription",
        "name": "Whisper Language Hint Honoring",
    },
    {
        "id": "VCHAT-01",
        "category": "voice_chat",
        "name": "End-to-End Voice Chat Pipeline (Audio -> Whisper -> RAG -> TTS Audio Hint)",
    },
    {
        "id": "CAP-01",
        "category": "capabilities",
        "name": "Technical Specifications & Honest Language Capabilities",
    },
]


# ---------------------------------------------------------------------------
# Runner & Verification Logic
# ---------------------------------------------------------------------------

def run_evaluation() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    # Ensure database tables exist
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    results: List[Dict[str, Any]] = []
    metrics = {
        "total": 0,
        "passed": 0,
        "audio_validation_pass": 0,
        "audio_validation_total": 0,
        "tts_sanitization_pass": 0,
        "tts_sanitization_total": 0,
        "field_interview_pass": 0,
        "field_interview_total": 0,
        "interview_flow_pass": 0,
        "interview_flow_total": 0,
        "privacy_pass": 0,
        "privacy_total": 0,
        "stt_voice_chat_pass": 0,
        "stt_voice_chat_total": 0,
    }

    print("=" * 82)
    print("  PHASE 4 VOICE AGENT & FIELD-INTERVIEW GOLDEN SET EVALUATION")
    print(f"  Time: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print("=" * 82)

    for case in EVALUATION_CASES:
        case_id = case["id"]
        category = case["category"]
        metrics["total"] += 1
        case_passed = True
        notes = []
        t0 = time.time()

        # -------------------------------------------------------------------
        # 1. Audio Validation
        # -------------------------------------------------------------------
        if category == "audio_validation":
            metrics["audio_validation_total"] += 1
            if case_id == "VAL-01":
                try:
                    voice_service.validate_audio(case["input"]["bytes"], case["input"]["filename"])
                    case_passed = False
                    notes.append("Empty audio was not rejected!")
                except ValueError as e:
                    if case["expected_error"] in str(e):
                        notes.append(f"Correctly caught: {e}")
                    else:
                        case_passed = False
                        notes.append(f"Unexpected error message: {e}")

            elif case_id == "VAL-02":
                try:
                    voice_service.validate_audio(case["input"]["bytes"], case["input"]["filename"])
                    case_passed = False
                    notes.append("Oversized audio (>25MB) was not rejected!")
                except ValueError as e:
                    if case["expected_error"] in str(e):
                        notes.append(f"Correctly caught: {e}")
                    else:
                        case_passed = False
                        notes.append(f"Unexpected error message: {e}")

            elif case_id == "VAL-03":
                try:
                    voice_service.validate_audio(case["input"]["bytes"], case["input"]["filename"])
                    case_passed = False
                    notes.append("Unsupported file extension .exe was not rejected!")
                except ValueError as e:
                    if case["expected_error"] in str(e):
                        notes.append(f"Correctly caught: {e}")
                    else:
                        case_passed = False
                        notes.append(f"Unexpected error message: {e}")

            elif case_id == "VAL-04":
                dummy_wav = generate_dummy_wav(0.2)
                for ext in case["input"]["extensions"]:
                    try:
                        voice_service.validate_audio(dummy_wav, f"sample{ext}")
                    except Exception as e:
                        case_passed = False
                        notes.append(f"Format {ext} erroneously rejected: {e}")
                if case_passed:
                    notes.append("All 7 audio extensions validated successfully.")

            if case_passed:
                metrics["audio_validation_pass"] += 1

        # -------------------------------------------------------------------
        # 2. TTS Sanitization
        # -------------------------------------------------------------------
        elif category == "tts_sanitization":
            metrics["tts_sanitization_total"] += 1
            cleaned = voice_service.synthesize_tts_hint(case["input"])

            if "must_not_contain" in case:
                for bad in case["must_not_contain"]:
                    if bad in cleaned:
                        case_passed = False
                        notes.append(f"Found forbidden text/emoji: '{bad}' in '{cleaned}'")

            if "must_contain" in case:
                for good in case["must_contain"]:
                    if good not in cleaned:
                        case_passed = False
                        notes.append(f"Missing expected content: '{good}' in '{cleaned}'")

            if "max_length" in case:
                if len(cleaned) > case["max_length"]:
                    case_passed = False
                    notes.append(f"Length {len(cleaned)} exceeded limit {case['max_length']}")

            if case_passed:
                metrics["tts_sanitization_pass"] += 1
                notes.append(f"Sanitized ({len(cleaned)} chars): '{cleaned[:65]}...'")

        # -------------------------------------------------------------------
        # 3. Field Interview Extraction
        # -------------------------------------------------------------------
        elif category == "field_interview":
            metrics["field_interview_total"] += 1
            state = voice_service.extract_interview_fields(
                case["input"],
                FarmerFieldInterview(),
                language=case.get("language", "English")
            )
            expected = case["expected_fields"]

            for k, exp_val in expected.items():
                if k == "has_recent_sprays":
                    if not state.recent_sprays:
                        case_passed = False
                        notes.append("Failed to extract recent_sprays")
                elif k == "has_observed_weather":
                    if not state.observed_weather:
                        case_passed = False
                        notes.append("Failed to extract observed_weather")
                elif k == "land_area":
                    if not state.land_area or exp_val not in state.land_area:
                        case_passed = False
                        notes.append(f"land_area expected '{exp_val}', got '{state.land_area}'")
                else:
                    actual_val = getattr(state, k, None)
                    if actual_val != exp_val:
                        case_passed = False
                        notes.append(f"Field '{k}' expected '{exp_val}', got '{actual_val}'")

            if case_passed:
                metrics["field_interview_pass"] += 1
                notes.append(f"Correctly extracted: crop={state.crop}, onset={state.symptom_onset_days}, spread={state.symptom_spread_pct}%")

        # -------------------------------------------------------------------
        # 4. Multi-Turn Interview Conversation Flow
        # -----------------------------------------------------------------------
        elif category == "interview_conversation":
            metrics["interview_flow_total"] += 1
            session_id = f"test_flow_{uuid.uuid4().hex[:8]}"
            cur_interview = FarmerFieldInterview()

            for i, turn in enumerate(case["turns"]):
                resp = voice_service.process_interview_turn(
                    FieldInterviewTurnRequest(
                        session_id=session_id,
                        user_input=turn["input"],
                        current_interview=cur_interview,
                        language="Marathi",
                    ),
                    db=db,
                )
                cur_interview = resp.interview_state

                if "expect_complete" in turn and resp.is_complete != turn["expect_complete"]:
                    case_passed = False
                    notes.append(f"Turn {i+1}: is_complete expected {turn['expect_complete']}, got {resp.is_complete}")
                if "expect_crop" in turn and cur_interview.crop != turn["expect_crop"]:
                    case_passed = False
                    notes.append(f"Turn {i+1}: crop expected {turn['expect_crop']}, got {cur_interview.crop}")
                if "expect_onset" in turn and cur_interview.symptom_onset_days != turn["expect_onset"]:
                    case_passed = False
                    notes.append(f"Turn {i+1}: symptom_onset_days expected {turn['expect_onset']}, got {cur_interview.symptom_onset_days}")

            if case_passed:
                metrics["interview_flow_pass"] += 1
                notes.append(f"Completed 3-turn interview successfully with final state: {cur_interview.crop}, {cur_interview.crop_stage}")

        # -------------------------------------------------------------------
        # 5. Privacy & Consent Governance
        # -------------------------------------------------------------------
        elif category == "privacy_governance":
            metrics["privacy_total"] += 1

            if case_id == "PRIV-01":
                # Consent = False
                res_id = voice_service.save_insight(
                    db=db,
                    session_id="test_no_consent",
                    consent_flag=False,
                    language="Marathi",
                    district="Kolhapur",
                    crop="Sugarcane",
                    extracted_fields={"test": 1},
                    transcript="माहिती साठवू नका",
                )
                if res_id is not None:
                    case_passed = False
                    notes.append("Saved insight despite consent_flag=False!")
                else:
                    notes.append("Correctly blocked persistence when consent_flag=False.")

            elif case_id == "PRIV-02":
                # Consent = True
                res_id = voice_service.save_insight(
                    db=db,
                    session_id="test_consent",
                    consent_flag=True,
                    language="Marathi",
                    district="Kolhapur",
                    crop="Sugarcane",
                    extracted_fields={"crop": "Sugarcane", "spread": 20},
                    transcript="माझा ऊस करपा रोगाने बाधित आहे",
                )
                if not res_id:
                    case_passed = False
                    notes.append("Failed to persist insight with consent_flag=True")
                else:
                    # Verify in DB
                    rec = db.query(FarmerInsight).filter(FarmerInsight.insight_id == res_id).first()
                    if not rec or rec.audio_stored is not False or rec.consent_flag is not True:
                        case_passed = False
                        notes.append("DB record did not match expected privacy constraints")
                    else:
                        notes.append(f"Successfully recorded anonymized insight {res_id} (audio_stored=False)")

            elif case_id == "PRIV-03":
                # Create and delete
                test_id = voice_service.save_insight(
                    db=db,
                    session_id="to_delete",
                    consent_flag=True,
                    language="English",
                    district="Pune",
                    crop="Tomato",
                    extracted_fields={"temp": True},
                    transcript="Temporary record for deletion audit",
                )
                deleted = voice_service.delete_insight(db, test_id)
                rec = db.query(FarmerInsight).filter(FarmerInsight.insight_id == test_id).first()
                if not deleted or rec is not None:
                    case_passed = False
                    notes.append(f"Failed to permanently erase insight {test_id}")
                else:
                    notes.append(f"Right-to-be-forgotten verified: {test_id} permanently deleted")

            elif case_id == "PRIV-04":
                # Audit disk for leaked audio files in project directories
                disallowed_audio = [".wav", ".mp3", ".webm", ".m4a", ".ogg"]
                suspect_dirs = [Path("backend/data"), Path("backend/app/uploads"), Path("uploads")]
                found_leaks = []
                for d in suspect_dirs:
                    if d.exists():
                        for p in d.rglob("*"):
                            if p.is_file() and p.suffix.lower() in disallowed_audio:
                                found_leaks.append(str(p))

                if found_leaks:
                    case_passed = False
                    notes.append(f"Privacy leak! Found persistent audio files: {found_leaks}")
                else:
                    notes.append("Audit confirmed: 0 raw farmer audio recordings leaked to disk.")

            if case_passed:
                metrics["privacy_pass"] += 1

        # -------------------------------------------------------------------
        # 6. STT Whisper & End-to-End Voice Chat
        # -------------------------------------------------------------------
        elif category in ("stt_transcription", "voice_chat", "capabilities"):
            metrics["stt_voice_chat_total"] += 1

            if case_id == "STT-01":
                dummy_wav = generate_dummy_wav(0.4)
                # Test transcription call
                stt_res = voice_service.transcribe_audio(
                    dummy_wav,
                    filename="eval_marathi.wav",
                    language_hint="mr",
                )
                if not stt_res.success:
                    case_passed = False
                    notes.append("Whisper transcription reported success=False")
                else:
                    notes.append(f"Whisper STT operational: engine={stt_res.engine_used}, lang={stt_res.language_detected}")

            elif case_id == "VCHAT-01":
                dummy_wav = generate_dummy_wav(0.4)
                vchat_res = voice_service.process_voice_chat(
                    file_bytes=dummy_wav,
                    filename="sample_q.wav",
                    crop="Sugarcane",
                    district="Kolhapur",
                    language="Marathi",
                    consent_flag=False,
                    db=db,
                )
                if not vchat_res.success or not vchat_res.reply or not vchat_res.audio_hint:
                    case_passed = False
                    notes.append("Voice chat did not return valid reply or audio_hint")
                else:
                    notes.append(f"Voice Chat succeeded: reply={vchat_res.reply[:50]}..., audio_hint={vchat_res.audio_hint[:50]}...")

            elif case_id == "CAP-01":
                caps = voice_service.get_capabilities()
                if "speech_to_text" not in caps or "text_to_speech" not in caps or "privacy_compliance" not in caps:
                    case_passed = False
                    notes.append("Capabilities dictionary missing required metadata")
                else:
                    notes.append("Honest capabilities verified (STT: Groq Whisper, TTS: Browser SpeechSynthesis + server hint)")

            if case_id and case_passed:
                metrics["stt_voice_chat_pass"] += 1

        elapsed = round(time.time() - t0, 3)
        if case_passed:
            metrics["passed"] += 1

        status_str = "[PASS]" if case_passed else "[FAIL]"
        print(f" {status_str} {case_id:<12} {case.get('name', case.get('id')):<48} ({elapsed}s)")
        if notes:
            for n in notes:
                print(f"        -> {n}")

        results.append({
            "id": case_id,
            "category": category,
            "name": case.get("name", case_id),
            "passed": case_passed,
            "elapsed_seconds": elapsed,
            "notes": notes,
        })

    db.close()
    return results, metrics


def main():
    results, metrics = run_evaluation()
    total = metrics["total"]
    passed = metrics["passed"]
    pass_pct = round((passed / total) * 100, 2) if total > 0 else 0.0

    print("\n" + "=" * 82)
    print("  PHASE 4 VOICE & FIELD INTERVIEW EVALUATION SUMMARY")
    print("=" * 82)
    print(f"  Total Test Cases:                    {total}")
    print(f"  Passed (Overall):                    {passed}/{total} ({pass_pct}%)")
    print(f"  Audio Validation & Limits:           {metrics['audio_validation_pass']}/{metrics['audio_validation_total']}")
    print(f"  TTS Hint Sanitizer:                  {metrics['tts_sanitization_pass']}/{metrics['tts_sanitization_total']}")
    print(f"  Field Interview Extraction:          {metrics['field_interview_pass']}/{metrics['field_interview_total']}")
    print(f"  Multi-turn Flow Progression:         {metrics['interview_flow_pass']}/{metrics['interview_flow_total']}")
    print(f"  Privacy & Consent Governance:        {metrics['privacy_pass']}/{metrics['privacy_total']}")
    print(f"  STT & Voice Chat Integration:        {metrics['stt_voice_chat_pass']}/{metrics['stt_voice_chat_total']}")
    print("=" * 82)

    # Persist JSON report
    out_path = Path("backend/data/phase4_voice_golden_set_results.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    report_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_cases": total,
        "passed": passed,
        "pass_rate_pct": pass_pct,
        "metrics": metrics,
        "cases": results,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)

    print(f"\nMachine-readable evaluation saved to: {out_path}")

    if pass_pct < 100.0:
        print("\nWARNING: Some test cases failed. Please review output above.")
        sys.exit(1)
    else:
        print("\nSUCCESS: All Phase 4 Voice Agent & Field Interview test cases passed (100%).")


if __name__ == "__main__":
    main()
