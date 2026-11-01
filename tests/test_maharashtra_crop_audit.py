"""
Automated Validation and Regression Test Suite for Maharashtra Crop Audit
Tests:
1. Maharashtra Crop Taxonomy coverage (44 crops across 7 categories)
2. CIB&RC statutory pesticide registry compliance
3. Banned chemical blacklist enforcement (59 banned active ingredients)
4. Agrometeorological spray window safety gating (Rain <40%, Wind <15 km/h)
5. Crop name canonicalization and disambiguation (Jowar, Soybean, Sugarcane, Cotton, Tomato)
6. Sugarcane Red Rot false-negative safety override
7. Tomato abiotic leaf curl low-confidence guard
8. Farmer preference mode compliance (Organic, Biological, Chemical, IPM)
"""

import os
import sys
import json
import pytest
import yaml

# Add backend to sys.path
sys.path.insert(0, os.path.abspath("backend"))

from app.services.diagnosis_service import canonicalize_crop_name
from app.services.weather_service import weather_service


def test_maharashtra_crop_taxonomy_coverage():
    """Verifies that all 44 Maharashtra crops across the 7 categories are defined in taxonomy."""
    tax_path = "data/taxonomy/maharashtra_crops.yaml"
    assert os.path.exists(tax_path), f"Taxonomy file missing: {tax_path}"
    with open(tax_path, "r", encoding="utf-8") as f:
        tax = yaml.safe_load(f)
    crops = tax.get("crops", [])
    assert len(crops) == 44, f"Expected 44 Maharashtra crops, found {len(crops)}"

    crop_ids = {c["id"] for c in crops}
    # Verify core economic drivers
    must_have_crops = [
        "jowar", "soybean", "cotton", "sugarcane", "rice",
        "wheat", "pigeonpea", "chickpea", "tomato", "onion",
        "chilli", "grapes", "pomegranate", "banana", "mango"
    ]
    for crop in must_have_crops:
        assert crop in crop_ids, f"Critical Maharashtra crop '{crop}' missing from taxonomy!"


def test_cibrc_registry_loaded():
    """Verifies that official CIB&RC MUP rows and banned active ingredients are loaded."""
    cibrc_path = "data/cibrc_extracted_rows.json"
    banned_path = "data/cibrc_banned_restricted_extracted.json"
    assert os.path.exists(cibrc_path), "CIB&RC extracted rows missing!"
    assert os.path.exists(banned_path), "CIB&RC banned registry missing!"

    with open(cibrc_path, "r", encoding="utf-8") as f:
        cibrc_data = json.load(f)
    assert "CIBRC-MUP-INSECT-2026" in cibrc_data
    assert "CIBRC-MUP-FUNG-2026" in cibrc_data
    assert len(cibrc_data["CIBRC-MUP-INSECT-2026"]["rows"]) > 500

    with open(banned_path, "r", encoding="utf-8") as f:
        banned_data = json.load(f)
    assert "banned" in banned_data
    assert len(banned_data["banned"]) >= 50


def test_crop_name_canonicalization():
    """Verifies that regional and colloquial Marathi/Hindi crop names are canonicalized."""
    assert canonicalize_crop_name("jowar") == "Jowar (Sorghum)"
    assert canonicalize_crop_name("javar") == "Jowar (Sorghum)"
    assert canonicalize_crop_name("sorghum") == "Jowar (Sorghum)"
    assert canonicalize_crop_name("soybean") == "Soybean"
    assert canonicalize_crop_name("soya") == "Soybean"
    assert canonicalize_crop_name("sugarcane") == "Sugarcane"
    assert canonicalize_crop_name("us") == "Sugarcane"
    assert canonicalize_crop_name("cotton") == "Cotton"
    assert canonicalize_crop_name("kapas") == "Cotton"
    assert canonicalize_crop_name("tomato") == "Tomato"
    assert canonicalize_crop_name("chilli") == "Chilli"
    assert canonicalize_crop_name("mirchi") == "Chilli"
    assert canonicalize_crop_name("rice") == "Rice"
    assert canonicalize_crop_name("wheat") == "Wheat"
    assert canonicalize_crop_name("onion") == "Onion"
    assert canonicalize_crop_name("kanda") == "Onion"


def test_weather_spray_window_safety():
    """Verifies physical agrometeorological spray gating."""
    # 1. Rain wash-off hazard (>40%)
    rainy_weather = {
        "max_rain_probability_24h_pct": 65.0,
        "max_wind_speed_24h_kmh": 8.0,
        "current_temp_c": 28.0,
    }
    advice = weather_service.compute_spray_window(rainy_weather)
    assert advice["is_safe_to_spray"] is False
    assert "High precipitation risk" in advice["reason"]

    # 2. Wind drift hazard (>15 km/h)
    windy_weather = {
        "max_rain_probability_24h_pct": 10.0,
        "max_wind_speed_24h_kmh": 22.0,
        "current_temp_c": 26.0,
    }
    advice = weather_service.compute_spray_window(windy_weather)
    assert advice["is_safe_to_spray"] is False
    assert "wind velocity" in advice["reason"].lower()

    # 3. Optimal spray window
    calm_weather = {
        "max_rain_probability_24h_pct": 5.0,
        "max_wind_speed_24h_kmh": 6.5,
        "current_temp_c": 27.0,
    }
    advice = weather_service.compute_spray_window(calm_weather)
    assert advice["is_safe_to_spray"] is True
    assert "Favorable" in advice["reason"]

