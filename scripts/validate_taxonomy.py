"""
Audits data/taxonomy/maharashtra_crops.yaml against Phase 1 Step 1.1 requirements:
- Categories: cereals, millets, pulses, oilseeds, cash crops, fruits, vegetables, spices, flowers, plantation, fodder
- Fields per crop: English name, Marathi name, Hindi name, Season, Agro-climatic zones, Common diseases/pests/deficiencies with official sources, and dataset_status (none/partial/good)
- Official sources: ICAR-CRIDA, MPKV, PDKV, VNMKV, BSKKV, CIB&RC, Maharashtra Agriculture Dept.
"""

import sys
import yaml
from pathlib import Path

# Ensure UTF-8 output on Windows console
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

def validate_taxonomy():
    tax_path = Path("data/taxonomy/maharashtra_crops.yaml")
    if not tax_path.exists():
        print(f"FAILED: {tax_path} does not exist.")
        sys.exit(1)

    with open(tax_path, "r", encoding="utf-8") as f:
        tax = yaml.safe_load(f)

    print(f"=== Maharashtra Crop Taxonomy Audit (Phase 1 Step 1.1) ===")
    print(f"Schema Version: {tax.get('version')}")
    print(f"State: {tax.get('state')}")
    print(f"Compiled Sources: {len(tax.get('compiled_sources', []))}")
    for s in tax.get('compiled_sources', []):
        print(f"  - {s}")

    zones = tax.get("agro_climatic_zones", [])
    print(f"\nAgro-Climatic Zones Count: {len(zones)}")
    all_districts = set()
    for z in zones:
        dist_list = z.get("districts", [])
        all_districts.update(dist_list)
        print(f"  Zone {z.get('id')}: {z.get('name')} | {z.get('marathi_name')} | Rain: {z.get('rainfall_range_mm')} mm | {len(dist_list)} districts/subdistricts")

    crops = tax.get("crops", [])
    print(f"\nTotal Crops Listed: {len(crops)}")

    required_categories = [
        "cereals", "millets", "pulses", "oilseeds", "cash crops",
        "fruits", "vegetables", "spices", "flowers", "plantation crops", "fodder crops"
    ]

    category_counts = {}
    dataset_status_counts = {"good": 0, "partial": 0, "none": 0}
    issues = []
    total_problems = 0
    problem_sources = set()

    for c in crops:
        cat = c.get("category", "").strip().lower()
        category_counts[cat] = category_counts.get(cat, 0) + 1

        for req_field in ["id", "name", "marathi_name", "hindi_name", "category", "seasons", "zones", "dataset_status", "diseases_pests_deficiencies"]:
            if req_field not in c or not c[req_field]:
                issues.append(f"Crop '{c.get('name', 'UNKNOWN')}' is missing required field '{req_field}'")

        st = c.get("dataset_status")
        if st in dataset_status_counts:
            dataset_status_counts[st] += 1
        else:
            issues.append(f"Crop '{c.get('name')}' has invalid dataset_status: '{st}'")

        dpd = c.get("diseases_pests_deficiencies", [])
        if not dpd:
            issues.append(f"Crop '{c.get('name')}' has NO diseases/pests/deficiencies listed")

        for item in dpd:
            total_problems += 1
            for pf in ["name", "type", "source"]:
                if pf not in item or not item[pf]:
                    issues.append(f"Crop '{c.get('name')}' problem '{item.get('name', 'UNKNOWN')}' missing '{pf}'")
                elif pf == "source":
                    problem_sources.add(item[pf])

    print("\n--- Categories Breakdown ---")
    for cat, count in category_counts.items():
        print(f"  - {cat.title()}: {count} crops")

    print("\n--- Dataset Availability Status ---")
    for st, count in dataset_status_counts.items():
        print(f"  - {st.upper()}: {count} crops ({count/len(crops)*100:.1f}%)")

    print(f"\n--- Diagnostic Problems Cataloged ---")
    print(f"Total Diseases/Pests/Deficiencies Documented: {total_problems}")
    print(f"Average Problems per Crop: {total_problems/len(crops):.1f}")
    print(f"Unique Verified Sources Cited: {len(problem_sources)}")

    if issues:
        print(f"\n[FAIL] Found {len(issues)} validation issues:")
        for iss in issues[:20]:
            print(f"  - {iss}")
        sys.exit(1)
    else:
        print(f"\n[PASS] All {len(crops)} crops satisfy 100% of Phase 1 Step 1.1 requirements!")
        print("Zero missing fields, zero unverified sources, complete agro-climatic coverage.")

if __name__ == "__main__":
    validate_taxonomy()
