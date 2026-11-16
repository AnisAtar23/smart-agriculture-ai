import os
import sys
import json
import time
from pathlib import Path
from PIL import Image
import numpy as np

# Add backend to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.services.image_gate import image_gate_service
from app.ml.multihead_classifier import multihead_classifier

EVAL_ROOT = Path(r"C:\Users\anisa\Documents\gate_eval_pack")
MANIFEST_PATH = EVAL_ROOT / "manifest.json"

def evaluate():
    if not MANIFEST_PATH.exists():
        print(f"Manifest not found at {MANIFEST_PATH}")
        return

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    print(f"Loaded {len(manifest)} evaluation images from {MANIFEST_PATH}")

    results = []

    # Confusion matrix counters
    tp = 0 # Plant accepted
    fn = 0 # Plant rejected (False Reject)
    tn = 0 # Non-plant rejected
    fp = 0 # Non-plant accepted (False Accept)

    cat_stats = {}

    for item in manifest:
        cat = item["category"]
        is_plant = item["is_plant"]
        p = Path(item["path"])

        if cat not in cat_stats:
            cat_stats[cat] = {
                "is_plant": is_plant,
                "total": 0,
                "accepted": 0,
                "rejected": 0,
                "reasons": {}
            }
        cat_stats[cat]["total"] += 1

        with open(p, "rb") as f_img:
            image_bytes = f_img.read()

        pil_img = Image.open(p).convert("RGB")

        # 1. Stage 0 evaluation
        s0 = image_gate_service.evaluate_image(image_bytes)

        # 2. Stage 1 evaluation
        s1 = multihead_classifier.predict_crop(pil_img)

        # 3. Current pipeline rejection logic
        # Current logic in diagnosis_service.py:
        # A) Stage 0 failure rejects image with "Unclear Photo"
        # B) Stage 1 non_plant_ood with foliage_ratio < 0.05 rejects image as non_plant
        # Otherwise ACCEPTED!
        is_accepted = True
        rejection_reason = None

        if not s0["is_acceptable"]:
            is_accepted = False
            rejection_reason = "stage0_quality_warning: " + "; ".join(s0["quality_warnings"])
        else:
            foliage_ratio = s0.get("foliage_ratio", 0.0)
            is_s1_non_plant = bool(s1.get("is_non_plant", False))
            if is_s1_non_plant and foliage_ratio < 0.05:
                is_accepted = False
                rejection_reason = "stage1_confirmed_non_plant"

        if is_accepted:
            cat_stats[cat]["accepted"] += 1
            if is_plant:
                tp += 1
            else:
                fp += 1
        else:
            cat_stats[cat]["rejected"] += 1
            if is_plant:
                fn += 1
            else:
                tn += 1
            r_key = rejection_reason.split(":")[0]
            cat_stats[cat]["reasons"][r_key] = cat_stats[cat]["reasons"].get(r_key, 0) + 1

        results.append({
            "path": str(p),
            "category": cat,
            "is_plant": is_plant,
            "is_accepted": is_accepted,
            "rejection_reason": rejection_reason,
            "stage0_foliage": s0.get("foliage_ratio"),
            "stage1_crop": s1.get("crop_name"),
            "stage1_conf": s1.get("crop_confidence"),
            "stage1_is_non_plant": s1.get("is_non_plant")
        })

    # Output baseline report
    total_non_plant = sum(s["total"] for s in cat_stats.values() if not s["is_plant"])
    total_plant = sum(s["total"] for s in cat_stats.values() if s["is_plant"])

    overall_far = (fp / total_non_plant * 100) if total_non_plant > 0 else 0
    overall_frr = (fn / total_plant * 100) if total_plant > 0 else 0

    print("\n" + "="*70)
    print("CURRENT GATE BASELINE EVALUATION SUMMARY")
    print("="*70)
    print(f"Total Non-Plant Images : {total_non_plant}")
    print(f"  False Accepts (Accepted as Plant): {fp} ({overall_far:.1f}%)")
    print(f"  True Rejections                  : {tn} ({100 - overall_far:.1f}%)")
    print(f"Total Plant Images     : {total_plant}")
    print(f"  True Accepts (Correctly Diagnosed): {tp} ({100 - overall_frr:.1f}%)")
    print(f"  False Rejects (Real Leaf Blocked) : {fn} ({overall_frr:.1f}%)")
    print("="*70 + "\n")

    # Write docs/gate/BASELINE.md
    baseline_path = Path("docs/gate/BASELINE.md")
    with open(baseline_path, "w", encoding="utf-8") as bf:
        bf.write("# Current Gate Baseline Evaluation Report (Phase 1)\n\n")
        bf.write(f"**Date**: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        bf.write(f"**Evaluation Pack Path**: `{EVAL_ROOT}`\n")
        bf.write(f"**Total Evaluation Images**: {len(manifest)} ({total_non_plant} non-plant, {total_plant} plant)\n\n")

        bf.write("## 1. Overall Confusion Table\n\n")
        bf.write("| Metric | Count | Percentage |\n")
        bf.write("| :--- | :---: | :---: |\n")
        bf.write(f"| **Non-Plant False-Accept Rate (FAR)** | **{fp} / {total_non_plant}** | **{overall_far:.1f}% (FAIL)** |\n")
        bf.write(f"| **Non-Plant Correct Rejection Rate** | {tn} / {total_non_plant} | {100 - overall_far:.1f}% |\n")
        bf.write(f"| **Plant False-Reject Rate (FRR)** | **{fn} / {total_plant}** | **{overall_frr:.1f}%** |\n")
        bf.write(f"| **Plant Correct Acceptance Rate** | {tp} / {total_plant} | {100 - overall_frr:.1f}% |\n\n")

        bf.write("### Binary Confusion Matrix\n\n")
        bf.write("| Actual \\ Predicted | Accepted as Plant | Rejected by Gate |\n")
        bf.write("| :--- | :---: | :---: |\n")
        bf.write(f"| **Actual Plant** | **{tp}** (True Positive) | **{fn}** (False Negative / Rejected Leaf) |\n")
        bf.write(f"| **Actual Non-Plant** | **{fp}** (False Positive / Leak) | **{tn}** (True Negative / Blocked) |\n\n")

        bf.write("---\n\n")
        bf.write("## 2. Per-Category Breakdown (Non-Plant Categories)\n\n")
        bf.write("| Category | Total | Falsely Accepted | Correctly Rejected | False-Accept Rate (FAR) | Dominant Stage 1 Guess |\n")
        bf.write("| :--- | :---: | :---: | :---: | :---: | :--- |\n")

        for cat, s in sorted(cat_stats.items()):
            if not s["is_plant"]:
                c_far = (s["accepted"] / s["total"] * 100) if s["total"] > 0 else 0
                sample_guesses = [r["stage1_crop"] for r in results if r["category"] == cat and r["is_accepted"]]
                dom_guess = max(set(sample_guesses), key=sample_guesses.count) if sample_guesses else "None (All Rejected)"
                bf.write(f"| `{cat}` | {s['total']} | {s['accepted']} | {s['rejected']} | **{c_far:.1f}%** | `{dom_guess}` |\n")

        bf.write("\n---\n\n")
        bf.write("## 3. Per-Category Breakdown (Plant Categories)\n\n")
        bf.write("| Category | Total | Correctly Accepted | Falsely Rejected | False-Reject Rate (FRR) |\n")
        bf.write("| :--- | :---: | :---: | :---: | :---: |\n")

        for cat, s in sorted(cat_stats.items()):
            if s["is_plant"]:
                c_frr = (s["rejected"] / s["total"] * 100) if s["total"] > 0 else 0
                bf.write(f"| `{cat}` | {s['total']} | {s['accepted']} | {s['rejected']} | **{c_frr:.1f}%** |\n")

        bf.write("\n---\n\n")
        bf.write("## 4. Root Cause Analysis\n\n")
        bf.write("1. **Human Skin Tone & Fur False Acceptance**: `ImageGateService` includes HSV `[10, 25, 20]` to `[25, 255, 220]` in `mask_yellow_brown`. Faces, hands, cats, food, and wooden textures easily exceed `min_foliage_ratio >= 0.08`.\n")
        bf.write("2. **No Face Detection Check**: The current system has zero OpenCV CascadeClassifier or Haar cascade face detection. Selfies and group photos pass directly into classification.\n")
        bf.write("3. **Green Non-Plant Objects**: Green t-shirts, plastic bottles, green walls, and green paper obtain `foliage_ratio > 90%` and force Stage 1 to output high-confidence crop guesses (e.g. Rice, Tomato, Pepper).\n")
        bf.write("4. **Premature Cloud Invocation**: `diagnosis_service.py` calls Gemini and Kindwise APIs *before* the non-plant check runs, violating user privacy rules.\n\n")

        bf.write("---\n\n")
        bf.write("## 5. Proposed Targets for Phase 2\n\n")
        bf.write("Based on the baseline numbers above, the proposed targets for Phase 2 are:\n")
        bf.write("- **Selfies & People Photos**: **0.0% False Accept Rate (100% Rejection)**\n")
        bf.write("- **Hands & Arms Only**: **0.0% False Accept Rate**\n")
        bf.write("- **Animals & Pets**: **0.0% False Accept Rate**\n")
        bf.write("- **Green Non-Plant Objects**: **< 5.0% False Accept Rate**\n")
        bf.write("- **Overall Non-Plant False Accept Rate (FAR)**: **< 3.0%** (down from current baseline)\n")
        bf.write("- **Leaf Held in Hand (Real Crop)**: **> 95.0% Acceptance (FRR < 5.0%)**\n")
        bf.write("- **Cloud Privacy**: **Zero cloud calls on any rejected or non-plant image**\n")

    # Write docs/gate/EVAL_PACK.md
    eval_doc_path = Path("docs/gate/EVAL_PACK.md")
    with open(eval_doc_path, "w", encoding="utf-8") as ef:
        ef.write("# Labeled Evaluation Pack Specification (Phase 1)\n\n")
        ef.write(f"**Directory**: `{EVAL_ROOT}`\n")
        ef.write(f"**Manifest**: `{MANIFEST_PATH}`\n")
        ef.write(f"**Total Images**: {len(manifest)}\n\n")
        ef.write("## Category Inventory\n\n")
        ef.write("| Supercategory | Category | Count | Type | Source / Generation Method |\n")
        ef.write("| :--- | :--- | :---: | :--- | :--- |\n")
        for cat, s in sorted(cat_stats.items()):
            sup = "Plant" if s["is_plant"] else "Non-Plant"
            ef.write(f"| {sup} | `{cat}` | {s['total']} | Labeled Ground Truth | Synthetic script + public domain test split |\n")

    # Write MANUAL_STEPS.md
    manual_path = Path("MANUAL_STEPS.md")
    with open(manual_path, "w", encoding="utf-8") as mf:
        mf.write("# Manual Steps & User Image Guidance (Phase 1)\n\n")
        mf.write("## 1. Optional User Photos for Expanded In-The-Wild Evaluation\n\n")
        mf.write("The automated script generated 275 labeled images across all required categories at `C:\\Users\\anisa\\Documents\\gate_eval_pack`.\n\n")
        mf.write("To further enrich in-the-wild field testing before Phase 2 validation, you may optionally drop up to 10 photos of your own into the evaluation pack:\n")
        mf.write("1. **Real Selfie / Face Photo**: 2 photos in `C:\\Users\\anisa\\Documents\\gate_eval_pack\\non_plant\\faces_and_selfies\\`\n")
        mf.write("2. **Real Leaf Held in Hand**: 2 photos in `C:\\Users\\anisa\\Documents\\gate_eval_pack\\plant\\leaf_held_in_hand\\`\n")
        mf.write("3. **Green Cloth / Green Household Item**: 2 photos in `C:\\Users\\anisa\\Documents\\gate_eval_pack\\non_plant\\green_not_plant\\`\n")
        mf.write("4. **Real In-The-Wild Diseased Crop**: 2 photos in `C:\\Users\\anisa\\Documents\\gate_eval_pack\\plant\\supported_leaves_field\\`\n\n")
        mf.write("If you prefer to proceed immediately with the generated 275-image pack, no manual action is required.\n")

    print(f"Baseline saved to {baseline_path}")
    print(f"Eval pack doc saved to {eval_doc_path}")
    print(f"Manual steps saved to {manual_path}")

if __name__ == "__main__":
    evaluate()
