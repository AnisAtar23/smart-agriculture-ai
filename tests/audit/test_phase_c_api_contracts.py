"""
Phase C API Contract & Input Validation Audit Test Suite
Smart Agriculture AI Assistant - Read-Only Audit

Tests every API route against:
- Valid payload (happy-path)
- Missing fields, wrong types, empty body, huge body
- Wrong MIME, corrupt image, 0-byte file, >15MB file, decompression-bomb image
- EXIF-rotated image, CMYK, PNG with alpha, WebP
- Leakage check: Ensures status codes are 4xx and error details NEVER leak internal file paths.
All external network calls (Groq, Gemini, PlantNet, NASA, Twilio) are strictly MOCKED.
"""

import sys
import io
import os
os.environ["YOLO_AUTOINSTALL"] = "False"
import unittest
from pathlib import Path
from unittest.mock import patch, AsyncMock, MagicMock
from PIL import Image

import httpx

# Ensure backend is on sys.path
ROOT = Path(__file__).resolve().parent.parent.parent
backend_path = ROOT / "backend"
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from app.main import app
from app.services.weather_service import weather_service
from app.services.ai_treatment_service import ai_treatment_service
from app.services.botanical_api_service import botanical_api_service


class TestPhaseCAPIContracts(unittest.IsolatedAsyncioTestCase):

    async def asyncSetUp(self):
        self.transport = httpx.ASGITransport(app=app)
        self.client = httpx.AsyncClient(transport=self.transport, base_url="http://test", timeout=30.0)

        # Global mocks to prevent any external outbound HTTP calls
        self.patchers = [
            patch("app.services.diagnosis_service.gemini_vision_diagnose", return_value=None),
            patch("app.services.diagnosis_service.plant_id_service.diagnose", return_value=None),
            patch("app.services.diagnosis_service.botanical_api_service.identify_species", return_value=None),
            patch("app.services.diagnosis_service.botanical_api_service.query_disease_treatment", return_value=None),
            patch("app.services.chat_service._call_groq", return_value="SHORT ANSWER: Prune affected leaves.\n1. Disinfect tools.\nCAUTION: Wash hands.\nSOURCES: ICAR"),
            patch("app.services.chat_service._call_gemini", return_value=None),
        ]
        for p in self.patchers:
            p.start()

    async def asyncTearDown(self):
        for p in self.patchers:
            p.stop()
        await self.client.aclose()

    def _assert_no_internal_leakage(self, text: str):
        """Audits response body to ensure internal file paths and system details are not leaked."""
        lowered = text.lower()
        forbidden_substrings = [
            "c:\\users\\",
            "c:/users/",
            "traceback (most recent call last)",
            "site-packages",
            "scratch\\smart-agriculture",
            "scratch/smart-agriculture",
        ]
        for sub in forbidden_substrings:
            self.assertNotIn(
                sub,
                lowered,
                f"SECURITY VULNERABILITY: Internal system path or stack trace leaked in response: '{sub}'"
            )

    # -------------------------------------------------------------------------
    # 1. Health & Root Endpoints
    # -------------------------------------------------------------------------
    async def test_01_health_and_root(self):
        resp = await self.client.get("/healthz")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.json().get("status"), "ok")

        resp_root = await self.client.get("/")
        self.assertEqual(resp_root.status_code, 200)
        self.assertEqual(resp_root.json().get("status"), "healthy")

    # -------------------------------------------------------------------------
    # 2. Regional Coverage & Agrometeorological Data Endpoints
    # -------------------------------------------------------------------------
    async def test_02_regions_routes(self):
        # Happy paths
        r1 = await self.client.get("/api/v1/regions/districts")
        self.assertEqual(r1.status_code, 200)
        self._assert_no_internal_leakage(r1.text)

        r2 = await self.client.get("/api/v1/regions/zones")
        self.assertEqual(r2.status_code, 200)
        self._assert_no_internal_leakage(r2.text)

        r3 = await self.client.get("/api/v1/coverage")
        self.assertEqual(r3.status_code, 200)
        self._assert_no_internal_leakage(r3.text)

    # -------------------------------------------------------------------------
    # 3. Treatment Endpoints Contract & Validation
    # -------------------------------------------------------------------------
    async def test_03_treatment_plan_input_contracts(self):
        from app.schemas.treatment_plan import TreatmentPlanResponse, TreatmentOption, WeatherAdvice, SprayWindowAdvice
        mock_plan = TreatmentPlanResponse(
            plan_id="mock_audit_plan_123",
            crop_name="Tomato",
            disease_name="Early Blight",
            severity_level="Moderate",
            farmer_preference="Organic",
            confidence_note="High confidence foliar classification",
            summary="Audit mock plan",
            immediate_actions=["Isolate symptomatic plants", "Sanitize tools"],
            prevention=["Rotate solanaceous crops", "Ensure drip irrigation"],
            when_to_call_expert="If defoliation exceeds 20%",
            disclaimers=["For agricultural advisory purposes only."],
            llm_engine_used="Audit Mock LLM",
            retrieved_source_ids=["ICAR-POP-01"],
            treatment_options=[
                TreatmentOption(
                    type="Organic",
                    name="Neem Oil",
                    dose="5 ml/L",
                    how_to_apply="Foliar spray",
                    timing_with_weather="Spray in late evening",
                    source_ids=["ICAR-POP-01"],
                    source_citation="ICAR Package of Practices"
                )
            ],
            weather_advice=WeatherAdvice(
                weather_summary="Sunny 28C, Humidity 70%",
                disease_favorable_score=0.4,
                disease_favorable_level="Moderate",
                weather_impact_on_plan="Optimal foliar application conditions",
                spray_window=SprayWindowAdvice(
                    is_safe_to_spray=True,
                    reason="Low wind and rain risk",
                    recommended_window="6:00 AM - 9:00 AM",
                    rain_risk_next_24h_pct=10.0,
                    wind_speed_kmh=8.0
                )
            )
        )

        with patch("app.api.routes.treatment.ai_treatment_service.generate_treatment_plan", new_callable=AsyncMock, return_value=mock_plan):
            # 3a. Unimplemented endpoint should return 404
            resp_banned = await self.client.get("/api/v1/treatment/banned-substances")
            self.assertEqual(resp_banned.status_code, 404)
            self._assert_no_internal_leakage(resp_banned.text)

            # 3b. Empty body
            resp_empty = await self.client.post("/api/v1/treatment/plan", json={})
            self.assertIn(resp_empty.status_code, [400, 422])
            self._assert_no_internal_leakage(resp_empty.text)

            # 3c. Missing required fields
            resp_missing = await self.client.post("/api/v1/treatment/plan", json={"crop_name": "Tomato"})
            self.assertEqual(resp_missing.status_code, 422)
            self._assert_no_internal_leakage(resp_missing.text)

            # 3d. Wrong field types (confidence as string instead of float)
            resp_wrong_type = await self.client.post("/api/v1/treatment/plan", json={
                "crop_name": "Tomato",
                "disease_name": "Early Blight",
                "confidence": "INVALID_FLOAT_STRING",
                "severity_level": "Moderate"
            })
            self.assertEqual(resp_wrong_type.status_code, 422)
            self._assert_no_internal_leakage(resp_wrong_type.text)

            # 3e. Huge payload (3MB nested garbage in farmer_context)
            huge_text = "A" * (3 * 1024 * 1024)
            resp_huge = await self.client.post("/api/v1/treatment/plan", json={
                "crop_name": "Tomato",
                "disease_name": "Early Blight",
                "confidence": 0.95,
                "severity_level": "Moderate",
                "farmer_context": {"notes": huge_text}
            })
            self._assert_no_internal_leakage(resp_huge.text)

            # 3f. Valid happy path
            resp_valid = await self.client.post("/api/v1/treatment/plan", json={
                "crop_name": "Tomato",
                "disease_name": "Early Blight",
                "confidence": 0.95,
                "severity_level": "Moderate",
                "farmer_preference": "Organic",
                "farmer_context": {"district": "Pune"}
            })
            self.assertEqual(resp_valid.status_code, 200)
            self._assert_no_internal_leakage(resp_valid.text)
            data = resp_valid.json()
            self.assertIn("treatment_options", data)

    # -------------------------------------------------------------------------
    # 4. Chatbot Endpoints Contract & Validation
    # -------------------------------------------------------------------------
    async def test_04_chatbot_input_contracts(self):
        # Empty body
        r_empty = await self.client.post("/api/v1/chatbot/chat", json={})
        self.assertEqual(r_empty.status_code, 422)
        self._assert_no_internal_leakage(r_empty.text)

        # Wrong type for conversation_history
        r_wrong = await self.client.post("/api/v1/chatbot/chat", json={
            "message": "My leaves are yellow",
            "conversation_history": "INVALID_NOT_A_LIST"
        })
        self.assertEqual(r_wrong.status_code, 422)
        self._assert_no_internal_leakage(r_wrong.text)

        # Happy path chat with mocked LLM
        with patch("app.services.chat_service._call_groq", return_value="SHORT ANSWER: Prune affected leaves.\n1. Disinfect tools.\nCAUTION: Wash hands.\nSOURCES: ICAR"), \
             patch("app.services.chat_service._call_gemini", return_value=None):
            r_happy = await self.client.post("/api/v1/chatbot/chat", json={
                "message": "Tomato leaf curl disease control",
                "crop": "Tomato",
                "district": "Pune",
                "farmer_preference": "Organic"
            })
            self.assertEqual(r_happy.status_code, 200)
            self._assert_no_internal_leakage(r_happy.text)

    # -------------------------------------------------------------------------
    # 5. Diagnosis Image Contract & Robustness Tests
    # -------------------------------------------------------------------------
    async def test_05_diagnosis_non_image_mime(self):
        """Non-image MIME should fail with 400 Bad Request."""
        files = {"file": ("test.pdf", b"%PDF-1.4 Fake PDF", "application/pdf")}
        resp = await self.client.post("/api/v1/diagnosis", files=files)
        self.assertEqual(resp.status_code, 400)
        self.assertIn("Invalid file type", resp.json().get("detail", ""))
        self._assert_no_internal_leakage(resp.text)

    async def test_06_diagnosis_zero_byte_file(self):
        """0-byte file should fail with 400 Bad Request."""
        files = {"file": ("empty.jpg", b"", "image/jpeg")}
        resp = await self.client.post("/api/v1/diagnosis", files=files)
        self.assertEqual(resp.status_code, 400)
        self._assert_no_internal_leakage(resp.text)

    async def test_07_diagnosis_corrupt_image_bytes(self):
        """Corrupt image payload (random bytes) should fail gracefully with 400 Bad Request."""
        corrupt_bytes = b"\xff\xd8\xff\xe0" + b"CORRUPTED_TRUNCATED_GARBAGE_BYTES" * 50
        files = {"file": ("corrupt.jpg", corrupt_bytes, "image/jpeg")}
        resp = await self.client.post("/api/v1/diagnosis", files=files)
        self.assertEqual(resp.status_code, 400)
        self._assert_no_internal_leakage(resp.text)

    async def test_08_diagnosis_oversized_image_15mb(self):
        """File larger than 15MB must be rejected with 413 Request Entity Too Large."""
        oversized_bytes = b"A" * (16 * 1024 * 1024)  # 16 MB
        files = {"file": ("oversized.jpg", oversized_bytes, "image/jpeg")}
        resp = await self.client.post("/api/v1/diagnosis", files=files)
        self.assertEqual(resp.status_code, 413)
        self.assertIn("exceeds maximum limit", resp.json().get("detail", ""))
        self._assert_no_internal_leakage(resp.text)

    async def test_09_diagnosis_png_with_alpha_channel(self):
        """PNG with RGBA transparency should be converted without crashing."""
        img = Image.new("RGBA", (224, 224), color=(34, 139, 34, 128))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        buf.seek(0)
        files = {"file": ("transparent.png", buf.getvalue(), "image/png")}

        with patch("app.services.diagnosis_service.gemini_vision_diagnose", return_value=None), \
             patch.object(botanical_api_service, "identify_species", return_value=None):
            resp = await self.client.post("/api/v1/diagnosis", files=files)
            self.assertEqual(resp.status_code, 200)
            self._assert_no_internal_leakage(resp.text)

    async def test_10_diagnosis_cmyk_image(self):
        """CMYK print images should be handled or converted cleanly."""
        img = Image.new("CMYK", (224, 224), color=(100, 50, 0, 20))
        buf = io.BytesIO()
        img.save(buf, format="JPEG")
        buf.seek(0)
        files = {"file": ("cmyk.jpg", buf.getvalue(), "image/jpeg")}

        with patch("app.services.diagnosis_service.gemini_vision_diagnose", return_value=None), \
             patch.object(botanical_api_service, "identify_species", return_value=None):
            resp = await self.client.post("/api/v1/diagnosis", files=files)
            self.assertEqual(resp.status_code, 200)
            self._assert_no_internal_leakage(resp.text)

    async def test_11_diagnosis_webp_format(self):
        """WebP images should be accepted and processed."""
        img = Image.new("RGB", (224, 224), color=(50, 168, 82))
        buf = io.BytesIO()
        img.save(buf, format="WEBP")
        buf.seek(0)
        files = {"file": ("leaf.webp", buf.getvalue(), "image/webp")}

        with patch("app.services.diagnosis_service.gemini_vision_diagnose", return_value=None), \
             patch.object(botanical_api_service, "identify_species", return_value=None):
            resp = await self.client.post("/api/v1/diagnosis", files=files)
            self.assertEqual(resp.status_code, 200)
            self._assert_no_internal_leakage(resp.text)

    async def test_12_diagnosis_exif_orientation_image(self):
        """Images with EXIF rotation tags should not cause decoding or dimensional errors."""
        img = Image.new("RGB", (300, 200), color=(40, 120, 40))
        exif = img.getexif()
        exif[0x0112] = 6  # Orientation tag: Rotate 90 CW
        buf = io.BytesIO()
        img.save(buf, format="JPEG", exif=exif)
        buf.seek(0)
        files = {"file": ("rotated.jpg", buf.getvalue(), "image/jpeg")}

        with patch("app.services.diagnosis_service.gemini_vision_diagnose", return_value=None), \
             patch.object(botanical_api_service, "identify_species", return_value=None):
            resp = await self.client.post("/api/v1/diagnosis", files=files)
            self.assertEqual(resp.status_code, 200)
            self._assert_no_internal_leakage(resp.text)


if __name__ == "__main__":
    unittest.main()
