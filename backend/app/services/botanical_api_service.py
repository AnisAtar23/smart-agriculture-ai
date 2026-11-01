import logging
import io
import requests
from typing import Dict, Any, Optional, List
from PIL import Image
from app.core.config import settings

logger = logging.getLogger("smart_agriculture.services.botanical_api")


class BotanicalApiService:
    """
    Integrates:
    1. PlantNet API: AI visual identification of plant species, genus, family, and common names.
    2. Perenual API: Comprehensive pest & disease knowledge base, symptoms, host crops, and ICAR-aligned solutions.
    """

    def __init__(self):
        self.plantnet_key = getattr(settings, "PLANTNET_API_KEY", "")
        self.plantnet_url = getattr(settings, "PLANTNET_BASE_URL", "https://my-api.plantnet.org/v2/identify")
        self.perenual_key = getattr(settings, "PERENUAL_API_KEY", "")
        self.perenual_url = getattr(settings, "PERENUAL_BASE_URL", "https://perenual.com/api")
        self._perenual_cache: Dict[str, Any] = {}

    def identify_species(self, image_bytes: bytes) -> Optional[Dict[str, Any]]:
        """
        Sends image to PlantNet API to identify the crop/plant species.
        Returns:
            {
                "common_name": "Tomato",
                "scientific_name": "Solanum lycopersicum L.",
                "family": "Solanaceae",
                "genus": "Solanum",
                "score": 0.92
            }
        """
        if not self.plantnet_key:
            return None

        try:
            with Image.open(io.BytesIO(image_bytes)) as img:
                img_rgb = img.convert("RGB")
                img_rgb.thumbnail((800, 800))
                buf = io.BytesIO()
                img_rgb.save(buf, format="JPEG", quality=85)
                compressed_bytes = buf.getvalue()

            files = [("images", ("leaf.jpg", compressed_bytes, "image/jpeg"))]
            data = {"organs": ["leaf"]}
            params = {"api-key": self.plantnet_key}

            resp = requests.post(
                f"{self.plantnet_url}/all",
                params=params,
                files=files,
                data=data,
                timeout=8,
            )

            if resp.status_code == 200:
                result_data = resp.json()
                results = result_data.get("results", [])
                if results:
                    top = results[0]
                    species_info = top.get("species", {})
                    common_names = species_info.get("commonNames", [])
                    common_name = common_names[0] if common_names else species_info.get("scientificNameWithoutAuthor", "Vegetable Crop")
                    scientific_name = species_info.get("scientificName", "")
                    family = species_info.get("family", {}).get("scientificNameWithoutAuthor", "")
                    genus = species_info.get("genus", {}).get("scientificNameWithoutAuthor", "")
                    score = float(top.get("score", 0.0))

                    candidates = []
                    has_sorghum = False
                    for r in results[:5]:
                        sp = r.get("species", {})
                        comm = sp.get("commonNames", [])
                        c_name = comm[0] if comm else sp.get("scientificNameWithoutAuthor", "")
                        s_name = sp.get("scientificNameWithoutAuthor", "")
                        sc = float(r.get("score", 0.0))
                        candidates.append({
                            "common_name": c_name,
                            "scientific_name": s_name,
                            "score": sc,
                        })
                        if "sorghum" in s_name.lower() or "sorghum" in c_name.lower():
                            has_sorghum = True

                    logger.info(f"PlantNet identified: {common_name} ({scientific_name}) with score {score:.4f}, has_sorghum={has_sorghum}")
                    return {
                        "common_name": common_name,
                        "scientific_name": scientific_name,
                        "family": family,
                        "genus": genus,
                        "score": score,
                        "candidates": candidates,
                        "has_sorghum": has_sorghum,
                    }
            else:
                logger.warning(f"PlantNet API returned {resp.status_code}: {resp.text[:200]}")
        except Exception as e:
            logger.warning(f"PlantNet API request failed: {e}")

        return None

    def query_disease_treatment(self, disease_name: str, crop_name: Optional[str] = None) -> Optional[Dict[str, Any]]:
        """
        Queries Perenual API for verified disease etiology, symptoms, host crops, and clinical solutions.
        """
        if not self.perenual_key or not disease_name:
            return None

        cache_key = f"{disease_name}_{crop_name}".lower()
        if cache_key in self._perenual_cache:
            return self._perenual_cache[cache_key]

        keywords = disease_name.split("(")[0].strip()
        search_terms = [keywords]
        if "blight" in keywords.lower():
            search_terms.append("blight")
        elif "spot" in keywords.lower():
            search_terms.append("leaf spot")
        elif "rot" in keywords.lower():
            search_terms.append("rot")
        elif "pest" in keywords.lower() or "chewing" in keywords.lower():
            search_terms.append("pest")

        for term in search_terms:
            try:
                resp = requests.get(
                    f"{self.perenual_url}/pest-disease-list",
                    params={"key": self.perenual_key, "q": term},
                    timeout=8,
                )
                if resp.status_code == 200:
                    data = resp.json()
                    items = data.get("data", [])
                    if items:
                        matched_item = None
                        crop_lower = (crop_name or "").lower()

                        for item in items:
                            hosts = [h.lower() for h in item.get("host", [])]
                            if any(crop_lower in h for h in hosts):
                                matched_item = item
                                break

                        if not matched_item:
                            matched_item = items[0]

                        solution_list = matched_item.get("solution", [])
                        solutions_text = []
                        if isinstance(solution_list, list):
                            for s in solution_list:
                                if isinstance(s, dict):
                                    subtitle = s.get("subtitle", "").strip()
                                    desc = s.get("description", "").strip()
                                    if subtitle and desc:
                                        solutions_text.append(f"{subtitle}: {desc}")
                                    elif desc:
                                        solutions_text.append(desc)
                                elif isinstance(s, str):
                                    solutions_text.append(s)

                        combined_treatment = " ".join(solutions_text).replace("\t", " ").replace("\n", " ")
                        if len(combined_treatment) > 350:
                            combined_treatment = combined_treatment[:347] + "..."

                        result = {
                            "common_name": matched_item.get("common_name"),
                            "scientific_name": matched_item.get("scientific_name"),
                            "host": matched_item.get("host", []),
                            "treatment": combined_treatment if combined_treatment else None,
                        }
                        self._perenual_cache[cache_key] = result
                        return result
            except Exception as e:
                logger.warning(f"Perenual API request failed for '{term}': {e}")

        return None


botanical_api_service = BotanicalApiService()
