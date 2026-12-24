import logging
from typing import Dict, Any
from app.services.nasa_service import nasa_power_service
from app.ml.risk_model import risk_model
from app.schemas.risk import RiskResponse, RiskPrediction, WeatherData

logger = logging.getLogger("smart_agriculture.services.risk")


class RiskService:
    """
    Coordinates NASA POWER weather retrieval and XGBoost micro-climate disease prediction.
    """

    async def calculate_environmental_risk(
        self, latitude: float, longitude: float, crop_name: str = "Tomato"
    ) -> RiskResponse:
        weather_dict = await nasa_power_service.fetch_weather_data(latitude, longitude)

        weather_data = WeatherData(
            temperature_max_c=weather_dict["temperature_max_c"],
            temperature_min_c=weather_dict["temperature_min_c"],
            relative_humidity_pct=weather_dict["relative_humidity_pct"],
            precipitation_mm=weather_dict["precipitation_mm"],
            wind_speed_ms=weather_dict["wind_speed_ms"],
            solar_radiation_mj=weather_dict.get("solar_radiation_mj"),
        )

        predictions_raw = risk_model.predict_risk(crop_name, weather_dict)
        predictions = [RiskPrediction(**p) for p in predictions_raw]

        high_risk_alerts = [p.disease_name for p in predictions if p.risk_level == "High"]
        if high_risk_alerts:
            advisory = (
                f"Elevated weather-driven pathogen risk detected for: {', '.join(high_risk_alerts)}. "
                "Consider preventative biological spray or moisture regulation."
            )
        else:
            advisory = "Climatic conditions are currently within moderate to low epidemic risk thresholds."

        return RiskResponse(
            latitude=latitude,
            longitude=longitude,
            location_name=f"Lat {latitude:.2f}, Lon {longitude:.2f}",
            recorded_date=weather_dict["date"],
            current_weather=weather_data,
            predictions=predictions,
            advisory_summary=advisory,
        )


risk_service = RiskService()
