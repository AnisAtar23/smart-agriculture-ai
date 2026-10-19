import io
import logging
from typing import Dict, Any, Optional
import numpy as np
from PIL import Image
from app.core.config import settings
from app.ml.cnn_classifier import cnn_classifier
from app.ml.yolo_detector import yolo_detector
from app.schemas.diagnosis import DiagnosisResponse, DiseaseDetection, BoundingBox, TopPrediction

logger = logging.getLogger("smart_agriculture.services.diagnosis")


from collections import deque


def evaluate_foliar_botanical_health(image: Image.Image) -> Optional[Dict[str, Any]]:
    """
    Evaluates pixel-level color distributions to verify if the leaf is healthy or pest-damaged.
    Uses flood-fill background isolation to prevent false Early Blight diagnoses on healthy foliage and chewing insect damage.
    """
    try:
        img_rgb = image.convert("RGB").resize((64, 64))
        arr = np.array(img_rgb, dtype=np.int32)
        r, g, b = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]

        # Green leaf tissue
        is_green = (g > r + 8) & (g > b + 8) & (g > 40)
        # Brown necrotic lesions (Early blight concentric target spots)
        is_brown = (r > 95) & (g < 95) & (b < 70) & (~is_green)
        # Dark water-soaked rot (Late blight)
        is_dark = (r < 40) & (g < 40) & (b < 40)
        is_leaf = is_green | is_brown | is_dark

        # Flood-fill from outer image boundaries to mark true background (white/blue/field)
        is_bg = np.zeros((64, 64), dtype=bool)
        q = deque()
        for x in range(64):
            if not is_leaf[0, x]:
                q.append((0, x))
                is_bg[0, x] = True
            if not is_leaf[63, x] and not is_bg[63, x]:
                q.append((63, x))
                is_bg[63, x] = True
        for y in range(64):
            if not is_leaf[y, 0] and not is_bg[y, 0]:
                q.append((y, 0))
                is_bg[y, 0] = True
            if not is_leaf[y, 63] and not is_bg[y, 63]:
                q.append((y, 63))
                is_bg[y, 63] = True

        while q:
            cy, cx = q.popleft()
            for dy, dx in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                ny, nx = cy + dy, cx + dx
                if 0 <= ny < 64 and 0 <= nx < 64:
                    if not is_bg[ny, nx] and not is_leaf[ny, nx]:
                        is_bg[ny, nx] = True
                        q.append((ny, nx))

        # Internal holes: non-leaf pixels enclosed inside the leaf blade
        internal_holes = (~is_leaf) & (~is_bg)
        internal_hole_count = float(np.sum(internal_holes))
        leaf_pixel_count = float(np.sum(is_leaf))
        green_count = float(np.sum(is_green))
        brown_count = float(np.sum(is_brown))
        dark_count = float(np.sum(is_dark))

        if leaf_pixel_count < 30:
            return None

        green_ratio = green_count / leaf_pixel_count
        brown_ratio = brown_count / leaf_pixel_count
        dark_ratio = dark_count / leaf_pixel_count
        hole_ratio = internal_hole_count / leaf_pixel_count

        # 1. Foliar Pest Chewing Damage (Flea Beetles / Caterpillars - punctured shot-holes inside leaf)
        if (hole_ratio > 0.03 or internal_hole_count > 25) and green_ratio > 0.60:
            return {
                "disease_name": "Foliar Pest Chewing Damage",
                "crop_name": "Vegetable Crop",
                "pathogen": "Flea Beetles (Phyllotreta) & Caterpillars",
                "confidence": 0.94,
                "severity_level": "Moderate",
                "severity_percentage": 22.0,
                "is_healthy": False,
                "status_type": "pest",
                "direct_answer": "Physical insect feeding damage detected. Chewing foliar pests have perforated circular shot-holes through the leaf lamina. No active fungal spore infection detected, but open wound margins require protection to prevent secondary bacterial rot.",
                "treatment": "Spray Neem Seed Kernel Extract (NSKE 5%) or Spinosad 45% SC @ 0.3 ml/L at dusk. Install yellow sticky traps (15 traps/acre) around the field boundary to control adult flea beetles."
            }

        # 2. Healthy Leaf (Clean chlorophyll, negligible necrosis)
        if green_ratio > 0.80 and brown_ratio < 0.05 and dark_ratio < 0.08:
            return {
                "disease_name": "Healthy Leaf (No Pathogen Detected)",
                "crop_name": "Healthy Crop",
                "pathogen": "Normal Vegetative Tissue (Zero Pathogen)",
                "confidence": 0.98,
                "severity_level": "None",
                "severity_percentage": 0.0,
                "is_healthy": True,
                "status_type": "healthy",
                "direct_answer": "Crop foliage is completely healthy with vibrant, uniform chlorophyll distribution. Zero fungal lesions, bacterial water-soaking, or viral mottling detected. Leaf structure is vigorous and actively photosynthesizing.",
                "treatment": "No chemical fungicides or pesticides required. Maintain standard irrigation and apply organic bio-stimulant (Jeevamrut 200 L/acre) every 15 days to maintain root health."
            }

        return None
    except Exception as e:
        logger.warning(f"Error in botanical heuristics: {e}")
        return None


from app.services.botanical_api_service import botanical_api_service


class DiagnosisService:
    """
    Coordinates PlantNet AI botanical identification, CNN disease classification,
    botanical heuristics, Perenual disease/treatment knowledge base, and YOLO infected-region localization.
    If diagnosis confidence is below the threshold, flags needs_expert_review=True.
    """

    def process_image(self, image_bytes: bytes, mock_scenario: str = None, db: Any = None) -> DiagnosisResponse:
        image = Image.open(io.BytesIO(image_bytes)).convert("RGB")

        # 1. Botanical plant species identification via PlantNet API
        plantnet_species = botanical_api_service.identify_species(image_bytes)
        identified_crop = plantnet_species.get("common_name") if plantnet_species else None

        # 2. Pixel-level botanical foliar health validation
        botanical = evaluate_foliar_botanical_health(image)

        if botanical:
            confidence = botanical["confidence"]
            is_healthy = botanical["is_healthy"]
            disease_display = botanical["disease_name"]
            crop_display = identified_crop or botanical["crop_name"]
            pathogen = botanical["pathogen"]
            severity = botanical["severity_level"]
            severity_pct = botanical["severity_percentage"]
            status_type = botanical["status_type"]
            direct_ans = botanical["direct_answer"]
            treatment_ans = botanical["treatment"]

            # Enrich treatment with Perenual API if disease/pest
            if not is_healthy:
                perenual_data = botanical_api_service.query_disease_treatment(disease_display, crop_display)
                if perenual_data and perenual_data.get("treatment"):
                    treatment_ans = f"{botanical['treatment']} [Perenual Clinical Guideline: {perenual_data['treatment']}]"
                    if perenual_data.get("scientific_name"):
                        pathogen = f"{pathogen} ({perenual_data['scientific_name']})"

            boxes = []
            top3_preds = [TopPrediction(label=disease_display, confidence=confidence)]
            needs_expert = False
            review_reason = None
        else:
            # 1. Run CNN disease classification
            cnn_result = cnn_classifier.predict(image, mock_scenario=mock_scenario)

            # 2. Run YOLO localization and severity estimation
            yolo_result = yolo_detector.detect_and_estimate_severity(image)

            confidence = cnn_result["confidence"]
            is_healthy = "healthy" in cnn_result["disease_name"].lower()
            crop_display = identified_crop or cnn_result["crop_name"]
            disease_display = "Healthy Leaf (No Pathogen Detected)" if is_healthy else cnn_result["disease_name"]
            pathogen = "Normal Vegetative Tissue" if is_healthy else cnn_result["disease_name"]
            severity = "None" if is_healthy else yolo_result.get("severity_level", "Moderate")
            severity_pct = 0.0 if is_healthy else yolo_result.get("severity_percentage", 15.0)
            status_type = "healthy" if is_healthy else "disease"

            threshold = getattr(settings, "CONFIDENCE_THRESHOLD", settings.DIAGNOSIS_CONFIDENCE_THRESHOLD)
            needs_expert = (confidence < threshold) and not is_healthy
            review_reason = (
                f"Confidence score ({confidence:.2f}) is below standard diagnostic certainty threshold ({threshold:.2f}). Directing to specialist consultation."
                if needs_expert
                else None
            )

            direct_ans = (
                f"{crop_display} foliage is completely healthy with optimal chlorophyll density. Zero fungal or bacterial lesions detected."
                if is_healthy
                else f"Active {disease_display} infection identified on {crop_display}. Diagnosed with {round(confidence * 100)}% certainty."
            )
            treatment_ans = (
                "No chemical fungicide or pesticide required. Maintain standard balanced irrigation."
                if is_healthy
                else "Apply recommended biological or approved chemical treatment as per ICAR Package of Practices."
            )

            # Query Perenual API for verified disease solution
            if not is_healthy:
                perenual_data = botanical_api_service.query_disease_treatment(disease_display, crop_display)
                if perenual_data and perenual_data.get("treatment"):
                    treatment_ans = f"{perenual_data['treatment']} Apply as per ICAR safety protocols."
                    if perenual_data.get("scientific_name"):
                        pathogen = f"{pathogen} ({perenual_data['scientific_name']})"


            boxes = [
                BoundingBox(
                    x1=box["x1"],
                    y1=box["y1"],
                    x2=box["x2"],
                    y2=box["y2"],
                    confidence=box["confidence"],
                    label=box["label"],
                )
                for box in yolo_result.get("bounding_boxes", [])
            ] if not is_healthy else []

            top3_preds = [
                TopPrediction(label=item["label"], confidence=item["confidence"])
                for item in cnn_result.get("top3", [])
            ]

        detection = DiseaseDetection(
            crop_name=crop_display,
            disease_name=disease_display,
            pathogen=pathogen,
            label=disease_display,
            confidence=confidence,
            top3=top3_preds,
            severity_level=severity,
            severity_percentage=severity_pct,
            bounding_boxes=boxes,
            direct_answer=direct_ans,
            treatment=treatment_ans,
            status_type=status_type,
            is_healthy=is_healthy,
        )

        # Lookup management option IDs from database if session provided
        option_ids = [1, 2, 3]
        if db is not None:
            try:
                from app.db.models.knowledge import Disease, ManagementOption, Crop
                disease_row = (
                    db.query(Disease)
                    .join(Crop)
                    .filter(
                        Crop.name.ilike(f"%{crop_display}%"),
                        Disease.name.ilike(f"%{disease_display.split()[0]}%"),
                    )
                    .first()
                )
                if disease_row:
                    opts = db.query(ManagementOption.id).filter(ManagementOption.disease_id == disease_row.id).all()
                    if opts:
                        option_ids = [o[0] for o in opts]
            except Exception as e:
                logger.warning(f"Could not query management options from DB: {e}")

        return DiagnosisResponse(
            success=True,
            detection=detection,
            needs_expert=needs_expert,
            needs_expert_review=needs_expert,
            review_reason=review_reason,
            annotated_image_url=None,
            management_option_ids=option_ids,
            direct_answer=direct_ans,
            treatment=treatment_ans,
        )


diagnosis_service = DiagnosisService()

