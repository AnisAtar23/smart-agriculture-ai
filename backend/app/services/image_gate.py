"""
Stage 0 Image Gate & Quality Validation Service (Phase 2 Local Gate)
Governed by project rules:
1. Technical checks: decodes, min dimension, not blurry, not too dark or washed out.
2. Person check: face detection using OpenCV YuNet DNN / Haar Cascade.
   - A face means person/selfie/group photo -> reject immediately with clear plain message.
   - Leaf held in a hand must NOT trigger this.
3. Botanical foliage spectrum: genuine green tissue + Excess Green index (ExG).
   - Yellow clothing, skin tones, walls, paper, documents must NOT pass as foliage.
4. If rejected: STOP immediately. Never forward to any cloud AI service.
"""

import io
import os
import logging
from pathlib import Path
from typing import Dict, Any, List, Tuple
from PIL import Image
import numpy as np
import cv2

logger = logging.getLogger("smart_agriculture.services.image_gate")

YUNET_MODEL_PATH = Path(__file__).resolve().parent.parent.parent / "models" / "face_detection_yunet_2023mar.onnx"

class ImageGateService:
    def __init__(
        self,
        min_dimension: int = 180,
        blur_threshold: float = 60.0,
        min_brightness: float = 35.0,
        max_brightness: float = 230.0,
        min_foliage_ratio: float = 0.05
    ):
        self.min_dimension = min_dimension
        self.blur_threshold = blur_threshold
        self.min_brightness = min_brightness
        self.max_brightness = max_brightness
        self.min_foliage_ratio = min_foliage_ratio
        
        # Initialize Face Detector (YuNet with fallback to Haar Alt2)
        self.yunet_detector = None
        if YUNET_MODEL_PATH.exists():
            try:
                self.yunet_detector = cv2.FaceDetectorYN.create(
                    model=str(YUNET_MODEL_PATH),
                    config="",
                    input_size=(320, 320),
                    score_threshold=0.6,
                    nms_threshold=0.3
                )
                logger.info("ImageGateService: YuNet FaceDetectorYN loaded successfully.")
            except Exception as e:
                logger.warning(f"ImageGateService: Could not initialize YuNet ({e}), using Haar fallback.")
                
        # Haar Cascades for fallback
        self.haar_alt2 = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_alt2.xml")
        self.haar_default = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")
        self.haar_profile = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_profileface.xml")

    def _detect_faces(self, arr_bgr: np.ndarray) -> Tuple[int, float]:
        """
        Detects faces in the image.
        Uses OpenCV YuNet DNN when available, falling back to Haar Cascades + Skin Tone check.
        Returns (face_count, max_face_area_ratio).
        """
        h, w, _ = arr_bgr.shape
        img_area = float(h * w)
        if img_area <= 0:
            return 0, 0.0

        max_area_ratio = 0.0
        face_count = 0

        # 1. Authoritative check with YuNet DNN
        if self.yunet_detector is not None:
            try:
                self.yunet_detector.setInputSize((w, h))
                _, faces = self.yunet_detector.detect(arr_bgr)
                if faces is not None and len(faces) > 0:
                    for f in faces:
                        fw, fh = f[2], f[3]
                        area_ratio = float((fw * fh) / img_area)
                        if area_ratio > max_area_ratio:
                            max_area_ratio = area_ratio
                    face_count = len(faces)
                return face_count, max_area_ratio
            except Exception as e:
                logger.warning(f"YuNet detection error: {e}, falling back to Haar cascade.")

        # 2. Fallback to OpenCV Haar Cascades with Skin Tone Verification
        gray = cv2.cvtColor(arr_bgr, cv2.COLOR_BGR2GRAY)
        ycrcb = cv2.cvtColor(arr_bgr, cv2.COLOR_BGR2YCrCb)
        # Human skin cluster: Cr in [133, 173], Cb in [77, 127]
        skin_mask = (ycrcb[:, :, 1] >= 133) & (ycrcb[:, :, 1] <= 173) & (ycrcb[:, :, 2] >= 77) & (ycrcb[:, :, 2] <= 127)

        for cas in [self.haar_alt2, self.haar_default, self.haar_profile]:
            if cas.empty():
                continue
            detected = cas.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(40, 40))
            if len(detected) > 0:
                for (x, y, fw, fh) in detected:
                    # Verify that candidate box actually contains human skin
                    sub_skin = skin_mask[max(0, y):min(h, y+fh), max(0, x):min(w, x+fw)]
                    if sub_skin.size > 0 and np.mean(sub_skin) >= 0.20:
                        face_count += 1
                        area_ratio = float((fw * fh) / img_area)
                        if area_ratio > max_area_ratio:
                            max_area_ratio = area_ratio
                if face_count > 0:
                    break

        return face_count, max_area_ratio

    def evaluate_image(self, image_bytes: bytes) -> Dict[str, Any]:
        """
        Validates photographic quality, presence of people, and botanical foliage.
        All decisions are local and execute before any cloud service is reached.
        """
        warnings: List[str] = []
        is_acceptable = True
        decision = "accept"
        rejection_reason = None
        is_person = False

        try:
            with Image.open(io.BytesIO(image_bytes)) as pil_img:
                img_rgb = pil_img.convert("RGB")
                width, height = img_rgb.size
                arr_rgb = np.asarray(img_rgb)
                arr_bgr = cv2.cvtColor(arr_rgb, cv2.COLOR_RGB2BGR)
                gray = cv2.cvtColor(arr_bgr, cv2.COLOR_BGR2GRAY)

            # 1. Dimension / Resolution Check
            min_dim = min(width, height)
            if min_dim < self.min_dimension:
                warnings.append("The photo is too small. Please take a closer, clear photo of the leaf.")
                is_acceptable = False
                decision = "ask_better_photo"
                rejection_reason = "too_small"

            # 2. Blur / Noise Check (Laplacian Variance)
            lap_var = float(cv2.Laplacian(gray, cv2.CV_64F).var())
            if lap_var < self.blur_threshold:
                warnings.append("The photo is blurry. Please hold your camera steady and take it again in daylight.")
                is_acceptable = False
                decision = "ask_better_photo"
                rejection_reason = "too_blurry"
            elif lap_var > 8000.0:
                # Artificial noise, TV static, or high-frequency digital artifacts
                warnings.append("The image appears to be digital noise or distorted. Please take a clear photo of a crop leaf.")
                is_acceptable = False
                decision = "reject"
                rejection_reason = "not_a_plant"

            # 3. Brightness / Exposure Check
            mean_brightness = float(np.mean(gray))
            if mean_brightness < self.min_brightness:
                warnings.append("The photo is too dark. Please take it again in brighter daylight.")
                is_acceptable = False
                decision = "ask_better_photo"
                rejection_reason = "too_dark"
            elif mean_brightness > self.max_brightness:
                warnings.append("There is too much glare or bright light. Avoid flash and try soft daylight.")
                is_acceptable = False
                decision = "ask_better_photo"
                rejection_reason = "too_bright"

            # 4. Person & Face Check (Privacy & Integrity Gate)
            face_count, max_face_ratio = self._detect_faces(arr_bgr)
            # A face taking more than 2.0% of the image area indicates a person/selfie/group photo
            if face_count > 0 and max_face_ratio >= 0.02:
                is_person = True
                is_acceptable = False
                decision = "reject"
                rejection_reason = "person_photo"
                warnings.append("Please take a photo of only the plant leaf. Photos containing people cannot be diagnosed.")
                logger.info(f"ImageGateService: Rejected person photo ({face_count} face(s), area ratio: {max_face_ratio:.3f})")

            # 5. Botanical Foliage Spectrum Check
            # Genuine green plant leaf tissue (Hue 30..85 in HSV)
            hsv = cv2.cvtColor(arr_bgr, cv2.COLOR_BGR2HSV)
            mask_green = cv2.inRange(hsv, np.array([28, 30, 20]), np.array([88, 255, 255]))
            green_ratio = float(np.sum(mask_green > 0) / (width * height))

            # Excess Green index (ExG = 2*G - R - B) on saturated botanical tissue
            r_ch = arr_bgr[:, :, 2].astype(np.int16)
            g_ch = arr_bgr[:, :, 1].astype(np.int16)
            b_ch = arr_bgr[:, :, 0].astype(np.int16)
            exg = 2 * g_ch - r_ch - b_ch
            exg_mask = (exg > 25) & (g_ch > r_ch + 15) & (g_ch > b_ch + 15) & (hsv[:, :, 1] > 30)
            exg_ratio = float(np.sum(exg_mask) / (width * height))

            foliage_ratio = max(green_ratio, exg_ratio)

            # If not already rejected as a person photo, check if botanical tissue is present
            if not is_person and foliage_ratio < self.min_foliage_ratio:
                warnings.append("This photo does not appear to show a crop leaf. Please center one plant leaf in daylight.")
                is_acceptable = False
                decision = "reject"
                if rejection_reason is None:
                    rejection_reason = "not_a_plant"

            # 6. Natural Chlorophyll Variance Check (Rejects synthetic green cloth, walls, paper, bottles)
            if is_acceptable and not is_person and green_ratio >= self.min_foliage_ratio:
                green_pixels_h = hsv[:, :, 0][mask_green > 0]
                green_pixels_s = hsv[:, :, 1][mask_green > 0]
                green_pixels_v = hsv[:, :, 2][mask_green > 0]
                if len(green_pixels_h) > 50:
                    h_std = float(np.std(green_pixels_h))
                    s_std = float(np.std(green_pixels_s))
                    v_std = float(np.std(green_pixels_v))
                    # Synthetic dyed items have unnaturally uniform hue (< 1.8) and zero color gradient
                    if h_std < 1.8 and s_std < 12.0 and v_std < 15.0:
                        warnings.append("This photo appears to show a green dyed surface or object, not a plant leaf.")
                        is_acceptable = False
                        decision = "reject"
                        if rejection_reason is None:
                            rejection_reason = "not_a_plant"
                        logger.info(f"ImageGateService: Rejected synthetic green surface (h_std={h_std:.2f}, s_std={s_std:.2f}, v_std={v_std:.2f})")

            return {
                "is_acceptable": is_acceptable,
                "decision": decision,
                "reason": rejection_reason,
                "is_person": is_person,
                "face_count": face_count,
                "max_face_ratio": round(max_face_ratio, 4),
                "quality_warnings": warnings,
                "dimensions": [width, height],
                "laplacian_variance": round(lap_var, 2),
                "mean_brightness": round(mean_brightness, 2),
                "foliage_ratio": round(foliage_ratio, 4),
                "green_ratio": round(green_ratio, 4),
                "exg_ratio": round(exg_ratio, 4),
            }

        except Exception as e:
            logger.error(f"ImageGateService error: {e}", exc_info=True)
            return {
                "is_acceptable": False,
                "decision": "ask_better_photo",
                "reason": "decode_failure",
                "is_person": False,
                "quality_warnings": ["Could not read this photo file. Please upload a standard JPG, PNG, or WEBP."],
                "dimensions": [0, 0],
                "laplacian_variance": 0.0,
                "mean_brightness": 0.0,
                "foliage_ratio": 0.0,
            }

image_gate_service = ImageGateService()
