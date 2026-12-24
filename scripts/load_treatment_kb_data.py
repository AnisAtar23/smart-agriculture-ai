"""
Treatment Knowledge Base Database Population Script (Phase T3)
Loads:
1. Wave 1 Crops into crop table
2. Coverage Matrix problems into problem table
3. CIB&RC chemical registry rows into chemical_registry_row table
4. NIPHM IPM items into management_item table
5. Economic Threshold Levels (ETL) into threshold table
"""
import os
import sys
import csv
import json
from datetime import datetime

sys.path.insert(0, 'backend')
from app.db.session import SessionLocal
from app.db.models.knowledge import Crop
from app.db.models.treatment_knowledge import (
    Source,
    Problem,
    ManagementItem,
    ChemicalRegistryRow,
    Threshold
)

WAVE1_CROPS = [
    {"name": "Tomato", "scientific_name": "Solanum lycopersicum", "description": "Solanaceous vegetable, major horticultural crop in Maharashtra."},
    {"name": "Soybean", "scientific_name": "Glycine max", "description": "Major Kharif oilseed in Maharashtra (Vidarbha, Marathwada)."},
    {"name": "Cotton", "scientific_name": "Gossypium hirsutum", "description": "White Gold, cash crop of Vidarbha and Marathwada."},
    {"name": "Chickpea", "scientific_name": "Cicer arietinum", "description": "Premier Rabi pulse crop across rainfed black soils."},
    {"name": "Pigeonpea", "scientific_name": "Cajanus cajan", "description": "Key Kharif pulse intercropped with soybean/cotton."},
    {"name": "Rice", "scientific_name": "Oryza sativa", "description": "Staple cereal of Konkan and eastern Vidarbha."},
    {"name": "Chilli", "scientific_name": "Capsicum annuum", "description": "High-value spice and cash crop across Khandesh and Marathwada."},
    {"name": "Onion", "scientific_name": "Allium cepa", "description": "Major commercial vegetable crop centered in Nashik and Pune."},
    {"name": "Sugarcane", "scientific_name": "Saccharum officinarum", "description": "High-water perennial cash crop of Western Maharashtra irrigated belt."},
]

def load_data():
    db = SessionLocal()
    print("Connecting to database for data loading...")

    # 1. Populate/Verify Crops
    crop_map = {}
    for c in WAVE1_CROPS:
        existing = db.query(Crop).filter(Crop.name.ilike(c["name"])).first()
        if not existing:
            existing = Crop(
                name=c["name"],
                scientific_name=c["scientific_name"],
                description=c["description"]
            )
            db.add(existing)
            db.flush()
            print(f"Added new Crop: {c['name']} (id={existing.id})")
        crop_map[c["name"].lower()] = existing.id
        # Also map common aliases
        if c["name"] == "Chickpea":
            crop_map["gram"] = existing.id
            crop_map["bengal gram"] = existing.id
        elif c["name"] == "Pigeonpea":
            crop_map["arhar"] = existing.id
            crop_map["red gram"] = existing.id
        elif c["name"] == "Rice":
            crop_map["paddy"] = existing.id
            crop_map["rice (paddy)"] = existing.id
        elif c["name"] == "Soybean":
            crop_map["soyabean"] = existing.id

    db.commit()

    # 2. Populate Problems from coverage_matrix.csv
    problem_map = {}  # (crop_name_lower, problem_name_lower) -> problem_id
    cov_path = "data/coverage_matrix.csv"
    if os.path.exists(cov_path):
        with open(cov_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            prob_count = 0
            for row in reader:
                crop_name = row.get("crop", "").strip()
                crop_id = crop_map.get(crop_name.lower())
                if not crop_id:
                    continue

                prob_name_en = row.get("problem_name_en", "").strip()
                category = row.get("category", "fungal").strip().lower()
                source_id = row.get("source_id", "NIPHM-IPM-SOYBEAN").strip()

                # Verify source exists
                src = db.query(Source).filter(Source.id == source_id).first()
                if not src:
                    source_id = "NIPHM-IPM-SOYBEAN"

                existing_prob = db.query(Problem).filter(
                    Problem.crop_id == crop_id,
                    Problem.name_en == prob_name_en
                ).first()

                if not existing_prob:
                    new_prob = Problem(
                        crop_id=crop_id,
                        name_en=prob_name_en,
                        name_mr=row.get("problem_name_mr", "").strip(),
                        name_hi=row.get("problem_name_en", "").strip(),
                        scientific_name=row.get("scientific_name", "").strip(),
                        category=category,
                        symptoms=row.get("symptoms", "").strip(),
                        favorable_conditions=row.get("favorable_conditions", "").strip(),
                        source_id=source_id,
                        version=1
                    )
                    db.add(new_prob)
                    db.flush()
                    problem_map[(crop_name.lower(), prob_name_en.lower())] = new_prob.id
                    prob_count += 1
                else:
                    problem_map[(crop_name.lower(), prob_name_en.lower())] = existing_prob.id

            db.commit()
            print(f"Loaded {prob_count} problems from coverage_matrix.csv. Total in DB: {db.query(Problem).count()}")

    # 3. Populate Chemical Registry Rows from cibrc_extracted_rows.json
    cibrc_path = "data/cibrc_extracted_rows.json"
    if os.path.exists(cibrc_path):
        with open(cibrc_path, "r", encoding="utf-8") as f:
            cibrc_data = json.load(f)

        chem_count = 0
        for sid, sdata in cibrc_data.items():
            rows = sdata.get("rows", [])
            for r in rows:
                # Check for existing
                existing_chem = db.query(ChemicalRegistryRow).filter(
                    ChemicalRegistryRow.crop == r["crop"],
                    ChemicalRegistryRow.target_pest == r["target_pest"],
                    ChemicalRegistryRow.active_ingredient == r["active_ingredient"],
                    ChemicalRegistryRow.formulation == r["formulation"],
                    ChemicalRegistryRow.source_id == sid
                ).first()

                if not existing_chem:
                    chem_row = ChemicalRegistryRow(
                        crop=r["crop"],
                        target_pest=r["target_pest"],
                        active_ingredient=r["active_ingredient"],
                        formulation=r["formulation"],
                        dose_ai_g_per_ha=r.get("dose_ai_g_per_ha"),
                        dose_formulation_per_ha=r.get("dose_formulation_per_ha"),
                        unit=r.get("unit", "g/ha"),
                        dilution_l_per_ha=r.get("dilution_l_per_ha"),
                        dose_per_liter=r.get("dose_per_liter"),
                        dose_per_liter_unit=r.get("dose_per_liter_unit"),
                        phi_days=r.get("phi_days"),
                        method="Foliar spray",
                        banned_flag=r.get("banned_flag", False),
                        restricted_flag=r.get("restricted_flag", False),
                        restriction_details=r.get("restriction_details", ""),
                        source_id=sid,
                        source_asof_date=r.get("source_asof_date", "2026-09-30"),
                        page=r.get("page"),
                        quote=r.get("quote")
                    )
                    db.add(chem_row)
                    chem_count += 1

        db.commit()
        print(f"Loaded {chem_count} chemical registry rows from CIB&RC. Total in DB: {db.query(ChemicalRegistryRow).count()}")

    # 4. Populate NIPHM IPM Management Items
    niphm_path = "data/niphm_extracted_ipm.json"
    if os.path.exists(niphm_path):
        with open(niphm_path, "r", encoding="utf-8") as f:
            niphm_data = json.load(f)

        item_count = 0
        etl_count = 0

        for crop_name, cdata in niphm_data.items():
            cid = crop_map.get(crop_name.lower())
            if not cid:
                continue

            # Find or fallback to first problem for this crop
            default_prob = db.query(Problem).filter(Problem.crop_id == cid).first()
            if not default_prob:
                continue

            # Load Management Items
            items = cdata.get("items", [])
            for itm in items:
                # Find best matching problem
                target = itm.get("target_problem", "")
                target_prob = db.query(Problem).filter(
                    Problem.crop_id == cid,
                    Problem.name_en.ilike(f"%{target}%")
                ).first() or default_prob

                # Create item
                m_item = ManagementItem(
                    problem_id=target_prob.id,
                    type=itm.get("type", "cultural"),
                    text=itm.get("text", ""),
                    stage=itm.get("stage", "vegetative"),
                    source_id=cdata.get("source_id", "NIPHM-IPM-SOYBEAN"),
                    page=itm.get("page"),
                    quote=itm.get("quote", ""),
                    review_status="needs_review"  # Tier B requirement
                )
                db.add(m_item)
                item_count += 1

            # Load Thresholds
            thresholds = cdata.get("thresholds", [])
            for th in thresholds:
                t_prob = db.query(Problem).filter(
                    Problem.crop_id == cid,
                    Problem.name_en.ilike(f"%{th.get('pest_name', '')}%")
                ).first() or default_prob

                t_row = Threshold(
                    problem_id=t_prob.id,
                    crop=crop_name,
                    pest_name=th.get("pest_name", "Major Pest"),
                    etl_value=th.get("etl_value", 1.0),
                    unit=th.get("unit", "count"),
                    sampling_method=th.get("sampling_method", "AESA Scouting"),
                    action_trigger=th.get("action_trigger", "Initiate IPM control"),
                    source_id=cdata.get("source_id", "NIPHM-IPM-SOYBEAN"),
                    page=th.get("page"),
                    quote=th.get("quote", "")
                )
                db.add(t_row)
                etl_count += 1

        db.commit()
        print(f"Loaded {item_count} management items. Total in DB: {db.query(ManagementItem).count()}")
        print(f"Loaded {etl_count} threshold items. Total in DB: {db.query(Threshold).count()}")

    db.close()
    print("\nDatabase Population Completed Successfully!")

if __name__ == "__main__":
    load_data()

