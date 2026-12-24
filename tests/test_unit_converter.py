"""
Unit Tests for Unit Converter & Dose Normalization Module
Verifies:
1. Standard per-hectare to per-liter conversions (g/ha, kg/ha, ml/ha, l/ha)
2. Dilution water volume handling (default 500 L/ha vs orchard 1000 L/ha)
3. Percentage concentration solutions (e.g. 0.2% -> 2.0 g/L)
4. Dose ranges (e.g. "500-600 ml" -> 550 ml)
5. 15-liter knapsack tank calculations
6. Lethal overdose detection and safety clamping (>25 g/L)
7. Invalid and ambiguous units rejection
"""

import unittest
from app.services.unit_converter import normalize_dose_per_liter, format_farmer_dose_string


class TestUnitConverter(unittest.TestCase):

    def test_01_kg_per_ha_to_g_per_l(self):
        # 1.25 kg/ha with 500 L/ha water -> 1250 g / 500 L = 2.5 g/L
        res = normalize_dose_per_liter(1.25, "kg/ha", dilution_l_per_ha=500.0)
        self.assertTrue(res["success"])
        self.assertEqual(res["dose_per_liter"], 2.5)
        self.assertEqual(res["dose_unit"], "g/L")
        self.assertEqual(res["dose_per_15l_tank"], 37.5)  # 2.5 * 15
        self.assertEqual(res["safety_status"], "NORMAL")

    def test_02_ml_per_ha_to_ml_per_l(self):
        # 500 ml/ha with 500 L/ha water -> 1.0 ml/L
        res = normalize_dose_per_liter(500, "ml/ha", dilution_l_per_ha=500.0)
        self.assertTrue(res["success"])
        self.assertEqual(res["dose_per_liter"], 1.0)
        self.assertEqual(res["dose_unit"], "ml/L")
        self.assertEqual(res["dose_per_15l_tank"], 15.0)

    def test_03_liters_per_ha_to_ml_per_l(self):
        # 1.0 L/ha with 500 L/ha water -> 1000 ml / 500 L = 2.0 ml/L
        res = normalize_dose_per_liter(1.0, "l/ha", dilution_l_per_ha=500.0)
        self.assertTrue(res["success"])
        self.assertEqual(res["dose_per_liter"], 2.0)
        self.assertEqual(res["dose_unit"], "ml/L")
        self.assertEqual(res["dose_per_15l_tank"], 30.0)

    def test_04_direct_per_liter_units(self):
        # Already 2.5 g/L
        res = normalize_dose_per_liter(2.5, "g/L")
        self.assertTrue(res["success"])
        self.assertEqual(res["dose_per_liter"], 2.5)
        self.assertEqual(res["dose_unit"], "g/L")

        # Already 1.5 ml/L
        res_liq = normalize_dose_per_liter(1.5, "ml/L")
        self.assertTrue(res_liq["success"])
        self.assertEqual(res_liq["dose_per_liter"], 1.5)
        self.assertEqual(res_liq["dose_unit"], "ml/L")

    def test_05_dose_range_string_parsing(self):
        # "400 - 600 ml/ha" -> midpoint 500 ml / 500 L = 1.0 ml/L
        res = normalize_dose_per_liter("400 - 600", "ml/ha", dilution_l_per_ha=500.0)
        self.assertTrue(res["success"])
        self.assertEqual(res["dose_per_liter"], 1.0)

    def test_06_percentage_solution(self):
        # 0.2% Mancozeb solution -> 2.0 g/L
        res = normalize_dose_per_liter(0.2, "%")
        self.assertTrue(res["success"])
        self.assertEqual(res["dose_per_liter"], 2.0)
        self.assertEqual(res["dose_unit"], "g/L")

    def test_07_orchard_high_volume_dilution(self):
        # 2.0 kg/ha in orchard (1000 L/ha default water) -> 2000 g / 1000 L = 2.0 g/L
        res = normalize_dose_per_liter(2.0, "kg/ha", crop_category="orchard")
        self.assertTrue(res["success"])
        self.assertEqual(res["dilution_l_per_ha"], 1000.0)
        self.assertEqual(res["dose_per_liter"], 2.0)

    def test_08_lethal_overdose_safety_clamping(self):
        # 500 g/L (hallucinated lethal overdose)
        res = normalize_dose_per_liter(500.0, "g/L")
        self.assertTrue(res["success"])
        self.assertEqual(res["safety_status"], "CLAMPED")
        self.assertEqual(res["dose_per_liter"], 2.5)  # Clamped to safety ceiling
        self.assertIn("Lethal foliar overdose detected", res["warning"])

    def test_09_invalid_and_ambiguous_units(self):
        res = normalize_dose_per_liter(100, "random_gibberish")
        self.assertFalse(res["success"])
        self.assertIn("Unsupported or ambiguous unit", res["error"])

    def test_10_negative_or_zero_dose(self):
        res = normalize_dose_per_liter(-5.0, "kg/ha")
        self.assertFalse(res["success"])
        self.assertIn("non-positive", res["error"])

    def test_11_farmer_dose_string_formatting(self):
        res = normalize_dose_per_liter(1.5, "kg/ha", dilution_l_per_ha=500.0)
        formatted = format_farmer_dose_string(res)
        self.assertIn("3.0 g/L of water", formatted)
        self.assertIn("45.0 g per 15L knapsack tank", formatted)


if __name__ == "__main__":
    unittest.main()

