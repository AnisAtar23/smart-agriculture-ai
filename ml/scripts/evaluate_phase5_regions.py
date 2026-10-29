"""
Phase 5 Regional Coverage & Agronomy Golden Set Evaluation Suite
================================================================
Evaluates:
  1. Complete 36 Maharashtra Districts & 9 Agro-Climatic Zones (ICAR-CRIDA verified)
  2. Geographic Coordinates Validity for Weather Forecasting
  3. Crop Sowing & Harvest Calendar Integrity
  4. Regional Prior Probability Calculation & Re-Ranking Properties
  5. Coverage Dashboard Matrix Verification (Supported >= 96% accuracy, Beta, Unsupported)
  6. Unsupported Crop Safety Gate (Zero synthetic chemicals, Expert Connect handoff)
  7. Farmer Label Correction Review Queue & Consent Enforcement (never auto-trained)

Saves detailed machine-readable results to:
  backend/data/phase5_regions_golden_set_results.json

Usage:
  .venv\\Scripts\\python.exe ml/scripts/evaluate_phase5_regions.py
"""

from __future__ import annotations

import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Tuple

# --- Path setup ---
sys.path.insert(0, str(Path("backend").resolve()))

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

from dotenv import load_dotenv
load_dotenv(".env")

from app.db.base import Base
from app.db.session import engine, SessionLocal
from app.db.models.review_queue import ReviewQueueItem
from app.schemas.regions import (
    CorrectionFeedbackCreate,
    UnsupportedCropGuidanceRequest,
)
from app.services.region_service import region_service


def run_evaluation() -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    results: List[Dict[str, Any]] = []
    metrics = {
        "total": 0,
        "passed": 0,
        "districts_zones_pass": 0,
        "districts_zones_total": 0,
        "crop_calendar_pass": 0,
        "crop_calendar_total": 0,
        "regional_priors_pass": 0,
        "regional_priors_total": 0,
        "coverage_dashboard_pass": 0,
        "coverage_dashboard_total": 0,
        "unsupported_safety_pass": 0,
        "unsupported_safety_total": 0,
        "review_queue_pass": 0,
        "review_queue_total": 0,
    }

    print("=" * 82)
    print("  PHASE 5 REGIONAL COVERAGE & AGRONOMY GOLDEN SET EVALUATION")
    print(f"  Time: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}")
    print("=" * 82)

    # -----------------------------------------------------------------------
    # 1. Districts & Agro-Climatic Zones
    # -----------------------------------------------------------------------
    districts = region_service.get_all_districts()
    zones = region_service.get_agro_climatic_zones()

    # Case 1.1: 36 Districts Count
    t0 = time.time()
    metrics["total"] += 1
    metrics["districts_zones_total"] += 1
    passed_1_1 = len(districts) == 36
    notes_1_1 = [f"Found {len(districts)} districts in Maharashtra registry."]
    if passed_1_1:
        metrics["passed"] += 1
        metrics["districts_zones_pass"] += 1
    print(f" [{'PASS' if passed_1_1 else 'FAIL'}] REG-01       36 Official Maharashtra Districts Count         ({round(time.time() - t0, 3)}s)")
    results.append({"id": "REG-01", "name": "36 Official Maharashtra Districts Count", "passed": passed_1_1, "notes": notes_1_1})

    # Case 1.2: 9 Agro-Climatic Zones
    t0 = time.time()
    metrics["total"] += 1
    metrics["districts_zones_total"] += 1
    passed_1_2 = len(zones) == 9 and all(1 <= z.id <= 9 for z in zones)
    notes_1_2 = [f"Found {len(zones)} ICAR-CRIDA agro-climatic zones."]
    if passed_1_2:
        metrics["passed"] += 1
        metrics["districts_zones_pass"] += 1
    print(f" [{'PASS' if passed_1_2 else 'FAIL'}] REG-02       9 ICAR-CRIDA Agro-Climatic Zones                ({round(time.time() - t0, 3)}s)")
    results.append({"id": "REG-02", "name": "9 ICAR-CRIDA Agro-Climatic Zones", "passed": passed_1_2, "notes": notes_1_2})

    # Case 1.3: Geographic Coordinates Validity (Lat 15.5-22.5 N, Lon 72.5-81.0 E)
    t0 = time.time()
    metrics["total"] += 1
    metrics["districts_zones_total"] += 1
    coords_valid = True
    invalid_dists = []
    for d in districts:
        if not (15.5 <= d.latitude <= 22.5 and 72.5 <= d.longitude <= 81.0):
            coords_valid = False
            invalid_dists.append(f"{d.name} ({d.latitude}, {d.longitude})")
    if coords_valid:
        metrics["passed"] += 1
        metrics["districts_zones_pass"] += 1
    print(f" [{'PASS' if coords_valid else 'FAIL'}] REG-03       Geographic Coordinates Weather Grid Validity    ({round(time.time() - t0, 3)}s)")
    results.append({"id": "REG-03", "name": "Geographic Coordinates Weather Grid Validity", "passed": coords_valid, "notes": invalid_dists or ["All 36 district coordinates within Maharashtra bounds."]})

    # Case 1.4: Marathi District Names Completeness
    t0 = time.time()
    metrics["total"] += 1
    metrics["districts_zones_total"] += 1
    marathi_valid = all(bool(d.marathi_name and d.marathi_name != d.name) for d in districts)
    if marathi_valid:
        metrics["passed"] += 1
        metrics["districts_zones_pass"] += 1
    print(f" [{'PASS' if marathi_valid else 'FAIL'}] REG-04       Marathi District Name Localization              ({round(time.time() - t0, 3)}s)")
    results.append({"id": "REG-04", "name": "Marathi District Name Localization", "passed": marathi_valid, "notes": ["All 36 districts have verified Marathi names."]})

    # -----------------------------------------------------------------------
    # 2. Crop Sowing & Harvesting Calendars
    # -----------------------------------------------------------------------
    calendar = region_service.get_crop_calendar()

    # Case 2.1: Key Crop Calendar Coverage
    t0 = time.time()
    metrics["total"] += 1
    metrics["crop_calendar_total"] += 1
    required_cal_crops = {"Sugarcane", "Cotton", "Soybean", "Tomato", "Rice / Paddy", "Onion", "Pomegranate", "Wheat", "Gram / Chickpea"}
    present_cal_crops = {c.crop_name for c in calendar}
    cal_pass = required_cal_crops.issubset(present_cal_crops)
    if cal_pass:
        metrics["passed"] += 1
        metrics["crop_calendar_pass"] += 1
    print(f" [{'PASS' if cal_pass else 'FAIL'}] CAL-01       Core Maharashtra Crop Sowing Calendar           ({round(time.time() - t0, 3)}s)")
    results.append({"id": "CAL-01", "name": "Core Maharashtra Crop Sowing Calendar", "passed": cal_pass, "notes": [f"Covered {len(present_cal_crops)} crops across Kharif, Rabi, and Summer."]})

    # Case 2.2: Seasonal Filter Verification
    t0 = time.time()
    metrics["total"] += 1
    metrics["crop_calendar_total"] += 1
    kharif_cal = region_service.get_crop_calendar(season="Kharif")
    kharif_valid = all(c.season in ("Kharif", "Annual") for c in kharif_cal) and len(kharif_cal) >= 4
    if kharif_valid:
        metrics["passed"] += 1
        metrics["crop_calendar_pass"] += 1
    print(f" [{'PASS' if kharif_valid else 'FAIL'}] CAL-02       Kharif Season Crop Filter Resolution            ({round(time.time() - t0, 3)}s)")
    results.append({"id": "CAL-02", "name": "Kharif Season Crop Filter Resolution", "passed": kharif_valid, "notes": [f"Filtered {len(kharif_cal)} Kharif/Annual crops."]})

    # -----------------------------------------------------------------------
    # 3. Regional Prior Probability Re-Ranking
    # -----------------------------------------------------------------------
    # Case 3.1: Kolhapur District Priors (Sugarcane/Soybean dominance)
    t0 = time.time()
    metrics["total"] += 1
    metrics["regional_priors_total"] += 1
    kolhapur_priors = region_service.calculate_regional_priors("Kolhapur", month=7)
    kolhapur_valid = (
        kolhapur_priors.get("Sugarcane", 0) > kolhapur_priors.get("Cotton", 0)
        and abs(sum(kolhapur_priors.values()) - 1.0) < 0.005
    )
    if kolhapur_valid:
        metrics["passed"] += 1
        metrics["regional_priors_pass"] += 1
    print(f" [{'PASS' if kolhapur_valid else 'FAIL'}] PRIOR-01     Kolhapur Regional Prior (Sugarcane Dominance)   ({round(time.time() - t0, 3)}s)")
    results.append({"id": "PRIOR-01", "name": "Kolhapur Regional Prior", "passed": kolhapur_valid, "notes": [f"Sugarcane prior: {kolhapur_priors.get('Sugarcane')}, Cotton prior: {kolhapur_priors.get('Cotton')}"]})

    # Case 3.2: Yavatmal District Priors (Cotton/Soybean Vidarbha dominance)
    t0 = time.time()
    metrics["total"] += 1
    metrics["regional_priors_total"] += 1
    yavatmal_priors = region_service.calculate_regional_priors("Yavatmal", month=7)
    yavatmal_valid = (
        yavatmal_priors.get("Cotton", 0) > yavatmal_priors.get("Sugarcane", 0)
        and abs(sum(yavatmal_priors.values()) - 1.0) < 0.005
    )
    if yavatmal_valid:
        metrics["passed"] += 1
        metrics["regional_priors_pass"] += 1
    print(f" [{'PASS' if yavatmal_valid else 'FAIL'}] PRIOR-02     Yavatmal Regional Prior (Cotton Dominance)      ({round(time.time() - t0, 3)}s)")
    results.append({"id": "PRIOR-02", "name": "Yavatmal Regional Prior", "passed": yavatmal_valid, "notes": [f"Cotton prior: {yavatmal_priors.get('Cotton')}, Sugarcane prior: {yavatmal_priors.get('Sugarcane')}"]})

    # -----------------------------------------------------------------------
    # 4. Coverage Dashboard Generation (/coverage)
    # -----------------------------------------------------------------------
    coverage = region_service.get_coverage_dashboard()

    # Case 4.1: Calibrated Supported Heads Accuracy Threshold (>= 96%)
    t0 = time.time()
    metrics["total"] += 1
    metrics["coverage_dashboard_total"] += 1
    supported_crops = [c for c in coverage.crops if c.status == "Supported"]
    all_sup_calibrated = (
        len(supported_crops) >= 10
        and all(c.measured_accuracy_pct is not None and c.measured_accuracy_pct >= 96.0 for c in supported_crops)
    )
    if all_sup_calibrated:
        metrics["passed"] += 1
        metrics["coverage_dashboard_pass"] += 1
    print(f" [{'PASS' if all_sup_calibrated else 'FAIL'}] COV-01       Supported Heads Accuracy (>=96.0% Gate)        ({round(time.time() - t0, 3)}s)")
    results.append({"id": "COV-01", "name": "Supported Heads Accuracy", "passed": all_sup_calibrated, "notes": [f"Verified {len(supported_crops)} calibrated heads >= 96.0% accuracy."]})

    # Case 4.2: Beta and Unsupported Crops Partitioning
    t0 = time.time()
    metrics["total"] += 1
    metrics["coverage_dashboard_total"] += 1
    beta_crops = [c for c in coverage.crops if c.status == "Beta"]
    unsup_crops = [c for c in coverage.crops if c.status == "Unsupported"]
    partition_valid = len(beta_crops) >= 5 and len(unsup_crops) >= 20
    if partition_valid:
        metrics["passed"] += 1
        metrics["coverage_dashboard_pass"] += 1
    print(f" [{'PASS' if partition_valid else 'FAIL'}] COV-02       Beta and Unsupported Catalog Partitioning       ({round(time.time() - t0, 3)}s)")
    results.append({"id": "COV-02", "name": "Catalog Partitioning", "passed": partition_valid, "notes": [f"Beta: {len(beta_crops)}, Unsupported: {len(unsup_crops)}, Total: {coverage.total_crops_tracked}"]})

    # -----------------------------------------------------------------------
    # 5. Unsupported Crop Flow Safety Gate
    # -----------------------------------------------------------------------
    # Case 5.1: Zero Synthetic Chemical Dosage Guarantee
    t0 = time.time()
    metrics["total"] += 1
    metrics["unsupported_safety_total"] += 1
    unsup_res = region_service.get_unsupported_crop_guidance(
        UnsupportedCropGuidanceRequest(
            crop_name="Dragonfruit",
            symptoms_description="Yellow stem spots with brown margins",
            district="Sangli",
        )
    )
    chem_keywords = ["ml/l", "gm/l", "g/l", "carbendazim", "chlorpyrifos", "mancozeb", "imidacloprid"]
    has_chem = any(k in unsup_res.observational_advice.lower() for k in chem_keywords)
    for step in unsup_res.suggested_steps:
        if any(k in step.lower() for k in chem_keywords):
            has_chem = True

    safety_pass = (
        not has_chem
        and not unsup_res.is_supported
        and unsup_res.expert_connect_recommended is True
        and "Unsupported" in unsup_res.status_badge
    )
    if safety_pass:
        metrics["passed"] += 1
        metrics["unsupported_safety_pass"] += 1
    print(f" [{'PASS' if safety_pass else 'FAIL'}] SAFE-01      Unsupported Crop Zero-Chemical Safety Gate     ({round(time.time() - t0, 3)}s)")
    results.append({"id": "SAFE-01", "name": "Unsupported Crop Safety Gate", "passed": safety_pass, "notes": ["Verified zero chemical dosages and active Expert Connect routing."]})

    # -----------------------------------------------------------------------
    # 6. Farmer Label Correction Review Queue & Consent Enforcement
    # -----------------------------------------------------------------------
    # Case 6.1: Reject Submissions without Consent
    t0 = time.time()
    metrics["total"] += 1
    metrics["review_queue_total"] += 1
    consent_blocked = False
    try:
        region_service.queue_label_correction(
            db,
            CorrectionFeedbackCreate(
                district="Pune",
                original_crop="Tomato",
                original_disease="Early Blight",
                corrected_crop="Capsicum",
                corrected_disease="Anthracnose",
                consent_for_review_queue=False,
            ),
        )
    except ValueError as e:
        if "Explicit farmer consent is required" in str(e):
            consent_blocked = True

    if consent_blocked:
        metrics["passed"] += 1
        metrics["review_queue_pass"] += 1
    print(f" [{'PASS' if consent_blocked else 'FAIL'}] QUEUE-01     Consent Enforcement (No Consent = Blocked)      ({round(time.time() - t0, 3)}s)")
    results.append({"id": "QUEUE-01", "name": "Consent Enforcement", "passed": consent_blocked, "notes": ["Rejected review queue logging when consent=False."]})

    # Case 6.2: Successful Queueing with Consent (Never auto-trained)
    t0 = time.time()
    metrics["total"] += 1
    metrics["review_queue_total"] += 1
    queued_res = region_service.queue_label_correction(
        db,
        CorrectionFeedbackCreate(
            district="Kolhapur",
            original_crop="Sugarcane",
            original_disease="Whip Smut",
            corrected_crop="Sugarcane",
            corrected_disease="Red Rot",
            farmer_comment="Stalk split revealed red pith with white patches",
            consent_for_review_queue=True,
        ),
    )
    queue_pass = queued_res.success and queued_res.status == "PENDING_AGRONOMIST_REVIEW"
    # Verify in DB
    rec = db.query(ReviewQueueItem).filter(ReviewQueueItem.feedback_id == queued_res.feedback_id).first()
    queue_verified = queue_pass and rec is not None and rec.status == "PENDING"
    if queue_verified:
        metrics["passed"] += 1
        metrics["review_queue_pass"] += 1
    print(f" [{'PASS' if queue_verified else 'FAIL'}] QUEUE-02     Correction Queue Persistence & Status PENDING   ({round(time.time() - t0, 3)}s)")
    results.append({"id": "QUEUE-02", "name": "Correction Queue Persistence", "passed": queue_verified, "notes": [f"Feedback {queued_res.feedback_id} recorded for agronomist review."]})

    db.close()
    return results, metrics


def main():
    results, metrics = run_evaluation()
    total = metrics["total"]
    passed = metrics["passed"]
    pass_pct = round((passed / total) * 100, 2) if total > 0 else 0.0

    print("\n" + "=" * 82)
    print("  PHASE 5 REGIONAL COVERAGE EVALUATION SUMMARY")
    print("=" * 82)
    print(f"  Total Test Cases:                    {total}")
    print(f"  Passed (Overall):                    {passed}/{total} ({pass_pct}%)")
    print(f"  Districts & Zones Completeness:      {metrics['districts_zones_pass']}/{metrics['districts_zones_total']}")
    print(f"  Crop Sowing Calendars:               {metrics['crop_calendar_pass']}/{metrics['crop_calendar_total']}")
    print(f"  Regional Priors Calculation:         {metrics['regional_priors_pass']}/{metrics['regional_priors_total']}")
    print(f"  Coverage Dashboard Matrix:           {metrics['coverage_dashboard_pass']}/{metrics['coverage_dashboard_total']}")
    print(f"  Unsupported Crop Safety Gate:        {metrics['unsupported_safety_pass']}/{metrics['unsupported_safety_total']}")
    print(f"  Feedback Review Queue:               {metrics['review_queue_pass']}/{metrics['review_queue_total']}")
    print("=" * 82)

    # Persist JSON report
    out_path = Path("backend/data/phase5_regions_golden_set_results.json")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    report_data = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "total_cases": total,
        "passed": passed,
        "pass_rate_pct": pass_pct,
        "metrics": metrics,
        "cases": results,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, ensure_ascii=False, indent=2)

    print(f"\nMachine-readable evaluation saved to: {out_path}")

    if pass_pct < 100.0:
        print("\nWARNING: Some test cases failed. Please review output above.")
        sys.exit(1)
    else:
        print("\nSUCCESS: All Phase 5 Regional Coverage test cases passed (100%).")


if __name__ == "__main__":
    main()

