from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field


class WeatherData(BaseModel):
    temperature_max_c: float
    temperature_min_c: float
    relative_humidity_pct: float
    precipitation_mm: float
    wind_speed_ms: float
    solar_radiation_mj: Optional[float] = None


class RiskPrediction(BaseModel):
    crop_name: str
    disease_name: str
    risk_level: str = Field(..., description="Low, Moderate, High")
    outbreak_probability: float = Field(..., ge=0.0, le=1.0)
    primary_risk_factors: List[str]
    forecast_days: int = 7


class RiskResponse(BaseModel):
    latitude: float
    longitude: float
    location_name: Optional[str] = "Selected Region"
    recorded_date: str
    current_weather: WeatherData
    predictions: List[RiskPrediction]
    advisory_summary: str
