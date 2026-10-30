import os
import json
import logging
import threading
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from PIL import Image

import torch
import torch.nn as nn
from torchvision import models, transforms

from app.core.config import settings

logger = logging.getLogger("smart_agriculture.ml.multihead")


class MultiHeadClassifier:
    """
    Stage 1 Crop Identification & Stage 2 Crop-Specific Disease Classifier Heads.
    Governed by: Phase 1 Recognition Accuracy Architecture.

    Pipeline:
    1. Stage 1: MobileNetV3-Large Crop Identification Backbone (12 classes)
    2. Stage 2: ResNet-50 Disease Heads for Tomato, Potato, Pepper, Cotton, Sugarcane
    3. Temperature Scaling: Calibrated posterior probabilities (T > 0)
    4. Decision: Margin (top1 - top2) and Entropy thresholding
    """

    SUPPORTED_OFFLINE_CROPS = ["tomato", "potato", "pepper", "cotton", "sugarcane"]

    def __init__(
        self,
        base_models_dir: Optional[str] = None,
        device: Optional[str] = None,
    ):
        # Base models path: backend/models/
        if base_models_dir:
            self.models_dir = Path(base_models_dir)
        else:
            # Default to backend/models relative to current file
            self.models_dir = Path(__file__).resolve().parent.parent.parent / "models"

        # Determine compute device: GPU if available, otherwise CPU
        req_device = device or getattr(settings, "DEVICE", "cuda")
        if req_device == "cuda" and torch.cuda.is_available():
            self.device = torch.device("cuda")
        else:
            self.device = torch.device("cpu")

        # Mock toggle: check USE_MOCK_CNN first, fallback to USE_MOCK_MODELS
        self.use_mock = getattr(settings, "USE_MOCK_CNN", settings.USE_MOCK_MODELS)

        # Standard ImageNet normalization transform
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ])

        # Stage 1 Crop ID Backbone
        self.stage1_model: Optional[nn.Module] = None
        self.stage1_classes: Dict[int, str] = {}
        self.stage1_loaded = False

        # Stage 2 Disease Heads: crop_name -> {"model": nn.Module, "classes": dict, "temperature": float}
        self.stage2_heads: Dict[str, Dict[str, Any]] = {}
        self._lock = threading.Lock()

    def get_stage1_backbone(self) -> Optional[Tuple[nn.Module, Dict[int, str]]]:
        """Lazily loads Stage 1 MobileNetV3 Crop Identification backbone in a thread-safe manner."""
        with self._lock:
            if self.stage1_loaded and self.stage1_model is not None:
                return self.stage1_model, self.stage1_classes

            if self.use_mock:
                self.stage1_classes = {
                    0: "Tomato", 1: "Potato", 2: "Pepper", 3: "Rice", 4: "Banana",
                    5: "Corn", 6: "Grape", 7: "Mango", 8: "Orange", 9: "Apple",
                    10: "other_crop", 11: "non_plant_ood"
                }
                self.stage1_loaded = True
                return None, self.stage1_classes

            s1_dir = self.models_dir / "stage1_crop_id" / "mobilenetv3" / "v1"
            chk_path = s1_dir / "best_model.pt"
            cmap_path = s1_dir / "class_to_idx.json"

            if not chk_path.exists() or not cmap_path.exists():
                logger.warning(f"Stage 1 Crop ID model not found at {chk_path}. Offline crop ID unavailable.")
                return None

            try:
                with open(cmap_path, "r", encoding="utf-8") as f:
                    class_to_idx = json.load(f)
                self.stage1_classes = {int(idx): name for name, idx in class_to_idx.items()}
                num_classes = len(self.stage1_classes)

                model = models.mobilenet_v3_large(weights=None)
                in_features = model.classifier[0].in_features
                model.classifier = nn.Sequential(
                    nn.Linear(in_features, 1024),
                    nn.Hardswish(),
                    nn.Dropout(p=0.2),
                    nn.Linear(1024, num_classes),
                )

                checkpoint = torch.load(chk_path, map_location="cpu", weights_only=False)
                state_dict = checkpoint.get("model_state_dict", checkpoint)
                model.load_state_dict(state_dict)
                model.to(self.device)
                model.eval()

                self.stage1_model = model
                self.stage1_loaded = True
                logger.info(f"Loaded Stage 1 Crop ID Backbone ({num_classes} classes) on {self.device}")
                return self.stage1_model, self.stage1_classes
            except Exception as e:
                logger.error(f"Failed to load Stage 1 Crop ID model: {e}", exc_info=True)
                return None

    def _normalize_crop_key(self, crop_name: Optional[str]) -> Optional[str]:
        if not crop_name:
            return None
        clean = crop_name.lower().strip()
        if "pepper" in clean or "chilli" in clean or "chili" in clean:
            return "pepper"
        elif "tomato" in clean:
            return "tomato"
        elif "potato" in clean:
            return "potato"
        elif "cotton" in clean:
            return "cotton"
        elif "sugarcane" in clean or "cane" in clean:
            return "sugarcane"
        return None

    def get_stage2_head(self, crop: str) -> Optional[Dict[str, Any]]:
        """Lazily loads and caches the Stage 2 ResNet-50 head for the requested crop in a thread-safe manner."""
        crop_clean = self._normalize_crop_key(crop)
        if not crop_clean:
            return None

        with self._lock:
            # Return cached head if already loaded
            if crop_clean in self.stage2_heads:
                return self.stage2_heads[crop_clean]

            head_dir = self.models_dir / "stage2_disease" / crop_clean / "v1"
            chk_path = head_dir / "best_model.pt"
            cmap_path = head_dir / "class_to_idx.json"
            calib_path = head_dir / "temperature_calibration.json"

            if not chk_path.exists() or not cmap_path.exists():
                logger.warning(f"Stage 2 head for '{crop_clean}' not found at {chk_path}.")
                return None

            try:
                with open(cmap_path, "r", encoding="utf-8") as f:
                    class_to_idx = json.load(f)
                idx_to_class = {int(idx): name for name, idx in class_to_idx.items()}
                num_classes = len(idx_to_class)

                temperature = 1.0
                if calib_path.exists():
                    with open(calib_path, "r", encoding="utf-8") as f:
                        calib_data = json.load(f)
                        temperature = float(calib_data.get("temperature", 1.0))

                model = models.resnet50(weights=None)
                in_features = model.fc.in_features
                model.fc = nn.Sequential(
                    nn.Dropout(p=0.3),
                    nn.Linear(in_features, num_classes),
                )

                checkpoint = torch.load(chk_path, map_location="cpu", weights_only=False)
                state_dict = checkpoint.get("model_state_dict", checkpoint)
                model.load_state_dict(state_dict)
                model.to(self.device)
                model.eval()

                head_info = {
                    "model": model,
                    "classes": idx_to_class,
                    "num_classes": num_classes,
                    "temperature": temperature,
                }
                self.stage2_heads[crop_clean] = head_info
                logger.info(
                    f"Lazily loaded Stage 2 {crop_clean.capitalize()} Disease Head ({num_classes} classes, T={temperature:.4f}) on {self.device}"
                )
                return head_info
            except Exception as e:
                logger.error(f"Failed to load Stage 2 head for '{crop_clean}': {e}", exc_info=True)
                return None

    def _forward_pass(self, model: nn.Module, image: Image.Image) -> torch.Tensor:
        """
        Executes model forward pass with CUDA OOM protection and automatic CPU fallback.
        """
        if image.mode != "RGB":
            image = image.convert("RGB")

        dev = self.device
        try:
            tensor = self.transform(image).unsqueeze(0).to(dev)
            with torch.no_grad():
                return model(tensor)
        except (torch.cuda.OutOfMemoryError, RuntimeError) as e:
            if "out of memory" in str(e).lower() and dev.type == "cuda":
                logger.warning("CUDA Out-Of-Memory encountered during inference. Purging GPU cache and falling back to CPU.")
                torch.cuda.empty_cache()
                cpu_dev = torch.device("cpu")
                model.to(cpu_dev)
                tensor = self.transform(image).unsqueeze(0).to(cpu_dev)
                with torch.no_grad():
                    logits = model(tensor)
                self.device = cpu_dev
                return logits
            raise

    def is_crop_supported_offline(self, crop_name: Optional[str]) -> bool:
        """Returns True if crop has a trained offline Stage 2 disease head."""
        crop_clean = self._normalize_crop_key(crop_name)
        if not crop_clean:
            return False
        # Check if already loaded or on disk
        if crop_clean in self.stage2_heads:
            return True
        chk_path = self.models_dir / "stage2_disease" / crop_clean / "v1" / "best_model.pt"
        return chk_path.exists()

    def predict_crop(self, image: Image.Image) -> Dict[str, Any]:
        """
        Runs Stage 1 Crop Identification.
        Returns:
            {
                "crop_name": str,
                "crop_confidence": float,
                "is_non_plant": bool,
                "top3": [{"label": str, "confidence": float}]
            }
        """
        stage1_res = self.get_stage1_backbone()
        if not stage1_res or stage1_res[0] is None:
            if self.use_mock:
                return {
                    "crop_name": "Tomato",
                    "crop_confidence": 0.98,
                    "is_non_plant": False,
                    "top3": [{"label": "Tomato", "confidence": 0.98}],
                }
            return {
                "crop_name": "Unknown",
                "crop_confidence": 0.0,
                "is_non_plant": False,
                "top3": [],
            }

        model, classes = stage1_res

        try:
            logits = self._forward_pass(model, image)
            probs = torch.softmax(logits, dim=1)[0]

            k = min(3, len(classes))
            top_probs, top_indices = torch.topk(probs, k=k)

            top3 = []
            for p, idx in zip(top_probs, top_indices):
                lbl = classes.get(idx.item(), f"Crop_{idx.item()}")
                top3.append({
                    "label": lbl,
                    "confidence": round(float(p.item()), 4),
                })

            top1_crop = top3[0]["label"]
            top1_conf = top3[0]["confidence"]
            is_non_plant = top1_crop == "non_plant_ood" and top1_conf >= 0.65

            return {
                "crop_name": top1_crop,
                "crop_confidence": top1_conf,
                "is_non_plant": is_non_plant,
                "top3": top3,
            }
        except Exception as e:
            logger.error(f"Stage 1 Crop ID prediction failed: {e}", exc_info=True)
            return {
                "crop_name": "Unknown",
                "crop_confidence": 0.0,
                "is_non_plant": False,
                "top3": [],
            }

    def predict_disease(self, image: Image.Image, crop: str) -> Optional[Dict[str, Any]]:
        """
        Runs Stage 2 Crop-Specific Disease Head with Temperature Scaling.
        Calculates:
        - Calibrated probabilities: softmax(logits / T)
        - Decision Margin: top1 - top2
        - Normalized Entropy: -sum(p log p) / log(K)
        - Confidence thresholding: decision = 'accept' | 'route_to_expert'
        """
        clean_crop = crop.lower().strip()
        if "pepper" in clean_crop or "chilli" in clean_crop:
            clean_crop = "pepper"
        elif "tomato" in clean_crop:
            clean_crop = "tomato"
        elif "potato" in clean_crop:
            clean_crop = "potato"
        elif "cotton" in clean_crop:
            clean_crop = "cotton"
        elif "sugarcane" in clean_crop:
            clean_crop = "sugarcane"

        head_info = self.get_stage2_head(clean_crop)
        if not head_info:
            return None

        model: nn.Module = head_info["model"]
        classes: Dict[int, str] = head_info["classes"]
        num_classes = head_info["num_classes"]
        temperature = head_info["temperature"]

        try:
            raw_logits = self._forward_pass(model, image)
            # Calibrated posterior probabilities via Temperature Scaling
            calibrated_logits = raw_logits / max(temperature, 1e-4)
            probs = torch.softmax(calibrated_logits, dim=1)[0]

            k = min(3, num_classes)
            top_probs, top_indices = torch.topk(probs, k=k)

            top3 = []
            for p, idx in zip(top_probs, top_indices):
                lbl = classes.get(idx.item(), f"Class_{idx.item()}")
                top3.append({
                    "label": lbl,
                    "confidence": round(float(p.item()), 4),
                })

            top1_label = top3[0]["label"]
            top1_conf = top3[0]["confidence"]
            top2_conf = top3[1]["confidence"] if len(top3) > 1 else 0.0

            # Margin and Entropy
            margin = round(top1_conf - top2_conf, 4)
            p_clamped = torch.clamp(probs, min=1e-8)
            entropy = -float(torch.sum(p_clamped * torch.log(p_clamped)).item())
            norm_entropy = round(entropy / max(torch.log(torch.tensor(float(num_classes))).item(), 1e-4), 4)

            # Clean disease & crop display strings
            is_healthy = "healthy" in top1_label.lower()
            disease_name = self._format_disease_name(top1_label, clean_crop)

            # Confidence & Decision rules
            threshold = getattr(settings, "CONFIDENCE_THRESHOLD", settings.DIAGNOSIS_CONFIDENCE_THRESHOLD)
            needs_expert = top1_conf < threshold or margin < 0.12 or norm_entropy > 0.85
            decision = "route_to_expert" if needs_expert else "accept"

            return {
                "label": top1_label,
                "disease_name": disease_name,
                "crop_name": clean_crop.capitalize(),
                "confidence": top1_conf,
                "top3": top3,
                "is_healthy": is_healthy,
                "margin": margin,
                "entropy": norm_entropy,
                "needs_expert": needs_expert,
                "decision": decision,
                "temperature": temperature,
            }
        except Exception as e:
            logger.error(f"Stage 2 inference failed for crop {crop}: {e}", exc_info=True)
            return None

    def _format_disease_name(self, raw_label: str, crop: str) -> str:
        """Cleans raw dataset labels into human and agronomy friendly names."""
        clean = raw_label
        # Strip crop prefixes
        for prefix in [f"{crop}___", f"{crop}__", f"{crop}_", "Tomato___", "Potato___", "Pepper__bell___", "Cotton_", "Sugarcane_"]:
            if clean.lower().startswith(prefix.lower()):
                clean = clean[len(prefix):]
                break

        if "healthy" in clean.lower():
            return "Healthy Leaf (No Pathogen Detected)"

        # Replace underscores with spaces
        clean = clean.replace("___", " ").replace("__", " ").replace("_", " ").strip()

        # Format specific diseases nicely
        replacements = {
            "Early blight": "Early Blight (Alternaria solani)",
            "Late blight": "Late Blight (Phytophthora infestans)",
            "Bacterial spot": "Bacterial Spot (Xanthomonas spp.)",
            "Leaf Mold": "Leaf Mold (Passalora fulva)",
            "Septoria leaf spot": "Septoria Leaf Spot (Septoria lycopersici)",
            "Spider mites Two spotted spider mite": "Two-Spotted Spider Mites (Tetranychus urticae)",
            "Target Spot": "Target Spot (Corynespora cassiicola)",
            "Tomato YellowLeaf Curl Virus": "Tomato Yellow Leaf Curl Virus (TYLCV)",
            "Tomato mosaic virus": "Tomato Mosaic Virus (ToMV)",
            "bacterial blight": "Bacterial Blight (Xanthomonas citri pv. malvacearum)",
            "curl virus": "Cotton Leaf Curl Virus (CLCuV)",
            "fussarium wilt": "Fusarium Wilt (Fusarium oxysporum f. sp. vasinfectum)",
            "RedRot": "Red Rot (Colletotrichum falcatum)",
            "RedRust": "Red Rust (Puccinia melanocephala)",
        }
        for k, v in replacements.items():
            if k.lower() in clean.lower():
                return v

        return clean.capitalize()

    def predict_full_pipeline(self, image: Image.Image) -> Dict[str, Any]:
        """
        Runs complete sequential Stage 1 -> Stage 2 offline recognition.
        """
        # Stage 1: Crop ID
        crop_res = self.predict_crop(image)
        crop_name = crop_res["crop_name"]
        crop_conf = crop_res["crop_confidence"]

        if crop_res["is_non_plant"]:
            return {
                "stage": 1,
                "crop_name": "Non-Plant / Out-of-Distribution",
                "crop_confidence": crop_conf,
                "disease_name": "Non-Plant Upload Detected",
                "confidence": crop_conf,
                "top3": crop_res["top3"],
                "is_healthy": False,
                "supported": False,
                "needs_expert": True,
                "decision": "route_to_expert",
            }

        # Stage 2: Disease Head
        disease_res = self.predict_disease(image, crop_name)
        if disease_res:
            disease_res["crop_confidence"] = crop_conf
            disease_res["supported"] = True
            return disease_res

        # Crop is recognized but not supported offline
        return {
            "stage": 1,
            "crop_name": crop_name,
            "crop_confidence": crop_conf,
            "disease_name": "Foliar Analysis Pending",
            "confidence": crop_conf,
            "top3": crop_res["top3"],
            "is_healthy": False,
            "supported": False,
            "needs_expert": True,
            "decision": "unsupported_crop",
        }


# Singleton instance loaded once at startup
multihead_classifier = MultiHeadClassifier()
