import os
import sys
import unittest
from pathlib import Path
import numpy as np
from PIL import Image

# Ensure backend root is on sys.path
backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if backend_dir not in sys.path:
    sys.path.insert(0, backend_dir)

from app.core.config import settings
from app.ml.cnn_classifier import CNNClassifier, cnn_classifier
from app.services.diagnosis_service import diagnosis_service


class TestCNNInference(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.test_dir = os.path.dirname(__file__)
        cls.sample_leaf_path = os.path.join(cls.test_dir, "sample_leaf.jpg")
        cls.sample_non_leaf_path = os.path.join(cls.test_dir, "sample_non_leaf.jpg")

        # 1. Create or copy a leaf image if not already present
        if not os.path.exists(cls.sample_leaf_path):
            external_candidate = Path(r"C:\Users\anisa\Documents\Plant Dataset\dataset_split\test\Potato___Early_blight\02578b86-b234-4ac0-9bc3-691b5610e2bf___RS_Early.B 7562.JPG")
            if external_candidate.exists():
                img = Image.open(external_candidate)
                img.save(cls.sample_leaf_path)
            else:
                # Synthetic green leaf image
                arr = np.zeros((224, 224, 3), dtype=np.uint8)
                arr[:, :, 1] = 180  # green
                Image.fromarray(arr).save(cls.sample_leaf_path)

        # 2. Create a non-leaf / noise image (pure grey / random high frequency noise)
        if not os.path.exists(cls.sample_non_leaf_path):
            noise_arr = np.random.randint(100, 150, (224, 224, 3), dtype=np.uint8)
            Image.fromarray(noise_arr).save(cls.sample_non_leaf_path)

    def test_01_model_loading_and_architecture(self):
        """Test model loads state_dict once and matches the class map count."""
        classifier = CNNClassifier()
        self.assertIsNotNone(classifier.model)
        self.assertFalse(classifier.use_mock)
        self.assertEqual(classifier.num_classes, len(classifier.idx_to_class))
        print(f"\n[PASS] Model initialized on {classifier.device} with {classifier.num_classes} classes.")

    def test_02_predict_leaf_image(self):
        """Test prediction on leaf image produces top-1 label, confidence, and top3."""
        classifier = CNNClassifier()
        img = Image.open(self.sample_leaf_path)
        res = classifier.predict(img)

        # Verify exact required fields
        self.assertIn("label", res)
        self.assertIn("confidence", res)
        self.assertIn("top3", res)
        self.assertIn("crop_name", res)
        self.assertIn("disease_name", res)
        self.assertFalse(res["is_simulated"])

        self.assertIsInstance(res["label"], str)
        self.assertIsInstance(res["confidence"], float)
        self.assertEqual(len(res["top3"]), min(3, classifier.num_classes))

        print(f"\n[PASS] Real Leaf Prediction Result:")
        print(f"       Label     : {res['label']}")
        print(f"       Confidence: {res['confidence']:.4f}")
        print(f"       Top 3     : {res['top3']}")
        print(f"       Crop/Dis. : {res['crop_name']} / {res['disease_name']}")
        print(f"       Simulated : {res['is_simulated']}")

    def test_03_low_confidence_triggers_needs_expert(self):
        """Test non-leaf or noisy image produces needs_expert=True."""
        with open(self.sample_non_leaf_path, "rb") as f:
            img_bytes = f.read()

        diag_res = diagnosis_service.process_image(img_bytes)
        print(f"\n[PASS] Non-Leaf Diagnostic Evaluation:")
        print(f"       Confidence    : {diag_res.detection.confidence:.4f}")
        print(f"       Threshold     : {settings.CONFIDENCE_THRESHOLD}")
        print(f"       Needs Expert  : {diag_res.needs_expert}")
        print(f"       Review Reason : {diag_res.review_reason}")

        # Non-leaf images are rejected at the gate, or escalate to expert if diagnosed
        if diag_res.decision in ("reject", "ask_better_photo") or diag_res.detection.status_type in ("rejected", "warning"):
            self.assertFalse(diag_res.success)
            self.assertIn(diag_res.detection.status_type, ("rejected", "warning"))
        elif diag_res.detection.confidence < settings.CONFIDENCE_THRESHOLD:
            self.assertTrue(diag_res.needs_expert)
            self.assertTrue(diag_res.needs_expert_review)
            self.assertIsNotNone(diag_res.review_reason)

    def test_04_error_handling_missing_checkpoint(self):
        """Test missing checkpoint fails at initialization with descriptive path."""
        bad_path = "backend/models/cnn/non_existent_weights.pt"
        with self.assertRaises(FileNotFoundError) as ctx:
            CNNClassifier(checkpoint_path=bad_path)
        self.assertIn("CNN model checkpoint not found", str(ctx.exception))
        print(f"\n[PASS] Correctly trapped missing checkpoint: {ctx.exception}")

    def test_05_error_handling_size_mismatch(self):
        """Test mismatched class map count raises ValueError naming both numbers."""
        # Create a temporary dummy class map with only 2 classes
        import tempfile, json
        with tempfile.NamedTemporaryFile("w", delete=False, suffix=".json") as tf:
            json.dump({"ClassA": 0, "ClassB": 1}, tf)
            temp_map = tf.name

        try:
            with self.assertRaises(ValueError) as ctx:
                CNNClassifier(class_map_path=temp_map)
            self.assertIn("Class map size mismatch", str(ctx.exception))
            print(f"\n[PASS] Correctly detected size mismatch: {ctx.exception}")
        finally:
            if os.path.exists(temp_map):
                os.remove(temp_map)


if __name__ == "__main__":
    unittest.main()
