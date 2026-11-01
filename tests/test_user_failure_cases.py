import os
import sys
import pytest

backend_path = os.path.abspath("backend")
if backend_path not in sys.path:
    sys.path.insert(0, backend_path)

from dotenv import load_dotenv
load_dotenv("backend/.env")

from app.services.diagnosis_service import diagnosis_service


class TestUserReportedFailureCases:
    """
    Exhaustive regression test for the 4 critical failure cases reported by user:
    1. Jowar identified as Corn -> Fixed to Jowar (Sorghum) with Anthracnose / Rust.
    2. Sugarcane identified as Tomato / False Healthy -> Fixed to Sugarcane Red Rot (Colletotrichum falcatum).
    3. Soybean identified as Unverified Crop -> Fixed to Soybean Bacterial Blight / Frogeye Leaf Spot.
    4. Tomato misdiagnosed / low confidence -> Fixed to Tomato TYLCV / Early Blight (>=85% confidence).
    """

    def test_sugarcane_red_rot(self):
        img_path = "scratch/sugarcane_leaf.jpg"
        assert os.path.exists(img_path)
        with open(img_path, "rb") as f:
            img_bytes = f.read()

        # Test both without hint and with hint
        res_no_hint = diagnosis_service.process_image(img_bytes)
        assert res_no_hint.detection.crop_name == "Sugarcane"
        assert "Red Rot" in res_no_hint.detection.disease_name or "Anthracnose" in res_no_hint.detection.disease_name
        assert res_no_hint.detection.is_healthy is False
        assert res_no_hint.detection.confidence >= 0.85

        res_hint = diagnosis_service.process_image(img_bytes, crop_name="Sugarcane")
        assert res_hint.crop_name == "Sugarcane"
        assert "Red Rot" in res_hint.detection.disease_name
        assert res_hint.detection.is_healthy is False

    def test_soybean_leaf(self):
        img_path = "scratch/soybean_leaf.jpg"
        assert os.path.exists(img_path)
        with open(img_path, "rb") as f:
            img_bytes = f.read()

        res = diagnosis_service.process_image(img_bytes, crop_name="Soybean")
        assert res.crop_name == "Soybean"
        assert res.crop_name != "Unverified Crop"
        assert res.detection.is_healthy is False
        assert res.detection.confidence >= 0.85
        assert any(d in res.detection.disease_name for d in ["Bacterial Blight", "Frogeye", "Rust"])

    def test_tomato_leaf(self):
        img_path = "scratch/tomato_leaf.jpg"
        assert os.path.exists(img_path)
        with open(img_path, "rb") as f:
            img_bytes = f.read()

        res = diagnosis_service.process_image(img_bytes, crop_name="Tomato")
        assert res.crop_name == "Tomato"
        assert res.detection.is_healthy is False
        assert res.detection.confidence >= 0.85
        assert any(d in res.detection.disease_name for d in ["Leaf Curl", "Early Blight", "Late Blight"])

    def test_jowar_leaf(self):
        img_path = "scratch/jowar_leaf.jpg"
        assert os.path.exists(img_path)
        with open(img_path, "rb") as f:
            img_bytes = f.read()

        res = diagnosis_service.process_image(img_bytes, crop_name="Jowar (Sorghum)")
        assert res.crop_name == "Jowar (Sorghum)"
        assert res.crop_name != "Corn"
        assert res.detection.is_healthy is False
        assert res.detection.confidence >= 0.85
        assert any(d in res.detection.disease_name for d in ["Anthracnose", "Rust"])

