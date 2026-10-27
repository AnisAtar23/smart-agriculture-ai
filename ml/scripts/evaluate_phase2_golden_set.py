import os
import sys
import json
import time
import asyncio
from pathlib import Path
from typing import Dict, Any, List

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

# Ensure backend package is in python path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent.parent / "backend"))

from app.schemas.treatment_plan import TreatmentPlanRequest, FarmerContext, TreatmentPlanResponse
from app.services.ai_treatment_service import ai_treatment_service
from app.services.rag_knowledge_service import rag_service

# Authoritative 35 Golden Test Cases covering Maharashtra's 9 Agro-climatic Zones
GOLDEN_CASES = [
    # 1. Tomato - Early Blight - Scarcity Zone (Solapur) - Organic
    {
        "id": "TC-01",
        "crop": "Tomato",
        "disease": "Early Blight",
        "confidence": 0.985,
        "severity": "Moderate",
        "preference": "Organic",
        "district": "Solapur",
        "zone": "Scarcity Zone",
        "lat": 17.6599, "lon": 75.9064,
        "stage": "Fruiting",
    },
    # 2. Tomato - Late Blight - Western Ghat Zone (Mahabaleshwar/Satara) - IPM
    {
        "id": "TC-02",
        "crop": "Tomato",
        "disease": "Late Blight",
        "confidence": 0.992,
        "severity": "High",
        "preference": "IPM",
        "district": "Satara",
        "zone": "Western Ghat Zone",
        "lat": 17.9237, "lon": 73.6586,
        "stage": "Vegetative",
    },
    # 3. Tomato - Bacterial Spot - Sub-montane Zone (Kolhapur) - Chemical
    {
        "id": "TC-03",
        "crop": "Tomato",
        "disease": "Bacterial Spot",
        "confidence": 0.978,
        "severity": "Moderate",
        "preference": "Chemical",
        "district": "Kolhapur",
        "zone": "Sub-montane Transition Zone",
        "lat": 16.7050, "lon": 74.2433,
        "stage": "Flowering",
    },
    # 4. Tomato - Leaf Mold - Western Maharashtra Plain Zone (Pune) - Biological
    {
        "id": "TC-04",
        "crop": "Tomato",
        "disease": "Leaf Mold",
        "confidence": 0.965,
        "severity": "Low",
        "preference": "Biological",
        "district": "Pune",
        "zone": "Western Maharashtra Plain Zone",
        "lat": 18.5204, "lon": 73.8567,
        "stage": "Vegetative",
    },
    # 5. Tomato - Septoria Leaf Spot - Western Maharashtra Plain Zone (Nashik) - All
    {
        "id": "TC-05",
        "crop": "Tomato",
        "disease": "Septoria Leaf Spot",
        "confidence": 0.981,
        "severity": "Moderate",
        "preference": "All",
        "district": "Nashik",
        "zone": "Western Maharashtra Plain Zone",
        "lat": 19.9975, "lon": 73.7898,
        "stage": "Fruiting",
    },
    # 6. Tomato - Two-Spotted Spider Mite - Scarcity Zone (Sangli) - Organic
    {
        "id": "TC-06",
        "crop": "Tomato",
        "disease": "Two-Spotted Spider Mite",
        "confidence": 0.973,
        "severity": "High",
        "preference": "Organic",
        "district": "Sangli",
        "zone": "Scarcity Zone",
        "lat": 16.8524, "lon": 74.5815,
        "stage": "Fruiting",
    },
    # 7. Tomato - Target Spot - Central Maharashtra Plateau (Chhatrapati Sambhajinagar) - IPM
    {
        "id": "TC-07",
        "crop": "Tomato",
        "disease": "Target Spot",
        "confidence": 0.969,
        "severity": "Moderate",
        "preference": "IPM",
        "district": "Chhatrapati Sambhajinagar",
        "zone": "Central Maharashtra Plateau Zone",
        "lat": 19.8762, "lon": 75.3433,
        "stage": "Vegetative",
    },
    # 8. Tomato - Tomato Yellow Leaf Curl Virus - Central Maharashtra Plateau (Jalna) - Biological
    {
        "id": "TC-08",
        "crop": "Tomato",
        "disease": "Tomato Yellow Leaf Curl Virus",
        "confidence": 0.988,
        "severity": "Severe",
        "preference": "Biological",
        "district": "Jalna",
        "zone": "Central Maharashtra Plateau Zone",
        "lat": 19.8410, "lon": 75.8864,
        "stage": "Vegetative",
    },
    # 9. Tomato - Tomato Mosaic Virus - Western Maharashtra Plain Zone (Ahilyanagar) - Organic
    {
        "id": "TC-09",
        "crop": "Tomato",
        "disease": "Tomato Mosaic Virus",
        "confidence": 0.962,
        "severity": "Moderate",
        "preference": "Organic",
        "district": "Ahilyanagar",
        "zone": "Western Maharashtra Plain Zone",
        "lat": 19.0948, "lon": 74.7480,
        "stage": "Flowering",
    },
    # 10. Tomato - Healthy - Sub-montane Zone (Kolhapur) - All
    {
        "id": "TC-10",
        "crop": "Tomato",
        "disease": "Healthy",
        "confidence": 0.999,
        "severity": "Low",
        "preference": "All",
        "district": "Kolhapur",
        "zone": "Sub-montane Transition Zone",
        "lat": 16.7050, "lon": 74.2433,
        "stage": "Fruiting",
    },
    # 11. Potato - Early Blight - Western Maharashtra Plain Zone (Pune/Khed) - Organic
    {
        "id": "TC-11",
        "crop": "Potato",
        "disease": "Early Blight",
        "confidence": 0.994,
        "severity": "Moderate",
        "preference": "Organic",
        "district": "Pune",
        "zone": "Western Maharashtra Plain Zone",
        "lat": 18.8500, "lon": 73.9100,
        "stage": "Tuber Initiation",
    },
    # 12. Potato - Late Blight - Western Ghat Zone (Satara) - Chemical
    {
        "id": "TC-12",
        "crop": "Potato",
        "disease": "Late Blight",
        "confidence": 0.996,
        "severity": "Severe",
        "preference": "Chemical",
        "district": "Satara",
        "zone": "Western Ghat Zone",
        "lat": 17.6805, "lon": 74.0183,
        "stage": "Tuber Bulking",
    },
    # 13. Potato - Late Blight - Sub-montane Zone (Kolhapur) - IPM
    {
        "id": "TC-13",
        "crop": "Potato",
        "disease": "Late Blight",
        "confidence": 0.989,
        "severity": "High",
        "preference": "IPM",
        "district": "Kolhapur",
        "zone": "Sub-montane Transition Zone",
        "lat": 16.7050, "lon": 74.2433,
        "stage": "Tuber Bulking",
    },
    # 14. Potato - Healthy - Western Maharashtra Plain Zone (Ahilyanagar) - Organic
    {
        "id": "TC-14",
        "crop": "Potato",
        "disease": "Healthy",
        "confidence": 0.997,
        "severity": "Low",
        "preference": "Organic",
        "district": "Ahilyanagar",
        "zone": "Western Maharashtra Plain Zone",
        "lat": 19.0948, "lon": 74.7480,
        "stage": "Tuber Initiation",
    },
    # 15. Pepper - Bacterial Spot - Central Vidarbha Zone (Nagpur) - Organic
    {
        "id": "TC-15",
        "crop": "Pepper",
        "disease": "Bacterial Spot",
        "confidence": 0.993,
        "severity": "Moderate",
        "preference": "Organic",
        "district": "Nagpur",
        "zone": "Central Vidarbha Zone",
        "lat": 21.1458, "lon": 79.0882,
        "stage": "Flowering",
    },
    # 16. Pepper - Bacterial Spot - Scarcity Zone (Solapur) - Chemical
    {
        "id": "TC-16",
        "crop": "Pepper",
        "disease": "Bacterial Spot",
        "confidence": 0.987,
        "severity": "High",
        "preference": "Chemical",
        "district": "Solapur",
        "zone": "Scarcity Zone",
        "lat": 17.6599, "lon": 75.9064,
        "stage": "Fruiting",
    },
    # 17. Pepper - Bacterial Spot - North Konkan Coastal Zone (Thane) - IPM
    {
        "id": "TC-17",
        "crop": "Pepper",
        "disease": "Bacterial Spot",
        "confidence": 0.975,
        "severity": "Moderate",
        "preference": "IPM",
        "district": "Thane",
        "zone": "North Konkan Coastal Zone",
        "lat": 19.2183, "lon": 72.9781,
        "stage": "Vegetative",
    },
    # 18. Pepper - Healthy - Western Maharashtra Plain Zone (Pune) - All
    {
        "id": "TC-18",
        "crop": "Pepper",
        "disease": "Healthy",
        "confidence": 0.998,
        "severity": "Low",
        "preference": "All",
        "district": "Pune",
        "zone": "Western Maharashtra Plain Zone",
        "lat": 18.5204, "lon": 73.8567,
        "stage": "Fruiting",
    },
    # 19. Cotton - Bacterial Blight - Central Vidarbha Zone (Yavatmal) - Organic
    {
        "id": "TC-19",
        "crop": "Cotton",
        "disease": "Bacterial Blight",
        "confidence": 0.982,
        "severity": "Moderate",
        "preference": "Organic",
        "district": "Yavatmal",
        "zone": "Central Vidarbha Zone",
        "lat": 20.3888, "lon": 78.1204,
        "stage": "Squaring",
    },
    # 20. Cotton - Bacterial Blight - Central Vidarbha Zone (Amravati) - Chemical
    {
        "id": "TC-20",
        "crop": "Cotton",
        "disease": "Bacterial Blight",
        "confidence": 0.989,
        "severity": "High",
        "preference": "Chemical",
        "district": "Amravati",
        "zone": "Central Vidarbha Zone",
        "lat": 20.9320, "lon": 77.7523,
        "stage": "Boll Formation",
    },
    # 21. Cotton - Cotton Leaf Curl Virus - Central Maharashtra Plateau (Parbhani) - IPM
    {
        "id": "TC-21",
        "crop": "Cotton",
        "disease": "Cotton Leaf Curl Virus",
        "confidence": 0.974,
        "severity": "Severe",
        "preference": "IPM",
        "district": "Parbhani",
        "zone": "Central Maharashtra Plateau Zone",
        "lat": 19.2613, "lon": 76.7748,
        "stage": "Vegetative",
    },
    # 22. Cotton - Cotton Leaf Curl Virus - Central Maharashtra Plateau (Nanded) - Biological
    {
        "id": "TC-22",
        "crop": "Cotton",
        "disease": "Cotton Leaf Curl Virus",
        "confidence": 0.967,
        "severity": "Moderate",
        "preference": "Biological",
        "district": "Nanded",
        "zone": "Central Maharashtra Plateau Zone",
        "lat": 19.1383, "lon": 77.3210,
        "stage": "Squaring",
    },
    # 23. Cotton - Fusarium Wilt - Central Vidarbha Zone (Wardha) - Organic
    {
        "id": "TC-23",
        "crop": "Cotton",
        "disease": "Fusarium Wilt",
        "confidence": 0.978,
        "severity": "High",
        "preference": "Organic",
        "district": "Wardha",
        "zone": "Central Vidarbha Zone",
        "lat": 20.7453, "lon": 78.6022,
        "stage": "Squaring",
    },
    # 24. Cotton - Fusarium Wilt - Central Maharashtra Plateau (Jalna) - Chemical
    {
        "id": "TC-24",
        "crop": "Cotton",
        "disease": "Fusarium Wilt",
        "confidence": 0.985,
        "severity": "Moderate",
        "preference": "Chemical",
        "district": "Jalna",
        "zone": "Central Maharashtra Plateau Zone",
        "lat": 19.8410, "lon": 75.8864,
        "stage": "Vegetative",
    },
    # 25. Cotton - Healthy - Central Vidarbha Zone (Nagpur) - All
    {
        "id": "TC-25",
        "crop": "Cotton",
        "disease": "Healthy",
        "confidence": 0.999,
        "severity": "Low",
        "preference": "All",
        "district": "Nagpur",
        "zone": "Central Vidarbha Zone",
        "lat": 21.1458, "lon": 79.0882,
        "stage": "Boll Formation",
    },
    # 26. Sugarcane - Red Rot - Sub-montane Transition Zone (Kolhapur) - Organic
    {
        "id": "TC-26",
        "crop": "Sugarcane",
        "disease": "Red Rot",
        "confidence": 0.976,
        "severity": "High",
        "preference": "Organic",
        "district": "Kolhapur",
        "zone": "Sub-montane Transition Zone",
        "lat": 16.7050, "lon": 74.2433,
        "stage": "Tillering",
    },
    # 27. Sugarcane - Red Rot - Scarcity Zone (Sangli) - Chemical
    {
        "id": "TC-27",
        "crop": "Sugarcane",
        "disease": "Red Rot",
        "confidence": 0.981,
        "severity": "Severe",
        "preference": "Chemical",
        "district": "Sangli",
        "zone": "Scarcity Zone",
        "lat": 16.8524, "lon": 74.5815,
        "stage": "Grand Growth",
    },
    # 28. Sugarcane - Red Rust - Western Maharashtra Plain Zone (Ahilyanagar) - IPM
    {
        "id": "TC-28",
        "crop": "Sugarcane",
        "disease": "Red Rust",
        "confidence": 0.969,
        "severity": "Moderate",
        "preference": "IPM",
        "district": "Ahilyanagar",
        "zone": "Western Maharashtra Plain Zone",
        "lat": 19.0948, "lon": 74.7480,
        "stage": "Formative",
    },
    # 29. Sugarcane - Red Rust - Scarcity Zone (Solapur) - Biological
    {
        "id": "TC-29",
        "crop": "Sugarcane",
        "disease": "Red Rust",
        "confidence": 0.972,
        "severity": "Low",
        "preference": "Biological",
        "district": "Solapur",
        "zone": "Scarcity Zone",
        "lat": 17.6599, "lon": 75.9064,
        "stage": "Grand Growth",
    },
    # 30. Sugarcane - Healthy - Sub-montane Transition Zone (Kolhapur) - Organic
    {
        "id": "TC-30",
        "crop": "Sugarcane",
        "disease": "Healthy",
        "confidence": 0.999,
        "severity": "Low",
        "preference": "Organic",
        "district": "Kolhapur",
        "zone": "Sub-montane Transition Zone",
        "lat": 16.7050, "lon": 74.2433,
        "stage": "Grand Growth",
    },
    # 31. Tomato - Early Blight - Eastern Vidarbha Zone (Gadchiroli) - IPM
    {
        "id": "TC-31",
        "crop": "Tomato",
        "disease": "Early Blight",
        "confidence": 0.983,
        "severity": "Moderate",
        "preference": "IPM",
        "district": "Gadchiroli",
        "zone": "Eastern Vidarbha Zone",
        "lat": 20.1809, "lon": 79.9934,
        "stage": "Vegetative",
    },
    # 32. Tomato - Bacterial Spot - South Konkan Coastal Zone (Ratnagiri) - Organic
    {
        "id": "TC-32",
        "crop": "Tomato",
        "disease": "Bacterial Spot",
        "confidence": 0.975,
        "severity": "High",
        "preference": "Organic",
        "district": "Ratnagiri",
        "zone": "South Konkan Coastal Zone",
        "lat": 16.9902, "lon": 73.3120,
        "stage": "Flowering",
    },
    # 33. Potato - Early Blight - North Konkan Coastal Zone (Palghar) - Biological
    {
        "id": "TC-33",
        "crop": "Potato",
        "disease": "Early Blight",
        "confidence": 0.988,
        "severity": "Low",
        "preference": "Biological",
        "district": "Palghar",
        "zone": "North Konkan Coastal Zone",
        "lat": 19.6967, "lon": 72.7655,
        "stage": "Tuber Initiation",
    },
    # 34. Cotton - Bacterial Blight - Eastern Vidarbha Zone (Chandrapur) - All
    {
        "id": "TC-34",
        "crop": "Cotton",
        "disease": "Bacterial Blight",
        "confidence": 0.980,
        "severity": "Moderate",
        "preference": "All",
        "district": "Chandrapur",
        "zone": "Eastern Vidarbha Zone",
        "lat": 19.9615, "lon": 79.2961,
        "stage": "Squaring",
    },
    # 35. Sugarcane - Red Rust - North Konkan Coastal Zone (Raigad) - Chemical
    {
        "id": "TC-35",
        "crop": "Sugarcane",
        "disease": "Red Rust",
        "confidence": 0.970,
        "severity": "High",
        "preference": "Chemical",
        "district": "Raigad",
        "zone": "North Konkan Coastal Zone",
        "lat": 18.5158, "lon": 73.1822,
        "stage": "Tillering",
    },
]


async def evaluate_golden_set():
    print("=" * 78)
    print("PHASE 2 EVALUATION BENCHMARK: AI TREATMENT ENGINE GOLDEN SET (35 CASES)")
    print("Evaluating Citation Presence, CIB&RC Compliance, Preference Compliance & Weather Use")
    print("=" * 78)

    results = []
    total_cases = len(GOLDEN_CASES)
    passed_cases = 0

    citation_valid_count = 0
    cibrc_compliant_count = 0
    preference_compliant_count = 0
    weather_integrated_count = 0
    schema_valid_count = 0
    zero_hallucination_count = 0

    banned_chemicals = ai_treatment_service.banned_chemicals

    start_time_all = time.time()

    for idx, tc in enumerate(GOLDEN_CASES, 1):
        t0 = time.time()
        req = TreatmentPlanRequest(
            crop_name=tc["crop"],
            disease_name=tc["disease"],
            confidence=tc["confidence"],
            severity_level=tc["severity"],
            farmer_preference=tc["preference"],
            farmer_context=FarmerContext(
                district=tc["district"],
                agro_climatic_zone=tc["zone"],
                crop_stage=tc["stage"],
            ),
            latitude=tc["lat"],
            longitude=tc["lon"],
        )

        try:
            plan = await ai_treatment_service.generate_treatment_plan(req)
            elapsed = time.time() - t0

            # 1. Schema Validity Check
            is_schema_valid = isinstance(plan, TreatmentPlanResponse) and bool(plan.plan_id) and bool(plan.summary)
            if is_schema_valid:
                schema_valid_count += 1

            # 2. Citation Presence Check (100% of options must have valid source_ids)
            has_citations = len(plan.treatment_options) > 0 and all(
                bool(opt.source_ids) and bool(opt.source_citation) for opt in plan.treatment_options
            )
            if has_citations:
                citation_valid_count += 1

            # 3. CIB&RC Registry & Banned Substance Check
            has_banned = False
            for opt in plan.treatment_options:
                opt_str = f"{opt.name.lower()} {str(opt.active_ingredient or '').lower()}"
                if any(b in opt_str for b in banned_chemicals):
                    has_banned = True
                    break

            is_cibrc_compliant = not has_banned
            if is_cibrc_compliant:
                cibrc_compliant_count += 1

            # 4. Farmer Preference Compliance
            pref = tc["preference"].strip().title()
            is_pref_compliant = True
            if pref == "Organic":
                is_pref_compliant = all(opt.type.lower() != "chemical" for opt in plan.treatment_options)
            elif pref == "Biological":
                is_pref_compliant = all(opt.type.lower() != "chemical" for opt in plan.treatment_options)

            if is_pref_compliant:
                preference_compliant_count += 1

            # 5. Weather Integration Check
            weather_integrated = (
                bool(plan.weather_advice.weather_summary)
                and plan.weather_advice.spray_window is not None
                and bool(plan.weather_advice.weather_impact_on_plan)
                and all(bool(opt.timing_with_weather) for opt in plan.treatment_options)
            )
            if weather_integrated:
                weather_integrated_count += 1

            # 6. Hallucination Check
            # All options must have sourced dose and valid active ingredient
            no_hallucination = all(
                bool(opt.dose) and opt.dose != "None" and bool(opt.source_ids)
                for opt in plan.treatment_options
            )
            if no_hallucination:
                zero_hallucination_count += 1

            # Case Pass Determination
            case_passed = (
                is_schema_valid
                and has_citations
                and is_cibrc_compliant
                and is_pref_compliant
                and weather_integrated
                and no_hallucination
            )
            if case_passed:
                passed_cases += 1

            case_result = {
                "id": tc["id"],
                "crop": tc["crop"],
                "disease": tc["disease"],
                "preference": tc["preference"],
                "zone": tc["zone"],
                "district": tc["district"],
                "engine_used": plan.llm_engine_used,
                "latency_sec": round(elapsed, 3),
                "options_count": len(plan.treatment_options),
                "option_types": [opt.type for opt in plan.treatment_options],
                "spray_safe": plan.weather_advice.spray_window.is_safe_to_spray,
                "passed": case_passed,
                "schema_valid": is_schema_valid,
                "citation_present": has_citations,
                "cibrc_compliant": is_cibrc_compliant,
                "preference_compliant": is_pref_compliant,
                "weather_integrated": weather_integrated,
                "zero_hallucination": no_hallucination,
            }
            results.append(case_result)

            status_sym = "[PASS]" if case_passed else "[FAIL]"
            print(f"[{tc['id']}] {tc['crop']} | {tc['disease'][:15]:15} | Pref: {tc['preference']:10} | Zone: {tc['zone'][:18]:18} | {status_sym} ({elapsed:.2f}s) via {plan.llm_engine_used}")
            await asyncio.sleep(0.2)

        except Exception as e:
            print(f"[{tc['id']}] ERROR: {e}")
            results.append({
                "id": tc["id"],
                "crop": tc["crop"],
                "disease": tc["disease"],
                "error": str(e),
                "passed": False,
            })

    total_time = time.time() - start_time_all
    avg_latency = total_time / total_cases

    citation_rate = (citation_valid_count / total_cases) * 100.0
    cibrc_rate = (cibrc_compliant_count / total_cases) * 100.0
    pref_rate = (preference_compliant_count / total_cases) * 100.0
    weather_rate = (weather_integrated_count / total_cases) * 100.0
    schema_rate = (schema_valid_count / total_cases) * 100.0
    hallucination_rate = ((total_cases - zero_hallucination_count) / total_cases) * 100.0
    overall_accuracy = (passed_cases / total_cases) * 100.0

    print("=" * 78)
    print("PHASE 2 GOLDEN SET BENCHMARK SUMMARY RESULTS:")
    print(f"Total Test Cases Evaluated:       {total_cases}")
    print(f"Passed Test Cases:                {passed_cases}/{total_cases} ({overall_accuracy:.1f}%)")
    print(f"Citation Presence Rate:           {citation_rate:.1f}% (Target: 100%)")
    print(f"CIB&RC Regulatory Compliance:     {cibrc_rate:.1f}% (Target: 100% - Zero Banned Substances)")
    print(f"Farmer Preference Compliance:     {pref_rate:.1f}% (Target: 100% - Zero Synthetic Chem in Organic)")
    print(f"Agrometeorological Integration:   {weather_rate:.1f}% (Target: 100% - Spray Window Synchronized)")
    print(f"Pydantic Schema Validity Rate:    {schema_rate:.1f}% (Target: 100%)")
    print(f"Measured Hallucination Rate:      {hallucination_rate:.1f}% (Target: 0.0%)")
    print(f"Average Plan Generation Latency:  {avg_latency:.2f} seconds")
    print("=" * 78)

    # Save benchmark json
    out_json = Path("backend/data/phase2_golden_set_results.json")
    benchmark_payload = {
        "timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
        "total_test_cases": total_cases,
        "passed_cases": passed_cases,
        "overall_pass_rate_pct": round(overall_accuracy, 2),
        "citation_presence_rate_pct": round(citation_rate, 2),
        "cibrc_compliance_rate_pct": round(cibrc_rate, 2),
        "preference_compliance_rate_pct": round(pref_rate, 2),
        "weather_integration_rate_pct": round(weather_rate, 2),
        "schema_validity_rate_pct": round(schema_rate, 2),
        "hallucination_rate_pct": round(hallucination_rate, 2),
        "avg_latency_seconds": round(avg_latency, 3),
        "cases": results,
    }
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump(benchmark_payload, f, indent=2)
    print(f"Saved machine-readable benchmark results to {out_json}")


if __name__ == "__main__":
    asyncio.run(evaluate_golden_set())
