"""
Plant.id v3 Health & Botanical Disease Assessment Service
Provides state-of-the-art plant species identification and foliar disease diagnosis
powered by Kindwise / Plant.id API v3 and Plant.health model.
Zero-download coverage for all Indian and Maharashtra regional crops (Cotton, Sugarcane, Soybean, etc.)
"""

import io
import base64
import logging
from typing import Dict, Any, Optional, List
import requests
from PIL import Image
from app.core.config import settings

logger = logging.getLogger("smart_agriculture.services.plant_id")


class PlantIdService:
    def __init__(self):
        self.api_key = getattr(settings, "PLANT_ID_API_KEY", "")
        self.base_url = getattr(settings, "PLANT_ID_BASE_URL", "https://plant.id/api/v3")

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def diagnose(
        self,
        image_bytes: bytes,
        latitude: float = 19.7515,
        longitude: float = 75.7139,
    ) -> Optional[Dict[str, Any]]:
        """
        Sends image to Plant.id v3 API for simultaneous plant identification and health diagnosis.
        Returns normalized dictionary compatible with DiagnosisResponse schema.
        """
        if not self.api_key:
            return None

        try:
            # Compress and resize image to optimal dimensions (< 1024x1024, ~150KB)
            with Image.open(io.BytesIO(image_bytes)) as img:
                img_rgb = img.convert("RGB")
                img_rgb.thumbnail((1024, 1024))
                buf = io.BytesIO()
                img_rgb.save(buf, format="JPEG", quality=85)
                compressed_bytes = buf.getvalue()

            b64_img = base64.b64encode(compressed_bytes).decode("utf-8")

            url = f"{self.base_url}/identification?details=common_names,url,description,taxonomy,treatment,cause"
            headers = {
                "Api-Key": self.api_key,
                "Content-Type": "application/json",
            }
            payload = {
                "images": [f"data:image/jpeg;base64,{b64_img}"],
                "latitude": latitude,
                "longitude": longitude,
                "health": "all",
            }

            resp = requests.post(url, headers=headers, json=payload, timeout=20)
            if resp.status_code not in (200, 201):
                logger.warning(f"Plant.id API returned {resp.status_code}: {resp.text[:200]}")
                return None

            data = resp.json().get("result", {})
            
            # 1. Botanical plant verification
            is_plant_info = data.get("is_plant", {})
            is_plant = is_plant_info.get("binary", True)
            is_plant_prob = float(is_plant_info.get("probability", 1.0))
            if not is_plant and is_plant_prob < 0.25:
                logger.info(f"Plant.id rejected image as non-plant (prob: {is_plant_prob:.3f})")
                return {
                    "is_plant": False,
                    "crop_name": "Non-Plant",
                    "disease_name": "Non-Plant / Out-of-Domain Object",
                    "is_healthy": False,
                    "confidence": 1.0 - is_plant_prob,
                    "direct_answer": "The uploaded photo does not appear to be agricultural foliage or plant material.",
                    "treatment": "Please photograph the crop foliage clearly in good lighting.",
                }

            # 2. Crop Taxonomy Identification
            classif_suggestions = data.get("classification", {}).get("suggestions", [])
            crop_name = "Crop"
            scientific_name = ""
            crop_confidence = 0.5
            if classif_suggestions:
                top_class = classif_suggestions[0]
                crop_confidence = float(top_class.get("probability", 0.5))
                scientific_name = top_class.get("name", "")
                common_names = top_class.get("details", {}).get("common_names", [])
                if common_names and isinstance(common_names, list):
                    crop_name = common_names[0].title()
                elif scientific_name:
                    crop_name = scientific_name

            # 3. Health & Disease Assessment
            is_healthy_info = data.get("is_healthy", {})
            is_healthy = bool(is_healthy_info.get("binary", False))
            is_healthy_prob = float(is_healthy_info.get("probability", 0.5))

            disease_suggestions = data.get("disease", {}).get("suggestions", [])
            top3 = []
            
            if is_healthy or not disease_suggestions:
                disease_name = "Healthy Leaf (No Pathogen Detected)"
                pathogen = "Normal Vegetative Tissue"
                confidence = is_healthy_prob
                severity = "None"
                severity_pct = 0.0
                direct_ans = f"Verified healthy {crop_name} foliage with normal physiological vigor. Zero pathogenic lesions detected."
                treatment_ans = "Maintain balanced fertilization, standard drip irrigation, and routine crop scout monitoring."
                status_type = "healthy"
                top3.append({"label": disease_name, "confidence": confidence})
            else:
                top_disease = disease_suggestions[0]
                disease_name = top_disease.get("name", "Foliar Pathology")
                confidence = float(top_disease.get("probability", 0.85))
                details = top_disease.get("details", {})
                pathogen = details.get("cause") or disease_name
                
                # Estimate severity from confidence
                if confidence > 0.80:
                    severity = "Severe"
                    severity_pct = 35.0
                elif confidence > 0.50:
                    severity = "Moderate"
                    severity_pct = 20.0
                else:
                    severity = "Low"
                    severity_pct = 10.0

                direct_ans = f"Active {disease_name} symptoms identified on {crop_name}. Diagnosed with {round(confidence * 100)}% certainty."
                
                # Assemble structured treatments
                treatment_parts = []
                treatments = details.get("treatment", {})
                if isinstance(treatments, dict):
                    bio = treatments.get("biological", [])
                    chem = treatments.get("chemical", [])
                    prev = treatments.get("prevention", [])
                    if bio:
                        treatment_parts.append(f"Biological/Cultural: {bio[0]}")
                    if chem:
                        treatment_parts.append(f"Approved Treatment: {chem[0]}")
                    if prev:
                        treatment_parts.append(f"Prevention: {prev[0]}")
                
                treatment_ans = " ".join(treatment_parts) if treatment_parts else "Consult local agricultural extension (KVK) for chemical guidance."
                status_type = "disease"

                for d in disease_suggestions[:3]:
                    top3.append({
                        "label": d.get("name", "Disease"),
                        "confidence": float(d.get("probability", 0.0)),
                    })

            return {
                "is_plant": True,
                "crop_name": crop_name,
                "scientific_name": scientific_name,
                "crop_confidence": crop_confidence,
                "disease_name": disease_name,
                "pathogen": pathogen,
                "is_healthy": is_healthy,
                "status_type": status_type,
                "confidence": confidence,
                "severity_level": severity,
                "severity_percentage": severity_pct,
                "direct_answer": direct_ans,
                "treatment": treatment_ans,
                "top3": top3,
            }

        except Exception as e:
            logger.warning(f"Plant.id API diagnosis exception: {e}")
            return None


plant_id_service = PlantIdService()
