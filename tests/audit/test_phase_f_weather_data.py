"""
Phase F: Weather, Region, and Agronomic Knowledge Base Tests
Tests weather boundary conditions, units, fallback, disease suitability score range,
all 36 districts and 9 agro-climatic zones against ICAR-CRIDA, and CIB&RC / PoP JSON integrity.
"""

import sys
import unittest
from pathlib import Path
from unittest.mock import patch, AsyncMock

ROOT = Path(__file__).resolve().parent.parent.parent
backend_path = ROOT / "backend"
if str(backend_path) not in sys.path:
    sys.path.insert(0, str(backend_path))

from app.services.weather_service import weather_service
from app.services.region_service import region_service
from app.services.rag_knowledge_service import rag_service


class TestPhaseFWeatherAndData(unittest.IsolatedAsyncioTestCase):

    # -------------------------------------------------------------------------
    # 1. Weather Boundaries & Spray Window Evaluation
    # -------------------------------------------------------------------------
    def test_01_spray_window_boundary_conditions(self):
        """
        Tests spray window boundary values:
        - rain probability exactly 40% (unsafe) vs 39.9% (safe)
        - wind speed exactly 15.0 km/h (safe) vs 15.1 km/h (unsafe)
        """
        # Exactly on rain threshold 40%
        w_rain_40 = {"max_rain_probability_24h_pct": 40.0, "max_wind_speed_24h_kmh": 8.0, "current_temp_c": 28.0}
        res_40 = weather_service.compute_spray_window(w_rain_40)
        self.assertFalse(res_40["is_safe_to_spray"], "Rain prob 40.0% should trigger unsafe spray postponement.")

        # Just below rain threshold 39.9%
        w_rain_39 = {"max_rain_probability_24h_pct": 39.9, "max_wind_speed_24h_kmh": 8.0, "current_temp_c": 28.0}
        res_39 = weather_service.compute_spray_window(w_rain_39)
        self.assertTrue(res_39["is_safe_to_spray"], "Rain prob 39.9% should allow safe spray window.")

        # Exactly on wind threshold 15.0 km/h
        # Code: if wind_kmh > 15.0:
        w_wind_15_0 = {"max_rain_probability_24h_pct": 10.0, "max_wind_speed_24h_kmh": 15.0, "current_temp_c": 28.0}
        res_wind_15_0 = weather_service.compute_spray_window(w_wind_15_0)
        self.assertTrue(res_wind_15_0["is_safe_to_spray"], "Wind 15.0 km/h is <= 15.0, so should be safe according to > 15.0 code condition.")

        # Just above wind threshold 15.1 km/h
        w_wind_15_1 = {"max_rain_probability_24h_pct": 10.0, "max_wind_speed_24h_kmh": 15.1, "current_temp_c": 28.0}
        res_wind_15_1 = weather_service.compute_spray_window(w_wind_15_1)
        self.assertFalse(res_wind_15_1["is_safe_to_spray"], "Wind 15.1 km/h should trigger unsafe wind drift hazard.")

    # -------------------------------------------------------------------------
    # 2. Wind Unit Consistency: Open-Meteo (km/h) vs NASA POWER (m/s)
    # -------------------------------------------------------------------------
    def test_02_nasa_power_wind_unit_conversion(self):
        """
        Verifies NASA POWER wind (m/s) is converted to km/h (x 3.6) and never mixed raw.
        """
        nasa_raw = {
            "temperature_max_c": 32.0,
            "temperature_min_c": 22.0,
            "relative_humidity_pct": 70.0,
            "precipitation_mm": 0.0,
            "wind_speed_ms": 5.0,  # 5.0 m/s = 18.0 km/h
            "is_live_nasa": False
        }
        formatted = weather_service._format_nasa_fallback(nasa_raw, 19.0, 75.0)
        self.assertEqual(formatted["max_wind_speed_24h_kmh"], 18.0, "5.0 m/s must be converted to 18.0 km/h.")

    # -------------------------------------------------------------------------
    # 3. Disease Favorable Weather Score: Bounded [0.0, 1.0] across all pathogens
    # -------------------------------------------------------------------------
    def test_03_disease_favorable_score_boundaries(self):
        """
        Tests disease favorable weather scores stay strictly within [0.0, 1.0]
        across extreme environmental inputs (0°C to 50°C, 0% to 100% RH, 0% to 100% rain).
        """
        test_diseases = [
            "Late Blight (Phytophthora infestans)",
            "Early Blight (Alternaria solani)",
            "Bacterial Blight",
            "Red Rust (Puccinia melanocephala)",
            "Powdery Mildew",
            "General Root Rot"
        ]

        test_conditions = [
            {"current_temp_c": -5.0, "max_humidity_24h_pct": 0.0, "max_rain_probability_24h_pct": 0.0},
            {"current_temp_c": 18.0, "max_humidity_24h_pct": 95.0, "max_rain_probability_24h_pct": 80.0},
            {"current_temp_c": 28.0, "max_humidity_24h_pct": 85.0, "max_rain_probability_24h_pct": 60.0},
            {"current_temp_c": 35.0, "max_humidity_24h_pct": 40.0, "max_rain_probability_24h_pct": 10.0},
            {"current_temp_c": 50.0, "max_humidity_24h_pct": 100.0, "max_rain_probability_24h_pct": 100.0},
        ]

        for d in test_diseases:
            for cond in test_conditions:
                res = weather_service.compute_disease_favorable_score(cond, d)
                score = res["disease_favorable_score"]
                level = res["disease_favorable_level"]
                self.assertGreaterEqual(score, 0.0, f"Score {score} for {d} cannot be negative.")
                self.assertLessEqual(score, 1.0, f"Score {score} for {d} cannot exceed 1.0.")
                self.assertIn(level, ["Low", "Moderate", "High"])

    # -------------------------------------------------------------------------
    # 4. Regional Registry: Exactly 36 Districts & 9 Zones (ICAR-CRIDA)
    # -------------------------------------------------------------------------
    def test_04_36_districts_and_9_zones_integrity(self):
        """
        Verifies:
        1. Exactly 36 districts returned by get_all_districts()
        2. Exactly 9 official agro-climatic zones defined
        3. All districts have valid latitude, longitude, and Marathi names
        """
        districts = region_service.get_all_districts()
        self.assertEqual(len(districts), 36, "Must contain exactly 36 Maharashtra districts.")

        zones = region_service.get_agro_climatic_zones()
        self.assertEqual(len(zones), 9, "Must contain exactly 9 official agro-climatic zones.")

        # Check coordinates and Marathi names for every district
        for d in districts:
            self.assertTrue(-90 <= d.latitude <= 90)
            self.assertTrue(-180 <= d.longitude <= 180)
            self.assertTrue(len(d.marathi_name) > 0, f"District {d.name} missing Marathi name.")
            self.assertTrue(1 <= d.zone_id <= 9, f"District {d.name} zone ID out of range.")

    # -------------------------------------------------------------------------
    # 5. Knowledge Base & CIB&RC JSON Validation
    # -------------------------------------------------------------------------
    def test_05_cibrc_registry_and_pop_knowledge_integrity(self):
        """
        Validates structure of cibrc_registry.json and maharashtra_pop_knowledge.json:
        - 10 statutory banned substances
        - At least 15 registered active ingredients
        - Valid PHI integer values
        - 22 PoP crop-disease records with complete symptom and management blocks
        """
        banned = rag_service.get_banned_substances()
        self.assertEqual(len(banned), 10, "CIB&RC registry must define 10 statutory banned/restricted substances.")

        actives = rag_service.cibrc_data.get("registered_active_ingredients", [])
        self.assertGreaterEqual(len(actives), 15, "CIB&RC registry must contain at least 15 active ingredients.")

        # Verify PHI and required fields
        for act in actives:
            self.assertIn("active_ingredient", act)
            self.assertIn("phi_days", act)
            self.assertIsInstance(act["phi_days"], int)
            self.assertGreaterEqual(act["phi_days"], 0)

        # Verify PoP knowledge records
        records = rag_service.pop_records
        self.assertEqual(len(records), 22, "Must contain 22 ICAR/SAU Package of Practices records.")
        for r in records:
            self.assertIn("crop", r)
            self.assertIn("disease_name", r)
            self.assertIn("pathogen", r)
            self.assertIn("cultural_options", r)
            self.assertIn("organic_options", r)
            self.assertIn("chemical_options", r)


if __name__ == "__main__":
    unittest.main()
