from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Query, HTTPException, status
from app.services.weather_service import weather_service, compute_delta_t

router = APIRouter(prefix="/weather", tags=["Agrometeorological Weather & Advisory"])


@router.get(
    "/forecast",
    status_code=status.HTTP_200_OK,
    summary="Get 7-day forecast, 48-hour timeline, Delta-T, and input-driven agricultural advice",
)
async def get_weather_forecast(
    district: Optional[str] = Query(None, description="Maharashtra district name (e.g., Pune, Nashik, Nagpur)"),
    latitude: Optional[float] = Query(None, description="GPS Latitude (-90 to 90)"),
    longitude: Optional[float] = Query(None, description="GPS Longitude (-180 to 180)"),
    crop: Optional[str] = Query("Tomato", description="Crop name (e.g. Tomato, Cotton, Soybean)"),
    growth_stage: Optional[str] = Query("Vegetative", description="Crop growth stage (e.g. Vegetative, Flowering, Fruiting, Harvest)"),
    disease: Optional[str] = Query(None, description="Active or suspected disease name"),
) -> Dict[str, Any]:
    """
    Fetches real-time weather telemetry from Open-Meteo / WeatherAPI with NASA fallback,
    and computes dynamic, input-driven agricultural advisories for:
    - Spraying window (Delta-T 2-8°C, wind 3-15 km/h, rain probability < 40%, no rain in next 6h)
    - Irrigation scheduling (ET0, recent and upcoming rain, crop growth stage)
    - Fieldwork & harvesting suitability (soil mud/bogging, heat stress, crop maturity)
    - Pathogen microclimate risk index (temperature, humidity, crop, active disease)
    """
    # Safely unpack Query objects if called directly in tests
    d_clean = district if isinstance(district, str) and district.strip() else None
    lat_val = float(latitude) if isinstance(latitude, (int, float)) else None
    lon_val = float(longitude) if isinstance(longitude, (int, float)) else None
    c_clean = crop if isinstance(crop, str) and crop.strip() else "Tomato"
    s_clean = growth_stage if isinstance(growth_stage, str) and growth_stage.strip() else "Vegetative"
    dis_clean = disease if isinstance(disease, str) and disease.strip() else None

    try:
        weather_data = await weather_service.get_comprehensive_weather(
            latitude=lat_val,
            longitude=lon_val,
            district=d_clean,
        )

        advice = weather_service.generate_comprehensive_agri_advice(
            weather_data=weather_data,
            crop=c_clean,
            growth_stage=s_clean,
            active_disease=dis_clean,
        )

        curr_temp = weather_data.get("current_temp_c", 28.0)
        curr_rh = weather_data.get("current_humidity_pct", 70.0)
        delta_t = compute_delta_t(curr_temp, curr_rh)

        return {
            "status": "success",
            "district": weather_data.get("district", district or "Ahilyanagar"),
            "latitude": weather_data.get("latitude"),
            "longitude": weather_data.get("longitude"),
            "source": weather_data.get("source"),
            "is_live": weather_data.get("is_live", False),
            "current": {
                "temp_c": curr_temp,
                "humidity_pct": curr_rh,
                "wind_speed_kmh": weather_data.get("max_wind_speed_24h_kmh", 8.0),
                "rain_probability_pct": weather_data.get("max_rain_probability_24h_pct", 10.0),
                "recent_rain_24h_mm": weather_data.get("recent_rain_24h_mm", 0.0),
                "upcoming_rain_48h_mm": weather_data.get("upcoming_rain_48h_mm", 0.0),
                "et0_mm": weather_data.get("et0_fao_evapotranspiration_24h", 4.5),
                "delta_t_c": delta_t,
                "delta_t_status": advice["spray"]["delta_t_status"],
            },
            "daily": weather_data.get("forecast_days", []),
            "hourly": weather_data.get("hourly_timeline", []),
            "advice": advice,
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to generate agrometeorological forecast: {str(e)}",
        )


@router.get(
    "/districts",
    status_code=status.HTTP_200_OK,
    summary="List all 36 Maharashtra districts with coordinates",
)
def get_supported_districts() -> List[Dict[str, Any]]:
    districts = []
    for d_name, coords in weather_service.MAHARASHTRA_DISTRICT_COORDS.items():
        if d_name not in ["aurangabad", "ahmednagar", "osmanabad"]:  # Skip duplicate old names
            districts.append({
                "name": d_name.title(),
                "latitude": coords[0],
                "longitude": coords[1],
            })
    return sorted(districts, key=lambda x: x["name"])
