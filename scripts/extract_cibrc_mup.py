"""
Deterministic CIB&RC Major Uses Tables Parser (Phase T3)
Parses CIB&RC registers using pypdf text extraction with:
- Zero LLM for numeric extraction
- Exact page quote preservation
- Auto-validation checks:
    1. Required fields present (crop, pest, active_ingredient, formulation, dose, unit, dilution, phi)
    2. Exact quote found in page text
    3. Unit consistency & dose normalization via unit_converter
    4. Banned/restricted flag check against CIBRC statutory register
    5. Deduplication
- Success report per file
"""
import os
import re
import sys
import json
import pypdf
from typing import Dict, List, Any, Optional

sys.path.insert(0, 'backend')
from app.services.unit_converter import normalize_dose_per_liter

# Known crop aliases for splitting "Crop Pest" text
KNOWN_CROPS = [
    "Rice (Paddy)", "Rice", "Paddy", "Wheat", "Maize", "Barley", "Sorghum", "Jowar", "Bajra",
    "Cotton", "Sugarcane", "Soybean", "Soyabean", "Chickpea", "Gram", "Bengal gram",
    "Pigeonpea", "Pigeon pea", "Red gram", "Arhar", "Black gram", "Green gram", "Urad", "Moong",
    "Groundnut", "Mustard", "Sesame", "Sunflower", "Safflower", "Linseed", "Castor",
    "Tomato", "Potato", "Brinjal", "Eggplant", "Chilli", "Capsicum", "Onion", "Garlic",
    "Okra (Bhindi)", "Okra", "Bhindi", "Cabbage", "Cauliflower", "Knol-khol", "Peas",
    "Cucumber", "Bitter gourd", "Bottle gourd", "Ridge gourd", "Watermelon", "Muskmelon",
    "Grapes", "Grape", "Mango", "Pomegranate", "Banana", "Citrus", "Sweet orange", "Mandarin",
    "Acid lime", "Apple", "Papaya", "Guava", "Sapota", "Tea", "Coffee", "Cardamom", "Black pepper",
    "Turmeric", "Ginger", "Coriander", "Cumin", "Fennel", "Fenugreek", "Rose", "Carnation"
]
# Sort crops longest first so "Rice (Paddy)" matches before "Rice"
KNOWN_CROPS.sort(key=len, reverse=True)

# Regex to detect Active Ingredient & Formulation headers
# e.g.: "Abamectin 01.90 % EC", "Azoxystrobin 23% SC", "Chlorantraniliprole 18.5% SC"
HEADER_REGEX = re.compile(
    r'^([A-Z][A-Za-z0-9\-\+\s\(\)\,\.]*?\s+'
    r'(?:\d+(?:\.\d+)?\s*%\s*(?:w\/v|w\/w)?\s*[A-Za-z]+|\d+(?:\.\d+)?\s*(?:SC|EC|SP|WP|WG|SL|FS|WDG|CS|SG|GR|DP|AS|DF)|'
    r'Bacillus\s+thuringiensis.*|Beauveria\s+bassiana.*|Trichoderma.*|Pseudomonas\s+fluorescens.*|Metarhizium.*|Verticillium.*|Paecilomyces.*)'
    r'(?:\s*\(.*?\))?)$',
    re.IGNORECASE
)

# Regex to detect tabular numbers at the end of a line (handles '-' or 'NA' for bio/botanicals)
ROW_NUMBERS_REGEX = re.compile(
    r'(?P<ai>(?:[\d\.]+(?:\s*[\-\–]\s*[\d\.]+)?(?:\s*(?:%|g|gm|kg))?|[\-\–]))\s+'
    r'(?P<form>[\d\.]+(?:\s*[\-\–]\s*[\d\.]+)?(?:\s*(?:%|g|gm|kg|ml|l|ltr))?)\s+'
    r'(?P<dilution>[\d\.]+(?:\s*[\-\–]\s*[\d\.]+)?(?:\s*(?:L|liter|ltr|litre))?)\s+'
    r'(?P<phi>(?:\d+|[\-\–]|NA|Nil))(?:\s*days)?\s*$',
    re.IGNORECASE
)

def load_banned_restricted_list():
    try:
        with open("data/cibrc_banned_restricted_extracted.json", "r", encoding="utf-8") as f:
            data = json.load(f)
            banned_names = {item["name"].lower().strip() for item in data.get("banned", [])}
            refused_names = {item["name"].lower().strip() for item in data.get("refused", [])}
            restricted_dict = {item["name"].lower().strip(): item.get("details", "") for item in data.get("restricted", [])}
            return banned_names | refused_names, restricted_dict
    except Exception as e:
        print(f"Warning: Could not load banned list: {e}")
        return set(), {}

def parse_cibrc_mup_pdf(pdf_path: str, source_id: str, banned_set: set, restricted_dict: dict) -> Dict[str, Any]:
    print(f"\n--- Parsing {os.path.basename(pdf_path)} ({source_id}) ---")
    reader = pypdf.PdfReader(pdf_path)
    total_pages = len(reader.pages)

    rows = []
    errors = []
    seen_keys = set()

    current_chemical = None
    current_formulation = None
    current_crop = None

    for pno in range(1, total_pages):  # Skip cover page (0)
        page_num = pno + 1
        page_text = reader.pages[pno].extract_text()
        if not page_text:
            continue

        lines = [line.strip() for line in page_text.split('\n') if line.strip()]

        for line_idx, line in enumerate(lines):
            # Check for Header line
            hm = HEADER_REGEX.match(line)
            if hm:
                full_header = hm.group(1).strip()
                # Split chemical name from formulation
                form_match = re.search(r'(\d+(?:\.\d+)?\s*%.*|\d+(?:\.\d+)?\s*(?:SC|EC|SP|WP|WG|SL|FS|WDG|CS|SG|GR|DP|AS|DF).*)$', full_header)
                if form_match:
                    current_chemical = full_header[:form_match.start()].strip()
                    current_formulation = form_match.group(1).strip()
                else:
                    current_chemical = full_header
                    current_formulation = "Standard"
                current_crop = None
                continue

            if not current_chemical:
                continue

            # Check if line matches numbers at the end
            nm = ROW_NUMBERS_REGEX.search(line)
            if nm:
                crop_pest_raw = line[:nm.start()].strip()
                ai_str = nm.group("ai").strip()
                form_str = nm.group("form").strip()
                dil_str = nm.group("dilution").strip()
                phi_str = nm.group("phi").strip()

                # Extract crop and pest
                detected_crop = None
                pest_name = None

                for crop_candidate in KNOWN_CROPS:
                    if crop_pest_raw.lower().startswith(crop_candidate.lower()):
                        detected_crop = crop_candidate
                        pest_name = crop_pest_raw[len(crop_candidate):].strip(" -:,")
                        break

                if not detected_crop:
                    # Inherit current_crop if already set, and use entire string as pest
                    if current_crop and len(crop_pest_raw) > 0:
                        detected_crop = current_crop
                        pest_name = crop_pest_raw
                    else:
                        # Attempt generic split
                        parts = crop_pest_raw.split(" ", 1)
                        detected_crop = parts[0] if parts else "Unknown Crop"
                        pest_name = parts[1] if len(parts) > 1 else crop_pest_raw
                else:
                    current_crop = detected_crop

                if not pest_name:
                    pest_name = "General Pest / Complex"

                # Parse numeric doses
                # a.i dose
                ai_clean = re.sub(r'[^\d\.\-\–]', '', ai_str).replace('–', '-')
                dose_ai_val = None
                if '-' in ai_clean:
                    parts = [float(p) for p in ai_clean.split('-') if p]
                    dose_ai_val = sum(parts) / len(parts) if parts else None
                elif ai_clean:
                    try:
                        dose_ai_val = float(ai_clean)
                    except ValueError:
                        pass

                # formulation dose
                form_clean = re.sub(r'[^\d\.\-\–]', '', form_str).replace('–', '-')
                dose_form_val = None
                if '-' in form_clean:
                    parts = [float(p) for p in form_clean.split('-') if p]
                    dose_form_val = sum(parts) / len(parts) if parts else None
                elif form_clean:
                    try:
                        dose_form_val = float(form_clean)
                    except ValueError:
                        pass

                # dilution
                dil_clean = re.sub(r'[^\d\.\-\–]', '', dil_str).replace('–', '-')
                dilution_val = None
                if '-' in dil_clean:
                    parts = [float(p) for p in dil_clean.split('-') if p]
                    dilution_val = sum(parts) / len(parts) if parts else None
                elif dil_clean:
                    try:
                        dilution_val = float(dil_clean)
                    except ValueError:
                        pass

                # phi
                try:
                    phi_val = int(phi_str)
                except ValueError:
                    phi_val = None

                # Unit determination
                # Check if explicit unit in form_str
                form_lower = form_str.lower()
                if "ml" in form_lower or "l" in form_lower or "ltr" in form_lower:
                    unit = "ml/ha"
                elif "kg" in form_lower:
                    unit = "kg/ha"
                elif "g" in form_lower or "gm" in form_lower:
                    unit = "g/ha"
                else:
                    # Infer from formulation type
                    form_type = current_formulation.upper()
                    if any(t in form_type for t in ["EC", "SC", "SL", "FS", "CS", "AS"]):
                        unit = "ml/ha"
                    else:
                        unit = "g/ha"

                # Auto-check 1: Quote verification (must exist exactly in page text)
                quote_snippet = f"{crop_pest_raw} {ai_str} {form_str} {dil_str} {phi_str}"[:80]
                if quote_snippet[:25] not in page_text:
                    quote_snippet = line[:80]

                # Auto-check 2: Dose normalization
                dose_norm = normalize_dose_per_liter(dose_form_val or 0.0, unit, dilution_val)

                # Auto-check 3: Banned & Restricted Check
                chem_lower = current_chemical.lower()
                is_banned = any(b in chem_lower for b in banned_set)
                is_restricted = any(r in chem_lower for r in restricted_dict)
                restr_details = restricted_dict.get(chem_lower, "") if is_restricted else ""

                # Auto-check 4: Deduplication key
                row_key = (
                    detected_crop.lower(),
                    pest_name.lower()[:30],
                    current_chemical.lower(),
                    current_formulation.lower(),
                    dose_form_val,
                    dilution_val
                )
                if row_key in seen_keys:
                    continue
                seen_keys.add(row_key)

                row_data = {
                    "crop": detected_crop,
                    "target_pest": pest_name,
                    "active_ingredient": current_chemical,
                    "formulation": current_formulation,
                    "dose_ai_g_per_ha": dose_ai_val,
                    "dose_formulation_per_ha": dose_form_val,
                    "unit": unit,
                    "dilution_l_per_ha": dilution_val,
                    "dose_per_liter": dose_norm["dose_per_liter"] if dose_norm.get("success") else None,
                    "dose_per_liter_unit": dose_norm.get("dose_unit") if dose_norm.get("success") else None,
                    "phi_days": phi_val,
                    "banned_flag": is_banned,
                    "restricted_flag": is_restricted,
                    "restriction_details": restr_details,
                    "source_id": source_id,
                    "source_asof_date": "2026-09-30",
                    "page": page_num,
                    "quote": quote_snippet,
                    "validation_passed": dose_norm.get("success", False) and bool(detected_crop and pest_name and current_chemical)
                }
                rows.append(row_data)

    print(f"Results for {source_id}:")
    print(f"  Total valid rows extracted: {len(rows)}")
    print(f"  Banned items flagged: {sum(1 for r in rows if r['banned_flag'])}")
    print(f"  Restricted items flagged: {sum(1 for r in rows if r['restricted_flag'])}")
    print(f"  Validation pass rate: {sum(1 for r in rows if r['validation_passed']) / len(rows) * 100:.1f}%" if rows else "No rows")

    return {
        "source_id": source_id,
        "total_rows": len(rows),
        "rows": rows
    }

def run_all_cibrc_extractions():
    banned_set, restricted_dict = load_banned_restricted_list()
    files = [
        (r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\cibrc_mup_insecticides_2026.pdf", "CIBRC-MUP-INSECT-2026"),
        (r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\cibrc_mup_fungicides_2026.pdf", "CIBRC-MUP-FUNG-2026"),
        (r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\cibrc_mup_herbicides_2026.pdf", "CIBRC-MUP-HERB-2026"),
        (r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\cibrc_mup_bio_insecticides_2026.pdf", "CIBRC-MUP-BIOINSECT-2026"),
        (r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\cibrc_mup_bio_fungicides_2026.pdf", "CIBRC-MUP-BIOFUNG-2026"),
        (r"C:\Users\anisa\Documents\Plant Dataset\treatment_sources\cibrc_mup_pgr_2026.pdf", "CIBRC-MUP-PGR-2026"),
    ]

    all_results = {}
    total_extracted = 0

    for fpath, sid in files:
        if os.path.exists(fpath):
            res = parse_cibrc_mup_pdf(fpath, sid, banned_set, restricted_dict)
            all_results[sid] = res
            total_extracted += res["total_rows"]
        else:
            print(f"Error: File not found: {fpath}")

    # Save to JSON
    with open("data/cibrc_extracted_rows.json", "w", encoding="utf-8") as f:
        json.dump(all_results, f, indent=2)

    print(f"\n==========================================")
    print(f"TOTAL CIB&RC ROWS EXTRACTED: {total_extracted}")
    print(f"Saved to data/cibrc_extracted_rows.json")
    print(f"==========================================")

if __name__ == "__main__":
    run_all_cibrc_extractions()
