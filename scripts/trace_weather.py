import os
import sys
import json
import asyncio
from pathlib import Path

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.services.weather_service import weather_service
from app.services.ai_treatment_service import ai_treatment_service

# 1. 6 Distinct Locations across Maharashtra
LOCATIONS = [
    {"name": "Pune", "lat": 18.5204, "lon": 73.8567},
    {"name": "Nashik", "lat": 19.9975, "lon": 73.7898},
    {"name": "Nagpur", "lat": 21.1458, "lon": 79.0882},
    {"name": "Latur", "lat": 18.4088, "lon": 76.5604},
    {"name": "Chhatrapati Sambhajinagar", "lat": 19.8762, "lon": 75.3433},
    {"name": "Kolhapur", "lat": 16.7050, "lon": 74.2433},
]

# 2. 6 Distinct Weather Fixtures
FIXTURES = [
    {
        "name": "Dry & Calm",
        "weather": {
            "source": "Synthetic Fixture",
            "current_temp_c": 26.0,
            "current_humidity_pct": 55.0,
            "max_humidity_24h_pct": 60.0,
            "max_rain_probability_24h_pct": 5.0,
            "max_wind_speed_24h_kmh": 6.0,
        },
        "crop": "Tomato",
        "disease": "Early Blight (Alternaria solani)"
    },
    {
        "name": "Heavy Rain Threat",
        "weather": {
            "source": "Synthetic Fixture",
            "current_temp_c": 22.0,
            "current_humidity_pct": 92.0,
            "max_humidity_24h_pct": 95.0,
            "max_rain_probability_24h_pct": 75.0,
            "max_wind_speed_24h_kmh": 12.0,
        },
        "crop": "Potato",
        "disease": "Late Blight (Phytophthora infestans)"
    },
    {
        "name": "High Wind Drift Hazard",
        "weather": {
            "source": "Synthetic Fixture",
            "current_temp_c": 29.0,
            "current_humidity_pct": 48.0,
            "max_humidity_24h_pct": 52.0,
            "max_rain_probability_24h_pct": 10.0,
            "max_wind_speed_24h_kmh": 24.0,
        },
        "crop": "Cotton",
        "disease": "Bacterial Blight (Xanthomonas)"
    },
    {
        "name": "Extreme Heat & Arid",
        "weather": {
            "source": "Synthetic Fixture",
            "current_temp_c": 38.5,
            "current_humidity_pct": 32.0,
            "max_humidity_24h_pct": 38.0,
            "max_rain_probability_24h_pct": 0.0,
            "max_wind_speed_24h_kmh": 9.0,
        },
        "crop": "Sugarcane",
        "disease": "Red Rot (Colletotrichum falcatum)"
    },
    {
        "name": "High Humidity Disease Favorable",
        "weather": {
            "source": "Synthetic Fixture",
            "current_temp_c": 18.0,
            "current_humidity_pct": 88.0,
            "max_humidity_24h_pct": 90.0,
            "max_rain_probability_24h_pct": 60.0,
            "max_wind_speed_24h_kmh": 8.0,
        },
        "crop": "Potato",
        "disease": "Late Blight (Phytophthora infestans)"
    },
    {
        "name": "Cold Night with Low Wind",
        "weather": {
            "source": "Synthetic Fixture",
            "current_temp_c": 11.0,
            "current_humidity_pct": 70.0,
            "max_humidity_24h_pct": 74.0,
            "max_rain_probability_24h_pct": 10.0,
            "max_wind_speed_24h_kmh": 4.0,
        },
        "crop": "Pepper",
        "disease": "Bacterial Spot"
    },
]

async def trace_weather():
    print("=" * 80)
    print("PHASE 0 TRACE: WEATHER ADVICE GENERATION")
    print("=" * 80)

    # A. Test 6 Locations
    print("1. Running Across 6 Real Geographical Locations:")
    location_outputs = []
    for loc in LOCATIONS:
        w_data = await weather_service.get_comprehensive_weather(loc["lat"], loc["lon"])
        disease_risk = weather_service.compute_disease_favorable_score(w_data, "Early Blight")
        spray_win = weather_service.compute_spray_window(w_data)
        impact = ai_treatment_service._derive_weather_impact(disease_risk, spray_win)

        rec = {
            "location": loc["name"],
            "coordinates": [loc["lat"], loc["lon"]],
            "source": w_data.get("source"),
            "temp_c": w_data.get("current_temp_c"),
            "rh_pct": w_data.get("current_humidity_pct"),
            "rain_prob_pct": w_data.get("max_rain_probability_24h_pct"),
            "wind_kmh": w_data.get("max_wind_speed_24h_kmh"),
            "disease_score": disease_risk.get("disease_favorable_score"),
            "disease_level": disease_risk.get("disease_favorable_level"),
            "is_safe_to_spray": spray_win.get("is_safe_to_spray"),
            "spray_reason": spray_win.get("reason"),
            "recommended_window": spray_win.get("recommended_window"),
            "derived_impact": impact,
        }
        location_outputs.append(rec)
        print(f"Location: {loc['name']:25s} | Temp: {rec['temp_c']}°C | RH: {rec['rh_pct']}% | Wind: {rec['wind_kmh']} km/h")
        print(f"  Spray Window: {rec['recommended_window']}")
        print(f"  Weather Impact: {impact[:100]}...\n")

    # B. Test 6 Fixtures
    print("2. Running Across 6 Controlled Weather Fixtures:")
    fixture_outputs = []
    for fix in FIXTURES:
        w_data = fix["weather"]
        disease_risk = weather_service.compute_disease_favorable_score(w_data, fix["disease"])
        spray_win = weather_service.compute_spray_window(w_data)
        impact = ai_treatment_service._derive_weather_impact(disease_risk, spray_win)

        rec = {
            "fixture": fix["name"],
            "crop": fix["crop"],
            "disease": fix["disease"],
            "temp_c": w_data["current_temp_c"],
            "rh_pct": w_data["current_humidity_pct"],
            "rain_prob": w_data["max_rain_probability_24h_pct"],
            "wind_kmh": w_data["max_wind_speed_24h_kmh"],
            "disease_favorable_score": disease_risk["disease_favorable_score"],
            "disease_level": disease_risk["disease_favorable_level"],
            "favorable_reasons": disease_risk.get("favorable_weather_reasons", []),
            "is_safe_to_spray": spray_win["is_safe_to_spray"],
            "spray_reason": spray_win["reason"],
            "recommended_window": spray_win["recommended_window"],
            "derived_impact": impact,
        }
        fixture_outputs.append(rec)
        print(f"Fixture: {fix['name']:32s} | Safe: {rec['is_safe_to_spray']} | Level: {rec['disease_level']:8s}")
        print(f"  Reason: {rec['spray_reason'][:95]}...")
        print(f"  Window: {rec['recommended_window']}")
        print(f"  Derived Impact: {impact[:95]}...\n")

    out = {
        "location_outputs": location_outputs,
        "fixture_outputs": fixture_outputs,
        "findings": {
            "why_advice_is_identical": [
                "1. If client does not send coordinates, WeatherService hardcodes DEFAULT_LAT=19.0948, DEFAULT_LON=74.7480 (backend/app/services/weather_service.py:26-27).",
                "2. When spray conditions are safe (wind <= 15 km/h, rain_prob < 40%), lines 356-359 return the exact same static template: 'Tomorrow morning 6:30 AM - 9:00 AM (or late afternoon 4:30 PM - 6:30 PM)...' regardless of location, crop, or season.",
                "3. In ai_treatment_service.py:297-316, _derive_weather_impact is a 4-branch if/else concatenator picking from 3 rigid pre-canned sentences.",
                "4. No hour-by-hour timeline, dew-point gap, leaf wetness duration, or ET0 irrigation demand is computed or presented to the farmer."
            ]
        }
    }

    with open("docs/fix/trace_weather_data.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("Saved weather trace to docs/fix/trace_weather_data.json")

if __name__ == "__main__":
    asyncio.run(trace_weather())
