import os
import sys
import json
from pathlib import Path
from PIL import Image

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.services.image_gate import image_gate_service
from app.ml.multihead_classifier import multihead_classifier

LEAF_BASE = r"C:\Users\anisa\Documents\Plant Dataset\archive (6)\New Plant Diseases Dataset(Augmented)\New Plant Diseases Dataset(Augmented)\valid"
if not os.path.exists(LEAF_BASE):
    LEAF_BASE = r"C:\Users\anisa\Documents\Plant Dataset\archive (6)\New Plant Diseases Dataset(Augmented)\valid"
FRUIT_BASE = r"C:\Users\anisa\Documents\Plant Dataset\archive (8)\Fruit And Vegetable Diseases Dataset"

# 30 Healthy Leaf Photos (10 crops x 3 samples)
leaf_targets = [
    ("Tomato", os.path.join(LEAF_BASE, "Tomato___healthy"), 3),
    ("Potato", os.path.join(LEAF_BASE, "Potato___healthy"), 3),
    ("Pepper", os.path.join(LEAF_BASE, "Pepper,_bell___healthy"), 3),
    ("Apple", os.path.join(LEAF_BASE, "Apple___healthy"), 3),
    ("Corn", os.path.join(LEAF_BASE, "Corn_(maize)___healthy"), 3),
    ("Grape", os.path.join(LEAF_BASE, "Grape___healthy"), 3),
    ("Soybean", os.path.join(LEAF_BASE, "Soybean___healthy"), 3),
    ("Peach", os.path.join(LEAF_BASE, "Peach___healthy"), 3),
    ("Cherry", os.path.join(LEAF_BASE, "Cherry_(including_sour)___healthy"), 3),
    ("Strawberry", os.path.join(LEAF_BASE, "Strawberry___healthy"), 3),
]

# 15 Healthy Fruit Photos (8 fruit types)
fruit_targets = [
    ("Tomato Fruit", os.path.join(FRUIT_BASE, "Tomato__Healthy"), 2),
    ("Apple Fruit", os.path.join(FRUIT_BASE, "Apple__Healthy"), 2),
    ("Banana Fruit", os.path.join(FRUIT_BASE, "Banana__Healthy"), 2),
    ("Bellpepper Fruit", os.path.join(FRUIT_BASE, "Bellpepper__Healthy"), 2),
    ("Orange Fruit", os.path.join(FRUIT_BASE, "Orange__Healthy"), 2),
    ("Mango Fruit", os.path.join(FRUIT_BASE, "Mango__Healthy"), 2),
    ("Grape Fruit", os.path.join(FRUIT_BASE, "Grape__Healthy"), 2),
    ("Cucumber Fruit", os.path.join(FRUIT_BASE, "Cucumber__Healthy"), 1),
]

def evaluate():
    os.makedirs("docs/fix", exist_ok=True)
    leaf_results = []
    fruit_results = []

    print("Running 30 Healthy Leaf Photos...")
    count = 0
    for expected_crop, folder, target_count in leaf_targets:
        if not os.path.exists(folder):
            continue
        files = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(('.jpg', '.jpeg', '.png'))][:target_count]
        for fpath in files:
            count += 1
            with open(fpath, "rb") as f:
                img_bytes = f.read()
            pil_img = Image.open(fpath).convert("RGB")

            # Stage 0: Quality Gate
            gate = image_gate_service.evaluate_image(img_bytes)
            gate_decision = gate.get("decision", "unknown")
            is_acceptable = gate.get("is_acceptable", False)
            foliage_ratio = gate.get("foliage_ratio", 0.0)

            # Stage 1: Crop ID & Plant Check
            s1 = multihead_classifier.predict_crop(pil_img)
            pred_crop = s1.get("crop_name", "Unknown")
            crop_conf = s1.get("crop_confidence", 0.0)
            is_non_plant = s1.get("is_non_plant", False)
            top3_crops = s1.get("top3", [])

            # Stage 2: Disease Head
            s2 = multihead_classifier.predict_disease(pil_img, pred_crop)
            if s2:
                pred_disease = s2.get("disease_name", "None")
                raw_label = s2.get("label", "")
                disease_conf = s2.get("confidence", 0.0)
                is_healthy = s2.get("is_healthy", False)
                decision = s2.get("decision", "accept")
                needs_expert = s2.get("needs_expert", False)
                top3_disease = s2.get("top3", [])
            else:
                pred_disease = "No local head (fallback)"
                raw_label = ""
                disease_conf = 0.0
                is_healthy = False
                decision = "route_to_expert"
                needs_expert = True
                top3_disease = []

            # Diagnosis Outcome classification
            if not is_acceptable:
                outcome = "REJECTED_BY_GATE"
                where_wrong = f"Stage 0 Quality Gate rejected (decision={gate_decision}, foliage={foliage_ratio:.3f})"
            elif is_non_plant:
                outcome = "REJECTED_NON_PLANT"
                where_wrong = "Stage 1 MobileNetV3 classified as non_plant_ood"
            elif is_healthy or "healthy" in pred_disease.lower():
                outcome = "HEALTHY"
                where_wrong = "None (Correct)"
            else:
                outcome = "FALSE_DISEASE"
                where_wrong = f"Stage 2 Head falsely identified disease '{pred_disease}' ({disease_conf:.2f})"

            rec = {
                "id": count,
                "type": "leaf",
                "ground_truth_crop": expected_crop,
                "file": os.path.basename(fpath),
                "gate_acceptable": is_acceptable,
                "gate_decision": gate_decision,
                "foliage_ratio": foliage_ratio,
                "plant_check_is_non_plant": is_non_plant,
                "crop_id_predicted": pred_crop,
                "crop_id_confidence": crop_conf,
                "top3_crops": top3_crops,
                "disease_head_predicted": pred_disease,
                "disease_head_raw_label": raw_label,
                "disease_head_confidence": disease_conf,
                "disease_head_is_healthy": is_healthy,
                "top3_diseases": top3_disease,
                "pipeline_decision": decision,
                "needs_expert": needs_expert,
                "outcome": outcome,
                "where_it_goes_wrong": where_wrong,
            }
            leaf_results.append(rec)
            print(f"[{count:02d}/30] {expected_crop:10s} -> Crop: {pred_crop:12s} | Disease: {pred_disease:35s} | Outcome: {outcome}")

    print("\nRunning 15 Healthy Fruit Photos...")
    count = 0
    for expected_crop, folder, target_count in fruit_targets:
        if not os.path.exists(folder):
            continue
        files = [os.path.join(folder, f) for f in os.listdir(folder) if f.lower().endswith(('.jpg', '.jpeg', '.png'))][:target_count]
        for fpath in files:
            count += 1
            with open(fpath, "rb") as f:
                img_bytes = f.read()
            pil_img = Image.open(fpath).convert("RGB")

            # Stage 0: Quality Gate
            gate = image_gate_service.evaluate_image(img_bytes)
            gate_decision = gate.get("decision", "unknown")
            is_acceptable = gate.get("is_acceptable", False)
            foliage_ratio = gate.get("foliage_ratio", 0.0)

            # Stage 1: Crop ID & Plant Check
            s1 = multihead_classifier.predict_crop(pil_img)
            pred_crop = s1.get("crop_name", "Unknown")
            crop_conf = s1.get("crop_confidence", 0.0)
            is_non_plant = s1.get("is_non_plant", False)
            top3_crops = s1.get("top3", [])

            # Stage 2: Disease Head
            s2 = multihead_classifier.predict_disease(pil_img, pred_crop)
            if s2:
                pred_disease = s2.get("disease_name", "None")
                raw_label = s2.get("label", "")
                disease_conf = s2.get("confidence", 0.0)
                is_healthy = s2.get("is_healthy", False)
                decision = s2.get("decision", "accept")
                needs_expert = s2.get("needs_expert", False)
                top3_disease = s2.get("top3", [])
            else:
                pred_disease = "No local head (fallback)"
                raw_label = ""
                disease_conf = 0.0
                is_healthy = False
                decision = "route_to_expert"
                needs_expert = True
                top3_disease = []

            # Fruit outcome classification
            if not is_acceptable:
                outcome = "REJECTED_BY_GATE"
                where_wrong = f"Stage 0 Quality Gate rejected fruit as non-plant (decision={gate_decision}, foliage={foliage_ratio:.3f})"
            elif is_non_plant:
                outcome = "REJECTED_NON_PLANT"
                where_wrong = "Stage 1 MobileNetV3 classified fruit as non_plant_ood"
            elif is_healthy or "healthy" in pred_disease.lower():
                outcome = "HEALTHY"
                where_wrong = "None (Correctly identified as healthy)"
            else:
                outcome = "FALSE_DISEASE"
                where_wrong = f"Foliar disease head applied to fruit photo, hallucinating '{pred_disease}' ({disease_conf:.2f})"

            rec = {
                "id": count,
                "type": "fruit",
                "ground_truth_crop": expected_crop,
                "file": os.path.basename(fpath),
                "gate_acceptable": is_acceptable,
                "gate_decision": gate_decision,
                "foliage_ratio": foliage_ratio,
                "plant_check_is_non_plant": is_non_plant,
                "crop_id_predicted": pred_crop,
                "crop_id_confidence": crop_conf,
                "top3_crops": top3_crops,
                "disease_head_predicted": pred_disease,
                "disease_head_raw_label": raw_label,
                "disease_head_confidence": disease_conf,
                "disease_head_is_healthy": is_healthy,
                "top3_diseases": top3_disease,
                "pipeline_decision": decision,
                "needs_expert": needs_expert,
                "outcome": outcome,
                "where_it_goes_wrong": where_wrong,
            }
            fruit_results.append(rec)
            print(f"[{count:02d}/15] {expected_crop:16s} -> Crop: {pred_crop:12s} | Disease: {pred_disease:35s} | Outcome: {outcome}")

    output_data = {
        "leaf_results": leaf_results,
        "fruit_results": fruit_results,
        "summary": {
            "leaves_tested": len(leaf_results),
            "leaves_correct_healthy": sum(1 for r in leaf_results if r["outcome"] == "HEALTHY"),
            "leaves_false_disease": sum(1 for r in leaf_results if r["outcome"] == "FALSE_DISEASE"),
            "leaves_rejected_gate": sum(1 for r in leaf_results if r["outcome"] == "REJECTED_BY_GATE"),
            "leaves_rejected_non_plant": sum(1 for r in leaf_results if r["outcome"] == "REJECTED_NON_PLANT"),
            "fruits_tested": len(fruit_results),
            "fruits_correct_healthy": sum(1 for r in fruit_results if r["outcome"] == "HEALTHY"),
            "fruits_false_disease": sum(1 for r in fruit_results if r["outcome"] == "FALSE_DISEASE"),
            "fruits_rejected_gate": sum(1 for r in fruit_results if r["outcome"] == "REJECTED_BY_GATE"),
            "fruits_rejected_non_plant": sum(1 for r in fruit_results if r["outcome"] == "REJECTED_NON_PLANT"),
        }
    }

    with open("docs/fix/trace_healthy_data.json", "w", encoding="utf-8") as f:
        json.dump(output_data, f, indent=2)

    print("\n" + "=" * 80)
    print("HEALTHY & FRUIT TRACE SUMMARY:")
    print(json.dumps(output_data["summary"], indent=2))
    print("Saved detailed results to docs/fix/trace_healthy_data.json")

if __name__ == "__main__":
    evaluate()
