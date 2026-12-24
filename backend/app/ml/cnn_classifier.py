import os
import json
import logging
from typing import Dict, Any, List, Optional
from PIL import Image

import torch
import torch.nn as nn
from torchvision import models, transforms

from app.core.config import settings

logger = logging.getLogger("smart_agriculture.ml.cnn")


class CNNClassifier:
    """
    Production PyTorch ResNet-50 CNN Disease Classifier.
    - Architecture: torchvision ResNet50, fc layer replaced with nn.Linear(in_features, num_classes)
    - Checkpoint: State dictionary loaded once at startup via model.load_state_dict()
    - Device: GPU (CUDA) if available, otherwise CPU
    - Preprocessing: Resize(224, 224) -> ToTensor() -> Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    - Output: { "label": str, "confidence": float, "top3": [{"label": str, "confidence": float}] }
    """

    def __init__(
        self,
        checkpoint_path: Optional[str] = None,
        class_map_path: Optional[str] = None,
        device: Optional[str] = None,
    ):
        self.checkpoint_path = checkpoint_path or settings.CNN_MODEL_PATH
        self.class_map_path = class_map_path or getattr(settings, "CNN_CLASS_MAP_PATH", None)
        
        # If class_map_path not provided, look in same directory as checkpoint
        if not self.class_map_path and self.checkpoint_path:
            self.class_map_path = os.path.join(os.path.dirname(self.checkpoint_path), "class_to_idx.json")

        # Determine compute device: GPU if available, otherwise CPU
        req_device = device or getattr(settings, "DEVICE", "cuda")
        if req_device == "cuda" and torch.cuda.is_available():
            self.device = torch.device("cuda")
        else:
            self.device = torch.device("cpu")

        # Mock toggle: check per-model USE_MOCK_CNN first, fallback to master USE_MOCK_MODELS
        self.use_mock = getattr(settings, "USE_MOCK_CNN", settings.USE_MOCK_MODELS)

        self.model: Optional[nn.Module] = None
        self.idx_to_class: Dict[int, str] = {}
        self.class_to_idx: Dict[str, int] = {}
        self.num_classes: int = 0

        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225],
            ),
        ])

        # Load model immediately at initialization (startup)
        self._load_model()

    def _load_model(self):
        """
        Loads model weights and class map once at startup.
        Validates checkpoint integrity and class mapping consistency.
        """
        if self.use_mock:
            logger.info("CNNClassifier running in MOCK mode (USE_MOCK_CNN=true). Checkpoint loading skipped.")
            self._init_mock_classes()
            self.model = None
            return

        # 1. Validate checkpoint path existence
        if not self.checkpoint_path or not os.path.exists(self.checkpoint_path):
            raise FileNotFoundError(
                f"CNN model checkpoint not found at: '{self.checkpoint_path}'. "
                f"Please ensure the file exists or update CNN_MODEL_PATH in .env."
            )

        # 2. Validate class map path existence
        if not self.class_map_path or not os.path.exists(self.class_map_path):
            raise FileNotFoundError(
                f"CNN class map file not found at: '{self.class_map_path}'. "
                f"Please ensure class_to_idx.json exists or update CNN_CLASS_MAP_PATH in .env."
            )

        # 3. Load class map and invert it
        try:
            with open(self.class_map_path, "r", encoding="utf-8") as f:
                self.class_to_idx = json.load(f)
            # Invert: maps index (int) -> class name (str)
            self.idx_to_class = {int(idx): name for name, idx in self.class_to_idx.items()}
            self.num_classes = len(self.idx_to_class)
            logger.info(f"Loaded class map from '{self.class_map_path}' with {self.num_classes} classes.")
        except Exception as e:
            raise RuntimeError(
                f"Failed to read or parse class map file at '{self.class_map_path}': {e}"
            )

        # 4. Load state_dict
        logger.info(f"Loading CNN weights from '{self.checkpoint_path}' (target device: {self.device})")
        try:
            loaded = torch.load(self.checkpoint_path, map_location="cpu", weights_only=False)
        except Exception as e:
            raise RuntimeError(
                f"Failed to load checkpoint file at '{self.checkpoint_path}'. The file may be corrupt or invalid: {e}"
            )

        state_dict = loaded.get("state_dict", loaded) if isinstance(loaded, dict) else loaded
        if not isinstance(state_dict, dict):
            raise RuntimeError(
                f"Checkpoint at '{self.checkpoint_path}' does not contain a valid PyTorch state_dict."
            )

        # 5. Check for size mismatch between class map and checkpoint weights
        fc_weight = state_dict.get("fc.weight", state_dict.get("fc.1.weight", None))
        if fc_weight is not None:
            model_output_size = fc_weight.shape[0]
            if model_output_size != self.num_classes:
                raise ValueError(
                    f"Class map size mismatch! class_to_idx.json contains {self.num_classes} classes, "
                    f"but model weights at '{self.checkpoint_path}' expect {model_output_size} output classes."
                )

        # 6. Instantiate ResNet50 and replace final layer
        try:
            model = models.resnet50(weights=None)
            in_features = model.fc.in_features
            
            # Check if checkpoint used Sequential(Dropout, Linear) or direct nn.Linear
            if any(k.startswith("fc.1.") for k in state_dict.keys()):
                model.fc = nn.Sequential(
                    nn.Dropout(0.3),
                    nn.Linear(in_features, self.num_classes),
                )
            else:
                model.fc = nn.Linear(in_features, self.num_classes)

            # Strictly load weights via load_state_dict
            model.load_state_dict(state_dict)
            model.to(self.device)
            model.eval()
            self.model = model

            if self.device.type == "cuda":
                gpu_name = torch.cuda.get_device_name(0)
                logger.info(f"CNN model successfully initialized on GPU: {gpu_name}")
            else:
                logger.info("CNN model successfully initialized on CPU.")

        except Exception as e:
            raise RuntimeError(
                f"Error initializing ResNet50 architecture with weights from '{self.checkpoint_path}': {e}"
            )

    def _init_mock_classes(self):
        """Fallback classes for simulated mock mode."""
        self.idx_to_class = {
            0: "Tomato___Early_blight",
            1: "Tomato___Late_blight",
            2: "Tomato___healthy",
            3: "Potato___Early_blight",
            4: "Potato___Late_blight",
            5: "Rice___Blast",
            6: "Rice___Bacterial_blight",
            7: "Corn_(maize)___Common_rust_",
        }
        self.class_to_idx = {v: k for k, v in self.idx_to_class.items()}
        self.num_classes = len(self.idx_to_class)

    def predict(self, image: Image.Image, mock_scenario: Optional[str] = None) -> Dict[str, Any]:
        """
        Runs image inference.
        Returns:
            {
                "label": str,
                "confidence": float,
                "top3": [{"label": str, "confidence": float}],
                "crop_name": str,
                "disease_name": str,
                "is_simulated": bool
            }
        """
        # --- Mock Mode ---
        if self.use_mock or self.model is None:
            if mock_scenario == "low_confidence":
                top3 = [
                    {"label": "Tomato___Early_blight", "confidence": 0.53},
                    {"label": "Tomato___Target_Spot", "confidence": 0.28},
                    {"label": "Potato___Early_blight", "confidence": 0.12},
                ]
                return {
                    "label": top3[0]["label"],
                    "confidence": top3[0]["confidence"],
                    "top3": top3,
                    "crop_name": "Tomato",
                    "disease_name": "Atypical Foliar Lesion (Early Blight Suspected)",
                    "is_simulated": True,
                }

            top3 = [
                {"label": "Tomato___Early_blight", "confidence": 0.92},
                {"label": "Tomato___Target_Spot", "confidence": 0.05},
                {"label": "Tomato___Septoria_leaf_spot", "confidence": 0.02},
            ]
            return {
                "label": top3[0]["label"],
                "confidence": top3[0]["confidence"],
                "top3": top3,
                "crop_name": "Tomato",
                "disease_name": "Early Blight (Alternaria solani)",
                "is_simulated": True,
            }

        # --- Real Model Inference ---
        try:
            if image.mode != "RGB":
                image = image.convert("RGB")

            tensor = self.transform(image).unsqueeze(0).to(self.device)

            with torch.no_grad():
                logits = self.model(tensor)
                probs = torch.softmax(logits, dim=1)[0]

            k = min(3, self.num_classes)
            top_probs, top_indices = torch.topk(probs, k=k)

            top3: List[Dict[str, Any]] = []
            for p, idx in zip(top_probs, top_indices):
                class_idx = idx.item()
                lbl = self.idx_to_class.get(class_idx, f"Class_{class_idx}")
                top3.append({
                    "label": lbl,
                    "confidence": round(float(p.item()), 4),
                })

            top1_label = top3[0]["label"]
            top1_conf = top3[0]["confidence"]

            # Parse crop and disease names for backward compatibility with frontend
            parts = top1_label.split("___") if "___" in top1_label else top1_label.split("_", 1)
            crop_name = parts[0].replace("_", " ").strip()
            disease_name = parts[1].replace("_", " ").strip() if len(parts) > 1 else "Healthy"

            return {
                "label": top1_label,
                "confidence": top1_conf,
                "top3": top3,
                "crop_name": crop_name,
                "disease_name": disease_name,
                "is_simulated": False,
            }

        except Exception as e:
            logger.error(f"Error during CNN inference: {e}", exc_info=True)
            raise RuntimeError(f"CNN model inference failed: {e}")


# Singleton instance loaded once at startup
cnn_classifier = CNNClassifier()
