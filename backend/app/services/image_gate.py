"""
Stage 0 Image Gate & Quality Validation Service (Phase 1.2.A)
Governed by: Phase 1 Recognition Architecture Specification:
- Evaluates:
  1. Blur (Laplacian variance threshold)
  2. Exposure / Lighting (underexposed < 35, overexposed > 230)
  3. Resolution / Minimum Dimension (< 180px)
  4. Botanical Foliage Spectrum Ratio (HSV green/chlorotic/necrotic foliar mask)
- Outputs:
  - is_acceptable: bool
  - quality_warnings: List[str]
  - foliage_ratio: float
  - laplacian_variance: float
  - decision: 'accept' | 'ask_better_photo' | 'route_to_expert'
"""

import io
import logging
from typing import Dict, Any, List, Tuple
from PIL import Image
import numpy as np
import cv2

logger = logging.getLogger("smart_agriculture.services.image_gate")

class ImageGateService:
    def __init__(
        self,
        min_dimension: int = 180,
        blur_threshold: float = 60.0,
        min_brightness: float = 35.0,
        max_brightness: float = 230.0,
        min_foliage_ratio: float = 0.08
    ):
        self.min_dimension = min_dimension
        self.blur_threshold = blur_threshold
        self.min_brightness = min_brightness
        self.max_brightness = max_brightness
        self.min_foliage_ratio = min_foliage_ratio

    def evaluate_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """
        Validates the photographic quality and botanical nature of the uploaded image.
        """
        warnings: List[str] = []
        is_acceptable = True
        decision = "accept"

        try:
            with Image.open(io.BytesIO(image_bytes)) as pil_img:
                img_rgb = pil_img.convert("RGB")
                width, height = img_rgb.size
                arr_rgb = np.asarray(img_rgb)
                arr_bgr = cv2.cvtColor(arr_rgb, cv2.COLOR_RGB2BGR)
                gray = cv2.cvtColor(arr_bgr, cv2.COLOR_BGR2GRAY)

            # 1. Resolution / Dimension Check
            min_dim = min(width, height)
            if min_dim < self.min_dimension:
                warnings.append(f"Low image resolution ({width}x{height}px). Minimum recommended is {self.min_dimension}px.")
                is_acceptable = False

            # 2. Blur Check (Laplacian Variance)
            lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
            if lap_var < self.blur_threshold:
                warnings.append(f"Image appears blurry or out of focus (sharpness index: {lap_var:.1f}). Please hold the camera steady.")
                is_acceptable = False

            # 3. Brightness / Exposure Check
            mean_brightness = float(np.mean(gray))
            if mean_brightness < self.min_brightness:
                warnings.append(f"Image is too dark or heavily shadowed (luminance: {mean_brightness:.1f}/255). Please photograph in brighter lighting.")
                is_acceptable = False
            elif mean_brightness > self.max_brightness:
                warnings.append(f"Image is overexposed or washed out by harsh glare (luminance: {mean_brightness:.1f}/255). Avoid direct camera flash.")
                is_acceptable = False

            # 4. Botanical Foliage Spectrum Ratio
            hsv = cv2.cvtColor(arr_bgr, cv2.COLOR_BGR2HSV)
            # Green / chlorotic foliar tissue
            mask_green = cv2.inRange(hsv, np.array([25, 25, 20]), np.array([85, 255, 255]))
            # Yellow / necrotic lesion tissue
            mask_yellow_brown = cv2.inRange(hsv, np.array([10, 25, 20]), np.array([25, 255, 220]))
            foliage_mask = cv2.bitwise_or(mask_green, mask_yellow_brown)
            foliage_ratio = float(np.sum(foliage_mask > 0) / (width * height))

            if foliage_ratio < self.min_foliage_ratio:
                warnings.append(f"Very low plant foliage detected in frame ({foliage_ratio*100:.1f}%). Ensure a crop leaf or symptomatic plant tissue is centered.")
                is_acceptable = False

            # Decision determination
            if not is_acceptable:
                decision = "ask_better_photo"

            return {
                "is_acceptable": is_acceptable,
                "decision": decision,
                "quality_warnings": warnings,
                "dimensions": [width, height],
                "laplacian_variance": round(lap_var, 2),
                "mean_brightness": round(mean_brightness, 2),
                "foliage_ratio": round(foliage_ratio, 4)
            }

        except Exception as e:
            logger.error(f"ImageGateService error: {e}", exc_info=True)
            return {
                "is_acceptable": True,
                "decision": "accept",
                "quality_warnings": ["Could not parse image quality heuristics; continuing with inference."],
                "dimensions": [0, 0],
                "laplacian_variance": 0.0,
                "mean_brightness": 0.0,
                "foliage_ratio": 0.0
            }


# Global singleton instance
image_gate_service = ImageGateService()
