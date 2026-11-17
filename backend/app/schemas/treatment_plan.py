from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field


class FarmerContext(BaseModel):
    crop_stage: Optional[str] = Field("Vegetative", description="Vegetative, Flowering, Fruiting, Harvesting")
    land_area_acres: Optional[float] = Field(1.0, description="Farm holding size in acres")
    irrigation_type: Optional[str] = Field("Drip", description="Drip, Sprinkler, Flood, Rainfed")
    last_spray_date: Optional[str] = Field(None, description="ISO date of previous foliar spray")
    last_spray_chemicals: Optional[List[str]] = Field(default_factory=list, description="Chemicals or inputs applied in last 14 days")
    district: Optional[str] = Field("Pune", description="Maharashtra district name")
    agro_climatic_zone: Optional[str] = Field("Western Maharashtra Plain Zone", description="One of 9 Maharashtra agro-climatic zones")
    language: str = Field("English", description="English, Marathi, or Hindi")


class TreatmentPlanRequest(BaseModel):
    crop_name: str = Field(..., description="Confirmed crop species (e.g. Tomato, Potato, Cotton, Sugarcane, Pepper)")
    disease_name: str = Field(..., description="Pathology diagnosis or 'Healthy'")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Calibrated diagnosis confidence probability")
    severity_level: str = Field("Moderate", description="Low, Moderate, High, Severe")
    severity_percentage: Optional[float] = Field(None, ge=0.0, le=100.0, description="Foliar lesion surface area %")
    is_severity_simulated: bool = Field(True, description="True if estimated via visual proxy rather than multi-spectral camera")
    farmer_context: Optional[FarmerContext] = Field(default_factory=FarmerContext)
    farmer_preference: str = Field("IPM", description="Organic, Biological, Chemical, IPM, All")
    preference: Optional[str] = Field(None, description="Alias for farmer_preference")
    latitude: Optional[float] = Field(19.0948, description="GPS Latitude")
    longitude: Optional[float] = Field(74.7480, description="GPS Longitude")


class TreatmentOption(BaseModel):
    type: str = Field(..., description="Cultural, Organic, Biological, Chemical")
    name: str = Field(..., description="Commercial or standard name of the management option")
    active_ingredient: Optional[str] = Field(None, description="Chemical or biological active ingredient")
    dose: str = Field(..., description="Exact field dosage per liter or per acre (ONLY if sourced)")
    how_to_apply: str = Field(..., description="Application technique (foliar spray, soil drench, seed treatment, canopy pruning)")
    timing_with_weather: str = Field(..., description="Meteorologically synchronized application timing instructions")
    safety_instructions: Optional[str] = Field(None, description="Operator safety, PPE, non-target hazard mitigation")
    phi_days: Optional[int] = Field(None, description="Pre-Harvest Interval (withholding period in days)")
    cibrc_registered: bool = Field(True, description="True if registered with CIB&RC")
    cibrc_reg_no: Optional[str] = Field(None, description="Statutory CIB&RC registration / schedule identifier")
    source_ids: List[str] = Field(..., description="List of authoritative source IDs (e.g. ICAR-POP-VEG-01, MPKV-POP-HORT-02)")
    source_citation: str = Field(..., description="Bibliographic reference citation")


class SprayWindowAdvice(BaseModel):
    is_safe_to_spray: bool = Field(..., description="True if weather conditions are within safe spraying limits")
    reason: str = Field(..., description="Meteorological rationale based on rain, wind, and thermal evaporation")
    recommended_window: str = Field(..., description="Specific recommended time window (e.g. 6:30 AM - 9:00 AM)")
    rain_risk_next_24h_pct: float = Field(..., description="Max rain probability in next 24 hours")
    wind_speed_kmh: float = Field(..., description="Peak wind velocity in km/h")


class WeatherAdvice(BaseModel):
    weather_summary: str = Field(..., description="Overview of current and 7-day forecast conditions")
    disease_favorable_score: float = Field(..., ge=0.0, le=1.0, description="Agrometeorological disease index (0.0 to 1.0)")
    disease_favorable_level: str = Field(..., description="Low, Moderate, High risk category")
    favorable_reasons: List[str] = Field(default_factory=list, description="Specific microclimate factors favoring pathogen sporulation")
    spray_window: SprayWindowAdvice
    weather_impact_on_plan: str = Field(..., description="Explicit description of how weather adjusted the treatment plan")


class TreatmentPlanResponse(BaseModel):
    plan_id: str = Field(..., description="Unique deterministic hash of treatment request")
    crop_name: str
    disease_name: str
    severity_level: str
    farmer_preference: str
    confidence_note: str = Field(..., description="Clinical interpretation of model confidence and stage")
    summary: str = Field(..., description="Executive agronomic summary for the farmer")
    immediate_actions: List[str] = Field(..., description="Immediate first 24-48 hours cultural/sanitary actions")
    treatment_options: List[TreatmentOption] = Field(..., description="Ranked management options matching farmer preference")
    prevention: List[str] = Field(..., description="Long-term field hygiene and seasonal preventive measures")
    weather_advice: WeatherAdvice
    when_to_call_expert: str = Field(..., description="Clear threshold criteria for escalating to university agronomist")
    disclaimers: List[str] = Field(..., description="Statutory agricultural compliance disclaimers")
    llm_engine_used: str = Field(..., description="LLM model identifier used (e.g. Groq openai/gpt-oss-120b, Gemini 2.5-flash, or Deterministic KB)")
    retrieved_source_ids: List[str] = Field(..., description="All knowledge source IDs referenced in this plan")
    cached: bool = Field(False, description="True if served from sub-second cache")
    evidence_tier: str = Field("Tier B", description="Computed evidence tier: Tier A (Reviewed), Tier B (Source-backed), Tier C (General guidance), Tier D (Not covered)")
    evidence_tier_badge: str = Field("Tier B: Source-backed", description="User-facing badge label")
    conflicts_detected: List[Dict[str, Any]] = Field(default_factory=list, description="Any conflicting chemical/cultural recommendations logged for agronomist review")
    differential_diagnoses: List[str] = Field(default_factory=list, description="Differential diagnoses when symptom etiology is ambiguous")
    clarifying_questions: List[str] = Field(default_factory=list, description="Targeted scouting questions when confidence is low or disorder is ambiguous")
