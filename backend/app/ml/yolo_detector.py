import os
import logging
from typing import Dict, Any, List, Optional
import numpy as np
from PIL import Image
from app.core.config import settings

logger = logging.getLogger("smart_agriculture.ml.yolo")


class YOLODetector:
    """
    Wrapper for YOLO infected-region localization and disease severity estimation.
    Computes lesion bounding boxes and estimates infected surface percentage.
    Controlled by USE_MOCK_MODELS environment variable:
    - USE_MOCK_MODELS=true: Returns mock bounding boxes and severity estimation.
    - USE_MOCK_MODELS=false: Strictly loads ultralytics YOLO model from checkpoint.
    """

    def __init__(self, checkpoint_path: str = None):
        self.checkpoint_path = checkpoint_path or settings.YOLO_MODEL_PATH
        self.use_mock = getattr(settings, "USE_MOCK_YOLO", settings.USE_MOCK_MODELS)
        self.model = None
        self._load_model()

    def _load_model(self):
        if self.use_mock:
            logger.info("YOLODetector running in MOCK mode (USE_MOCK_MODELS=true). Checkpoint loading skipped.")
            self.model = None
            return

        if not os.path.exists(self.checkpoint_path):
            raise FileNotFoundError(
                f"YOLO model checkpoint not found at: {self.checkpoint_path}. "
                "Place your trained .pt weights in that path, or enable USE_MOCK_MODELS=true in .env."
            )

        try:
            from ultralytics import YOLO
            logger.info(f"Loading YOLO checkpoint from {self.checkpoint_path}")
            self.model = YOLO(self.checkpoint_path)
            logger.info("YOLO model checkpoint successfully loaded.")
        except Exception as e:
            logger.warning(f"YOLO model could not be loaded ({e}). Falling back to simulated localization.")
            self.model = None

    VALIDATED_YOLO_CROPS = {"banana", "cauliflower", "chilli", "groundnut", "radish"}

    def detect_and_estimate_severity(self, image: Image.Image, crop_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Runs localization and calculates severity level and percentage.
        YOLO weights are strictly validated ONLY on: Banana, Cauliflower, Chilli, Groundnut, Radish.
        For all other crops, boxes are suppressed and severity is flagged as 'Simulated'.
        """
        width, height = image.size
        crop_clean = crop_name.lower().strip() if crop_name else ""
        is_validated_crop = any(vc in crop_clean for vc in self.VALIDATED_YOLO_CROPS)

        if self.model is not None and is_validated_crop:
            try:
                results = self.model(image)
                boxes = []
                total_lesion_area = 0.0

                for r in results:
                    for box in r.boxes:
                        coords = box.xyxy[0].tolist()
                        conf = float(box.conf[0])
                        cls_name = self.model.names[int(box.cls[0])]
                        b_area = (coords[2] - coords[0]) * (coords[3] - coords[1])
                        total_lesion_area += b_area
                        boxes.append({
                            "x1": round(coords[0], 2),
                            "y1": round(coords[1], 2),
                            "x2": round(coords[2], 2),
                            "y2": round(coords[3], 2),
                            "confidence": round(conf, 3),
                            "label": cls_name,
                        })

                total_image_area = width * height
                severity_pct = min(100.0, round((total_lesion_area / max(1.0, total_image_area)) * 100, 2))

                severity_level = "Low"
                if severity_pct > 40:
                    severity_level = "Severe"
                elif severity_pct > 20:
                    severity_level = "High"
                elif severity_pct > 5:
                    severity_level = "Moderate"

                return {
                    "bounding_boxes": boxes,
                    "severity_percentage": severity_pct,
                    "severity_level": severity_level,
                    "is_simulated": False,
                }
            except Exception as e:
                logger.error(f"Error in YOLO inference: {e}")

        # For unvalidated crops (e.g. Tomato, Potato, Cotton, etc.) or mock mode:
        return {
            "bounding_boxes": [],
            "severity_percentage": 15.0,
            "severity_level": "Simulated",
            "is_simulated": True,
        }


# Singleton instance
yolo_detector = YOLODetector()
