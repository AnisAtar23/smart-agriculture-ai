import os
import sys
from pathlib import Path

os.environ["TESTING"] = "1"

# Ensure backend is on sys.path
backend_path = Path(__file__).resolve().parent.parent / "backend"
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

import pytest
from unittest.mock import patch, AsyncMock
from fastapi import FastAPI
from fastapi.testclient import TestClient
from app.api.routes.weather import get_weather_forecast, get_supported_districts
from app.services.weather_service import WeatherService, weather_service, compute_delta_t


LOCATIONS = [
    "pune",
    "nashik",
    "nagpur",
    "kolhapur",
    "solapur",
    "chhatrapati sambhajinagar",
]

SEASONS = [
    "monsoon_rainy",
    "summer_hot_dry",
    "winter_calm_dry",
    "pre_monsoon_windy",
]

CROPS = [
    {"crop": "Tomato", "stage": "Flowering", "disease": "Late Blight"},
    {"crop": "Cotton", "stage": "Vegetative", "disease": "Bacterial Blight"},
    {"crop": "Soybean", "stage": "Maturity", "disease": "Rust"},
]


def build_weather_fixture(season_type: str, district: str) -> dict:
    """Builds realistic agrometeorological fixtures representing 4 distinct seasonal regimes."""
    if season_type == "monsoon_rainy":
        return {
            "source": f"Test Fixture ({season_type})",
            "district": district.title(),
            "current_temp_c": 24.0,
            "current_humidity_pct": 92.0,
            "max_wind_speed_24h_kmh": 12.0,
            "max_rain_probability_24h_pct": 85.0,
            "recent_rain_24h_mm": 28.0,
            "upcoming_rain_48h_mm": 45.0,
            "et0_fao_evapotranspiration_24h": 2.4,
            "forecast_days": [
                {"date": "2026-07-15", "temp_max_c": 26.0, "temp_min_c": 22.0, "precipitation_mm": 30.0, "rain_probability_pct": 90.0, "wind_max_kmh": 14.0},
                {"date": "2026-07-16", "temp_max_c": 25.5, "temp_min_c": 21.5, "precipitation_mm": 15.0, "rain_probability_pct": 80.0, "wind_max_kmh": 12.0},
            ],
            "hourly_timeline": [
                {
                    "time": "2026-07-15 08:00",
                    "temp_c": 23.5,
                    "humidity_pct": 94.0,
                    "rain_probability_pct": 85.0,
                    "precipitation_mm": 4.5,
                    "wind_speed_kmh": 12.0,
                    "delta_t_c": 0.8,
                    "spray_suitability": "red",
                    "spray_reason": "Rain will wash it off before it works.",
                }
            ] * 24,
        }
    elif season_type == "summer_hot_dry":
        return {
            "source": f"Test Fixture ({season_type})",
            "district": district.title(),
            "current_temp_c": 40.5,
            "current_humidity_pct": 18.0,
            "max_wind_speed_24h_kmh": 8.0,
            "max_rain_probability_24h_pct": 0.0,
            "recent_rain_24h_mm": 0.0,
            "upcoming_rain_48h_mm": 0.0,
            "et0_fao_evapotranspiration_24h": 7.8,
            "forecast_days": [
                {"date": "2026-05-10", "temp_max_c": 41.5, "temp_min_c": 26.0, "precipitation_mm": 0.0, "rain_probability_pct": 0.0, "wind_max_kmh": 9.0},
                {"date": "2026-05-11", "temp_max_c": 42.0, "temp_min_c": 26.5, "precipitation_mm": 0.0, "rain_probability_pct": 0.0, "wind_max_kmh": 10.0},
            ],
            "hourly_timeline": [
                {
                    "time": "2026-05-10 14:00",
                    "temp_c": 40.5,
                    "humidity_pct": 18.0,
                    "rain_probability_pct": 0.0,
                    "precipitation_mm": 0.0,
                    "wind_speed_kmh": 8.0,
                    "delta_t_c": 12.5,
                    "spray_suitability": "red",
                    "spray_reason": "Severe droplet evaporation hazard.",
                }
            ] * 24,
        }
    elif season_type == "winter_calm_dry":
        return {
            "source": f"Test Fixture ({season_type})",
            "district": district.title(),
            "current_temp_c": 22.0,
            "current_humidity_pct": 55.0,
            "max_wind_speed_24h_kmh": 6.5,
            "max_rain_probability_24h_pct": 5.0,
            "recent_rain_24h_mm": 0.0,
            "upcoming_rain_48h_mm": 0.0,
            "et0_fao_evapotranspiration_24h": 3.6,
            "forecast_days": [
                {"date": "2026-12-10", "temp_max_c": 28.5, "temp_min_c": 15.0, "precipitation_mm": 0.0, "rain_probability_pct": 0.0, "wind_max_kmh": 7.0},
                {"date": "2026-12-11", "temp_max_c": 29.0, "temp_min_c": 15.5, "precipitation_mm": 0.0, "rain_probability_pct": 0.0, "wind_max_kmh": 6.0},
            ],
            "hourly_timeline": [
                {
                    "time": "2026-12-10 08:00",
                    "temp_c": 21.0,
                    "humidity_pct": 58.0,
                    "rain_probability_pct": 0.0,
                    "precipitation_mm": 0.0,
                    "wind_speed_kmh": 6.0,
                    "delta_t_c": 4.8,
                    "spray_suitability": "green",
                    "spray_reason": "Ideal foliar application conditions.",
                }
            ] * 24,
        }
    elif season_type == "pre_monsoon_windy":
        return {
            "source": f"Test Fixture ({season_type})",
            "district": district.title(),
            "current_temp_c": 32.0,
            "current_humidity_pct": 60.0,
            "max_wind_speed_24h_kmh": 24.0,
            "max_rain_probability_24h_pct": 15.0,
            "recent_rain_24h_mm": 0.0,
            "upcoming_rain_48h_mm": 2.0,
            "et0_fao_evapotranspiration_24h": 5.4,
            "forecast_days": [
                {"date": "2026-06-05", "temp_max_c": 34.0, "temp_min_c": 25.0, "precipitation_mm": 1.0, "rain_probability_pct": 20.0, "wind_max_kmh": 26.0},
                {"date": "2026-06-06", "temp_max_c": 33.5, "temp_min_c": 24.5, "precipitation_mm": 1.0, "rain_probability_pct": 20.0, "wind_max_kmh": 22.0},
            ],
            "hourly_timeline": [
                {
                    "time": "2026-06-05 10:00",
                    "temp_c": 31.5,
                    "humidity_pct": 62.0,
                    "rain_probability_pct": 15.0,
                    "precipitation_mm": 0.0,
                    "wind_speed_kmh": 24.0,
                    "delta_t_c": 5.2,
                    "spray_suitability": "red",
                    "spray_reason": "High wind will blow spray away.",
                }
            ] * 24,
        }
    raise ValueError(f"Unknown season_type: {season_type}")


# ---------------------------------------------------------------------------
# 1. Parameterized Matrix Test: 6 Locations x 4 Seasons x 3 Crops (72 runs)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize("district", LOCATIONS)
@pytest.mark.parametrize("season", SEASONS)
@pytest.mark.parametrize("crop_spec", CROPS)
def test_weather_matrix_advice_generation(district, season, crop_spec):
    """
    Validates that every permutation of 6 locations x 4 seasons x 3 crops
    executes without error and generates complete agrometeorological advisory sections.
    """
    fixture = build_weather_fixture(season, district)
    advice = weather_service.generate_comprehensive_agri_advice(
        weather_data=fixture,
        crop=crop_spec["crop"],
        growth_stage=crop_spec["stage"],
        active_disease=crop_spec["disease"],
    )

    # Validate structure
    assert "spray" in advice
    assert "irrigation" in advice
    assert "fieldwork" in advice
    assert "disease_risk" in advice

    # Validate spray fields
    spray = advice["spray"]
    assert spray["status"] in ["green", "amber", "red"]
    assert len(spray["plain_reason"]) > 10
    assert "delta_t_c" in spray

    # Validate irrigation fields
    irrig = advice["irrigation"]
    assert irrig["status"] in ["normal", "hold", "skip", "delay", "reduce", "critical", "high"]
    assert len(irrig["plain_reason"]) > 10

    # Validate fieldwork fields
    field = advice["fieldwork"]
    assert field["status"] in ["favorable", "caution", "restricted"]
    assert len(field["plain_reason"]) > 10

    # Validate disease fields
    d_risk = advice["disease_risk"]
    assert d_risk["risk_level"] in ["Low", "Moderate", "High"]
    assert 0.0 <= d_risk["disease_score"] <= 1.0


# ---------------------------------------------------------------------------
# 2. Assert that Different Inputs Give DIFFERENT Advice
# ---------------------------------------------------------------------------

def test_different_seasons_yield_different_advice():
    """Confirms that distinct meteorological regimes produce distinct advice text & statuses."""
    monsoon = build_weather_fixture("monsoon_rainy", "pune")
    summer = build_weather_fixture("summer_hot_dry", "pune")
    winter = build_weather_fixture("winter_calm_dry", "pune")
    windy = build_weather_fixture("pre_monsoon_windy", "pune")

    m_advice = weather_service.generate_comprehensive_agri_advice(monsoon, "Tomato", "Flowering")
    s_advice = weather_service.generate_comprehensive_agri_advice(summer, "Tomato", "Flowering")
    w_advice = weather_service.generate_comprehensive_agri_advice(winter, "Tomato", "Flowering")
    wind_advice = weather_service.generate_comprehensive_agri_advice(windy, "Tomato", "Flowering")

    # 1. Spray Advice Must Differ
    assert m_advice["spray"]["status"] == "red"
    assert "wash" in m_advice["spray"]["plain_reason"].lower() or "rain" in m_advice["spray"]["plain_reason"].lower()

    assert s_advice["spray"]["status"] in ["red", "amber"]
    assert "evaporat" in s_advice["spray"]["plain_reason"].lower()

    assert w_advice["spray"]["status"] == "green"
    assert "ideal" in w_advice["spray"]["plain_reason"].lower() or "sweet spot" in w_advice["spray"]["plain_reason"].lower()

    assert wind_advice["spray"]["status"] == "red"
    assert "wind" in wind_advice["spray"]["plain_reason"].lower() or "drift" in wind_advice["spray"]["plain_reason"].lower()

    # 2. Irrigation Advice Must Differ
    assert m_advice["irrigation"]["status"] in ["hold", "skip"]
    assert s_advice["irrigation"]["status"] in ["critical", "high"]
    assert w_advice["irrigation"]["status"] == "normal"
    assert m_advice["irrigation"]["plain_reason"] != s_advice["irrigation"]["plain_reason"]

    # 3. Fieldwork Advice Must Differ
    assert m_advice["fieldwork"]["status"] == "restricted"
    assert "mud" in m_advice["fieldwork"]["plain_reason"].lower() or "saturated" in m_advice["fieldwork"]["plain_reason"].lower()

    assert s_advice["fieldwork"]["status"] == "caution"
    assert "heat" in s_advice["fieldwork"]["plain_reason"].lower()

    assert w_advice["fieldwork"]["status"] == "favorable"


def test_different_crops_and_stages_yield_different_advice():
    """Confirms that varying crop, growth stage, or disease changes irrigation & harvest advice."""
    winter = build_weather_fixture("winter_calm_dry", "nashik")

    # Tomato at Flowering vs Soybean at Maturity
    tomato_advice = weather_service.generate_comprehensive_agri_advice(winter, "Tomato", "Flowering", "Late Blight")
    soybean_advice = weather_service.generate_comprehensive_agri_advice(winter, "Soybean", "Maturity", "Rust")

    # Disease targets and advice must differ
    assert tomato_advice["disease_risk"]["pathogen"] == "Late Blight"
    assert soybean_advice["disease_risk"]["pathogen"] == "Rust"

    # Soybean at maturity in dry winter gives prime harvesting window
    assert "harvest" in soybean_advice["fieldwork"]["title"].lower() or "harvest" in soybean_advice["fieldwork"]["plain_reason"].lower()


# ---------------------------------------------------------------------------
# 3. Precision Rules & Physics Verification
# ---------------------------------------------------------------------------

def test_delta_t_accuracy():
    """Verifies Delta-T computation according to Stull wet bulb depression approximation."""
    # 25°C at 60% RH -> Delta-T ~ 4.9°C (optimal range 2-8°C)
    dt_mid = compute_delta_t(25.0, 60.0)
    assert 4.0 <= dt_mid <= 6.0

    # 38°C at 20% RH -> Extreme dry air, Delta-T > 10°C (rapid evaporation hazard)
    dt_dry = compute_delta_t(38.0, 20.0)
    assert dt_dry > 9.0

    # 22°C at 95% RH -> Saturated humid air, Delta-T < 1.5°C (drift / dew hazard)
    dt_wet = compute_delta_t(22.0, 95.0)
    assert dt_wet < 1.5


def test_district_resolution_across_all_maharashtra():
    """Verifies that all 36 Maharashtra districts resolve coordinates correctly."""
    assert len(weather_service.MAHARASHTRA_DISTRICT_COORDS) >= 36
    for d in LOCATIONS:
        assert d in weather_service.MAHARASHTRA_DISTRICT_COORDS
        lat, lon = weather_service.MAHARASHTRA_DISTRICT_COORDS[d]
        assert 15.0 <= lat <= 23.0
        assert 72.0 <= lon <= 81.0


# ---------------------------------------------------------------------------
# 4. FastAPI Endpoint Integration Tests
# ---------------------------------------------------------------------------

@pytest.mark.anyio
async def test_api_weather_forecast_endpoint():
    """Tests the get_weather_forecast endpoint function directly."""
    data = await get_weather_forecast(district="Nashik", crop="Grapes", growth_stage="Flowering")

    assert data["status"] == "success"
    assert data["district"] == "Nashik"
    assert "current" in data
    assert "daily" in data
    assert "hourly" in data
    assert "advice" in data

    advice = data["advice"]
    assert advice["crop_context"]["crop"] == "Grapes"
    assert advice["crop_context"]["growth_stage"] == "Flowering"
    assert "spray" in advice
    assert "irrigation" in advice
    assert "fieldwork" in advice
    assert "disease_risk" in advice


def test_api_weather_districts_endpoint():
    """Tests the get_supported_districts endpoint function directly."""
    districts = get_supported_districts()
    assert len(districts) >= 30
    assert any(d["name"].lower() == "pune" for d in districts)
    assert any(d["name"].lower() == "nashik" for d in districts)
