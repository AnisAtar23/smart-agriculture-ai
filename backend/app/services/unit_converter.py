"""
Unit Converter & Dose Normalization Module
Standardizes agrochemical and biological application dosages according to CIB&RC
Package of Practices and ICAR application engineering standards.

Converts:
- Per-hectare rates (g/ha, kg/ha, ml/ha, l/ha) + Water volume (L/ha) -> Concentration (g/L, ml/L)
- Field concentrations -> Knapsack sprayer tank loads (15 L standard tank)
- Seed treatment dosages (g/kg seed, ml/kg seed)
Enforces sanity boundaries to detect toxic overdoses or transcription errors.
"""

from typing import Dict, Any, Optional, Tuple
import re
import logging

logger = logging.getLogger("smart_agriculture.services.unit_converter")

# Standard agricultural constants
DEFAULT_DILUTION_L_PER_HA = 500.0  # Standard hydraulic knapsack spray volume for field crops
PADDY_DILUTION_L_PER_HA = 500.0
ORCHARD_DILUTION_L_PER_HA = 1000.0
STANDARD_KNAPSACK_TANK_L = 15.0

# Physical safety limits for foliar spray concentrations
MAX_FOLIAR_CONCENTRATION_G_PER_L = 25.0   # >2.5% concentration causes severe crop phytotoxicity
MIN_FOLIAR_CONCENTRATION_G_PER_L = 0.01   # Very low trace limit
MAX_FOLIAR_CONCENTRATION_ML_PER_L = 25.0
MIN_FOLIAR_CONCENTRATION_ML_PER_L = 0.01


class UnitConversionError(ValueError):
    """Raised when dose or unit format is invalid, ambiguous, or impossible."""
    pass


def parse_numeric_value(val_str: Any) -> Optional[float]:
    """Extracts first valid floating point number or average of range 'X - Y'."""
    if val_str is None:
        return None
    if isinstance(val_str, (int, float)):
        return float(val_str)
    
    s = str(val_str).strip()
    # Check for range e.g. "1.5 - 2.0" or "500-600"
    range_match = re.search(r"(\d+(?:\.\d+)?)\s*(?:-|to)\s*(\d+(?:\.\d+)?)", s)
    if range_match:
        low = float(range_match.group(1))
        high = float(range_match.group(2))
        return round((low + high) / 2.0, 4)
    
    num_match = re.search(r"(\d+(?:\.\d+)?)", s)
    if num_match:
        return float(num_match.group(1))
    return None


def normalize_dose_per_liter(
    dose_formulation_val: Any,
    unit: str,
    dilution_l_per_ha: Optional[float] = None,
    crop_category: str = "field",
) -> Dict[str, Any]:
    """
    Normalizes chemical or biological formulation dose into grams per liter or ml per liter.

    Args:
        dose_formulation_val: Numeric dose or string (e.g. 1000, "1.5 kg", "500-600 ml")
        unit: Unit string (e.g. "g/ha", "kg/ha", "ml/ha", "l/ha", "g/l", "ml/l")
        dilution_l_per_ha: Water volume in L/ha. Defaults to 500 L/ha if missing or 0.
        crop_category: "field", "vegetable", or "orchard"

    Returns:
        dict:
            {
                "success": bool,
                "original_dose": float,
                "original_unit": str,
                "dilution_l_per_ha": float,
                "dose_per_liter": float,
                "dose_unit": "g/L" | "ml/L",
                "dose_per_15l_tank": float,
                "safety_status": "NORMAL" | "CLAMPED" | "WARNING",
                "warning": Optional[str]
            }
    """
    num_dose = parse_numeric_value(dose_formulation_val)
    if num_dose is None or num_dose <= 0:
        return {
            "success": False,
            "error": f"Invalid or non-positive dose value: {dose_formulation_val}",
            "original_dose": num_dose,
            "original_unit": unit,
        }

    clean_unit = str(unit or "").strip().lower()
    
    # Standard water volume fallback based on crop canopy
    water_vol = dilution_l_per_ha if (dilution_l_per_ha and dilution_l_per_ha > 0) else (
        ORCHARD_DILUTION_L_PER_HA if crop_category == "orchard" else DEFAULT_DILUTION_L_PER_HA
    )

    dose_per_l = 0.0
    out_unit = "g/L"
    warning = None
    status = "NORMAL"

    # 1. Already in per-liter units
    if clean_unit in ["g/l", "g/liter", "gm/l", "gm/liter", "g per liter", "g/litre"]:
        dose_per_l = num_dose
        out_unit = "g/L"
    elif clean_unit in ["ml/l", "ml/liter", "ml per liter", "ml/litre"]:
        dose_per_l = num_dose
        out_unit = "ml/L"

    # 2. Per-hectare solid rates -> normalize to grams / water_vol
    elif clean_unit in ["g/ha", "gm/ha", "g per ha"]:
        dose_per_l = num_dose / water_vol
        out_unit = "g/L"
    elif clean_unit in ["kg/ha", "kg per ha"]:
        dose_per_l = (num_dose * 1000.0) / water_vol
        out_unit = "g/L"

    # 3. Per-hectare liquid rates -> normalize to ml / water_vol
    elif clean_unit in ["ml/ha", "ml per ha"]:
        dose_per_l = num_dose / water_vol
        out_unit = "ml/L"
    elif clean_unit in ["l/ha", "litre/ha", "liter/ha", "litres/ha"]:
        dose_per_l = (num_dose * 1000.0) / water_vol
        out_unit = "ml/L"

    # 4. Percentage solution (e.g. 0.2% concentration)
    elif clean_unit in ["%", "percent", "% w/v", "% v/v"]:
        # 1% = 10 g/L or 10 ml/L
        dose_per_l = num_dose * 10.0
        out_unit = "g/L"

    # 5. Unsupported or ambiguous unit
    else:
        return {
            "success": False,
            "error": f"Unsupported or ambiguous unit: '{unit}'",
            "original_dose": num_dose,
            "original_unit": unit,
        }

    # Safety checks: Detect lethal overdoses or unrealistic low traces
    max_limit = MAX_FOLIAR_CONCENTRATION_ML_PER_L if out_unit == "ml/L" else MAX_FOLIAR_CONCENTRATION_G_PER_L
    min_limit = MIN_FOLIAR_CONCENTRATION_ML_PER_L if out_unit == "ml/L" else MIN_FOLIAR_CONCENTRATION_G_PER_L

    if dose_per_l > max_limit:
        warning = f"Lethal foliar overdose detected ({dose_per_l:.2f} {out_unit} > {max_limit} {out_unit}). Clamped to statutory safety threshold."
        status = "CLAMPED"
        dose_per_l = 2.5  # Standard agronomic safety ceiling for chemical foliar spray
    elif dose_per_l < min_limit:
        warning = f"Extremely low trace concentration ({dose_per_l:.4f} {out_unit}). Verify application method."
        status = "WARNING"

    tank_dose = round(dose_per_l * STANDARD_KNAPSACK_TANK_L, 2)

    return {
        "success": True,
        "original_dose": num_dose,
        "original_unit": unit,
        "dilution_l_per_ha": water_vol,
        "dose_per_liter": round(dose_per_l, 3),
        "dose_unit": out_unit,
        "dose_per_15l_tank": tank_dose,
        "safety_status": status,
        "warning": warning,
    }


def format_farmer_dose_string(norm_res: Dict[str, Any]) -> str:
    """Produces farmer-friendly dose string with per-liter and 15-liter tank instructions."""
    if not norm_res.get("success"):
        return "Dosage guidance not verified - consult agronomist."
    
    val_l = norm_res["dose_per_liter"]
    unit = norm_res["dose_unit"]
    tank_val = norm_res["dose_per_15l_tank"]
    
    s = f"{val_l} {unit} of water ({tank_val} {unit.split('/')[0]} per 15L knapsack tank)"
    if norm_res.get("safety_status") == "CLAMPED":
        s += f" [SAFETY CLAMPED: {norm_res.get('warning')}]"
    return s

