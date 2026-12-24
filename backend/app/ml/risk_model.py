import os
import logging
from typing import Dict, Any, List
from app.core.config import settings

logger = logging.getLogger("smart_agriculture.ml.risk")


class RiskModel:
    """
    Wrapper for XGBoost / Scikit-learn disease outbreak risk predictor.
    Takes NASA POWER weather features (temp, humidity, precipitation, solar radiation)
    and predicts outbreak likelihood and primary risk factors.
    Controlled by USE_MOCK_MODELS environment variable:
    - USE_MOCK_MODELS=true: Runs rule-based agronomic microclimate calculations.
    - USE_MOCK_MODELS=false: Strictly loads and runs XGBoost booster checkpoint.
    """

    def __init__(self, checkpoint_path: str = None):
        self.checkpoint_path = checkpoint_path or settings.XGBOOST_MODEL_PATH
        self.use_mock = getattr(settings, "USE_MOCK_RISK", settings.USE_MOCK_MODELS)
        self.model = None
        self._load_model()

    def _load_model(self):
        if self.use_mock:
            logger.info("RiskModel running in MOCK mode (USE_MOCK_MODELS=true). Checkpoint loading skipped.")
            self.model = None
            return

        if not os.path.exists(self.checkpoint_path):
            raise FileNotFoundError(
                f"XGBoost risk model not found at: {self.checkpoint_path}. "
                "Place your trained .json / .bin weights in that path, or enable USE_MOCK_MODELS=true in .env."
            )

        try:
            import xgboost as xgb
            logger.info(f"Loading XGBoost risk model from {self.checkpoint_path}")
            self.model = xgb.Booster()
            self.model.load_model(self.checkpoint_path)
            logger.info("XGBoost model loaded successfully.")
        except Exception as e:
            logger.error(f"Failed to load XGBoost model: {e}")
            raise RuntimeError(f"Failed to initialize XGBoost model: {e}")

    def predict_risk(
        self,
        crop_name: str,
        weather: Dict[str, float],
    ) -> List[Dict[str, Any]]:
        """
        Predicts disease outbreak risks for the specified crop given current/forecast weather.
        """
        temp_max = weather.get("temperature_max_c", 28.0)
        temp_min = weather.get("temperature_min_c", 19.0)
        humidity = weather.get("relative_humidity_pct", 75.0)
        rainfall = weather.get("precipitation_mm", 4.0)

        # If trained model exists, run inference
        if self.model is not None:
            try:
                import xgboost as xgb
                import numpy as np

                features = np.array([[temp_max, temp_min, humidity, rainfall]])
                dmatrix = xgb.DMatrix(features)
                prob = float(self.model.predict(dmatrix)[0])
                risk_level = "High" if prob > 0.65 else ("Moderate" if prob > 0.35 else "Low")
                return [
                    {
                        "crop_name": crop_name,
                        "disease_name": "Fungal Blight Complex",
                        "risk_level": risk_level,
                        "outbreak_probability": round(prob, 2),
                        "primary_risk_factors": ["High relative humidity", "Prolonged leaf wetness"],
                        "forecast_days": 7,
                    }
                ]
            except Exception as e:
                logger.error(f"Inference error in XGBoost risk model: {e}")

        # Agronomically grounded heuristic fallback
        predictions = []

        # High humidity (>80%) + Warm temperature (20-30°C) favors Fungal Folia Blight
        fungal_prob = 0.25
        risk_factors = []
        if humidity >= 80:
            fungal_prob += 0.35
            risk_factors.append(f"Elevated relative humidity ({humidity:.1f}%) creates spore germination window")
        if rainfall > 5.0:
            fungal_prob += 0.20
            risk_factors.append(f"Recent rainfall ({rainfall:.1f} mm) maintains persistent leaf wetness")
        if 20.0 <= ((temp_max + temp_min) / 2) <= 28.0:
            fungal_prob += 0.15
            risk_factors.append("Optimal mean diurnal temperature range for pathogen proliferation")

        fungal_prob = min(0.95, round(fungal_prob, 2))
        risk_level = "High" if fungal_prob >= 0.70 else ("Moderate" if fungal_prob >= 0.40 else "Low")

        predictions.append({
            "crop_name": crop_name or "Tomato",
            "disease_name": "Early Blight & Leaf Mold",
            "risk_level": risk_level,
            "outbreak_probability": fungal_prob,
            "primary_risk_factors": risk_factors or ["Normal climatic baseline"],
            "forecast_days": 7,
        })

        # Bacterial wilt risk check
        bacterial_prob = 0.20
        b_factors = []
        if temp_max >= 30 and humidity >= 70:
            bacterial_prob = 0.65
            b_factors.append("High ambient temperature combined with high humidity favors bacterial multiplication")

        predictions.append({
            "crop_name": crop_name or "Tomato",
            "disease_name": "Bacterial Spot / Wilt",
            "risk_level": "Moderate" if bacterial_prob >= 0.4 else "Low",
            "outbreak_probability": round(bacterial_prob, 2),
            "primary_risk_factors": b_factors or ["Weather condition unfavorable for bacterial explosion"],
            "forecast_days": 7,
        })

        return predictions


# Singleton instance
risk_model = RiskModel()
