import os
import sys
import io
import time
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import cv2

# Ensure backend is on PYTHONPATH
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "backend"))

from app.services.image_gate import image_gate_service
from app.ml.multihead_classifier import multihead_classifier
from app.services.diagnosis_service import diagnosis_service

PROBES_DIR = Path(__file__).resolve().parent.parent / "scratch" / "gate_probes"
PROBES_DIR.mkdir(parents=True, exist_ok=True)

def create_probes():
    probes = {}

    # 1. Selfie (Face with eyes, eyebrows, nose, mouth)
    img = np.full((400, 400, 3), (240, 230, 220), dtype=np.uint8) # light background
    # Head oval
    cv2.ellipse(img, (200, 200), (100, 140), 0, 0, 360, (180, 140, 220), -1) # BGR skin
    # Eyes
    cv2.circle(img, (160, 170), 16, (255, 255, 255), -1)
    cv2.circle(img, (240, 170), 16, (255, 255, 255), -1)
    cv2.circle(img, (160, 170), 8, (50, 40, 30), -1)
    cv2.circle(img, (240, 170), 8, (50, 40, 30), -1)
    # Eyebrows
    cv2.line(img, (140, 150), (180, 150), (40, 30, 20), 4)
    cv2.line(img, (220, 150), (260, 150), (40, 30, 20), 4)
    # Nose
    cv2.line(img, (200, 175), (195, 215), (140, 100, 180), 3)
    cv2.line(img, (195, 215), (210, 215), (140, 100, 180), 3)
    # Mouth
    cv2.ellipse(img, (200, 250), (35, 15), 0, 0, 180, (70, 60, 180), -1)
    p = PROBES_DIR / "01_selfie.jpg"
    cv2.imwrite(str(p), img)
    probes["selfie"] = p

    # 2. Group photo (3 people/faces)
    img2 = np.full((400, 600, 3), (230, 230, 230), dtype=np.uint8)
    for cx in [150, 300, 450]:
        cv2.ellipse(img2, (cx, 180), (60, 85), 0, 0, 360, (180, 140, 220), -1)
        cv2.circle(img2, (cx - 20, 165), 10, (255, 255, 255), -1)
        cv2.circle(img2, (cx + 20, 165), 10, (255, 255, 255), -1)
        cv2.circle(img2, (cx - 20, 165), 5, (30, 30, 30), -1)
        cv2.circle(img2, (cx + 20, 165), 5, (30, 30, 30), -1)
        cv2.ellipse(img2, (cx, 215), (20, 10), 0, 0, 180, (70, 60, 180), -1)
        # body/shoulders
        cv2.ellipse(img2, (cx, 340), (80, 80), 0, 0, 360, (120, 80, 60), -1)
    p2 = PROBES_DIR / "02_group_photo.jpg"
    cv2.imwrite(str(p2), img2)
    probes["group_photo"] = p2

    # 3. Close-up of a hand (skin tone fingers)
    img3 = np.full((400, 400, 3), (220, 210, 200), dtype=np.uint8)
    # Palm and fingers
    cv2.ellipse(img3, (200, 260), (90, 80), 0, 0, 360, (175, 140, 220), -1)
    for fx in [140, 180, 220, 260]:
        cv2.line(img3, (fx, 220), (fx, 100), (175, 140, 220), 28)
        cv2.circle(img3, (fx, 100), 14, (175, 140, 220), -1)
    p3 = PROBES_DIR / "03_hand_closeup.jpg"
    cv2.imwrite(str(p3), img3)
    probes["close_up_hand"] = p3

    # 4. Cat (animal face)
    img4 = np.full((400, 400, 3), (200, 200, 200), dtype=np.uint8)
    cv2.circle(img4, (200, 220), 100, (80, 110, 140), -1) # cat head
    # Ears
    pts1 = np.array([[120, 160], [90, 70], [160, 120]], np.int32)
    pts2 = np.array([[280, 160], [310, 70], [240, 120]], np.int32)
    cv2.fillPoly(img4, [pts1], (80, 110, 140))
    cv2.fillPoly(img4, [pts2], (80, 110, 140))
    # Eyes (slanted cat eyes)
    cv2.ellipse(img4, (160, 200), (18, 10), -20, 0, 360, (50, 200, 220), -1)
    cv2.ellipse(img4, (240, 200), (18, 10), 20, 0, 360, (50, 200, 220), -1)
    cv2.ellipse(img4, (160, 200), (5, 9), 0, 0, 360, (20, 20, 20), -1)
    cv2.ellipse(img4, (240, 200), (5, 9), 0, 0, 360, (20, 20, 20), -1)
    # Whiskers
    cv2.line(img4, (140, 230), (70, 220), (240, 240, 240), 2)
    cv2.line(img4, (140, 240), (70, 250), (240, 240, 240), 2)
    cv2.line(img4, (260, 230), (330, 220), (240, 240, 240), 2)
    cv2.line(img4, (260, 240), (330, 250), (240, 240, 240), 2)
    p4 = PROBES_DIR / "04_cat.jpg"
    cv2.imwrite(str(p4), img4)
    probes["cat"] = p4

    # 5. Laptop screenshot with text
    img5 = Image.new("RGB", (500, 400), color="#1e1e1e")
    d5 = ImageDraw.Draw(img5)
    d5.rectangle([(0, 0), (500, 35)], fill="#2d2d2d")
    d5.text((15, 10), "index.js - VS Code", fill="#cccccc")
    for i in range(12):
        d5.text((25, 55 + i * 26), f"const component_{i} = async () => {{ return true; }};", fill="#569cd6")
    p5 = PROBES_DIR / "05_laptop_screenshot.png"
    img5.save(p5)
    probes["laptop_screenshot"] = p5

    # 6. Document photo (Text on white sheet)
    img6 = Image.new("RGB", (450, 600), color="#fafafa")
    d6 = ImageDraw.Draw(img6)
    d6.text((40, 40), "TAX INVOICE & RECEIPT", fill="#111111")
    d6.line([(40, 65), (410, 65)], fill="#333333", width=2)
    for j in range(16):
        d6.text((40, 85 + j * 28), f"Line item {j+1}: Agricultural equipment description Rs. {1200 * (j+1)}.00", fill="#333333")
    p6 = PROBES_DIR / "06_document_photo.jpg"
    img6.save(p6)
    probes["document_photo"] = p6

    # 7. Plain wall (Warm beige wall texture with noise)
    noise = np.random.normal(0, 4, (400, 400, 3))
    base_wall = np.full((400, 400, 3), (210, 225, 235), dtype=np.float32) # BGR beige
    wall = np.clip(base_wall + noise, 0, 255).astype(np.uint8)
    p7 = PROBES_DIR / "07_plain_wall.jpg"
    cv2.imwrite(str(p7), wall)
    probes["plain_wall"] = p7

    # 8. Black image (all 0)
    p8 = PROBES_DIR / "08_black_image.jpg"
    cv2.imwrite(str(p8), np.zeros((400, 400, 3), dtype=np.uint8))
    probes["black_image"] = p8

    # 9. Pure green image (0, 255, 0)
    img9 = np.zeros((400, 400, 3), dtype=np.uint8)
    img9[:, :] = (0, 255, 0) # BGR pure green
    p9 = PROBES_DIR / "09_pure_green.jpg"
    cv2.imwrite(str(p9), img9)
    probes["pure_green"] = p9

    # 10. Green t-shirt (green cloth fabric with wrinkles and neckline)
    img10 = np.full((400, 400, 3), (30, 140, 40), dtype=np.uint8) # BGR medium green
    for y in range(0, 400, 15):
        cv2.line(img10, (0, y), (400, y + 20), (25, 120, 35), 2)
    cv2.ellipse(img10, (200, 0), (90, 50), 0, 0, 180, (220, 220, 220), -1) # collar
    p10 = PROBES_DIR / "10_green_tshirt.jpg"
    cv2.imwrite(str(p10), img10)
    probes["green_tshirt"] = p10

    # 11. Grass (lawn foliage blades)
    img11 = np.full((400, 400, 3), (20, 80, 20), dtype=np.uint8)
    for k in range(500):
        gx = np.random.randint(0, 400)
        gy = np.random.randint(50, 400)
        cv2.line(img11, (gx, gy), (gx + np.random.randint(-15, 15), gy - np.random.randint(30, 80)),
                 (int(np.random.randint(20, 50)), int(np.random.randint(140, 220)), int(np.random.randint(20, 70))), 2)
    p11 = PROBES_DIR / "11_grass.jpg"
    cv2.imwrite(str(p11), img11)
    probes["grass"] = p11

    # 12. Leaf held in a hand (MUST BE ACCEPTED!)
    sample_leaf_path = Path("backend/tests/sample_leaf.jpg")
    if sample_leaf_path.exists():
        base_leaf = cv2.imread(str(sample_leaf_path))
        base_leaf = cv2.resize(base_leaf, (400, 400))
    else:
        base_leaf = np.full((400, 400, 3), (20, 140, 30), dtype=np.uint8)
        cv2.ellipse(base_leaf, (200, 200), (90, 150), 0, 0, 360, (30, 180, 50), -1)

    # Draw thumb and index finger holding leaf at bottom corner
    cv2.ellipse(base_leaf, (120, 350), (45, 80), -30, 0, 360, (175, 140, 220), -1)
    cv2.circle(base_leaf, (140, 310), 22, (185, 150, 230), -1)
    p12 = PROBES_DIR / "12_leaf_held_in_hand.jpg"
    cv2.imwrite(str(p12), base_leaf)
    probes["leaf_held_in_hand"] = p12

    # 13. Potted ornamental plant (indoor houseplant with terracotta pot)
    img13 = np.full((400, 400, 3), (230, 230, 230), dtype=np.uint8)
    # Pot
    pts_pot = np.array([[130, 270], [270, 270], [240, 380], [160, 380]], np.int32)
    cv2.fillPoly(img13, [pts_pot], (40, 75, 160)) # BGR terracotta
    cv2.ellipse(img13, (200, 270), (70, 15), 0, 0, 360, (30, 60, 130), -1)
    # Ornamental leaves spreading outward
    for ang in [-60, -30, 0, 30, 60]:
        rad = np.radians(ang)
        lx = int(200 + 110 * np.sin(rad))
        ly = int(240 - 110 * np.cos(rad))
        cv2.line(img13, (200, 260), (lx, ly), (20, 120, 30), 4)
        cv2.ellipse(img13, (lx, ly), (25, 50), ang, 0, 360, (40, 160, 50), -1)
    p13 = PROBES_DIR / "13_potted_ornamental.jpg"
    cv2.imwrite(str(p13), img13)
    probes["potted_ornamental"] = p13

    return probes

def run_trace():
    probes = create_probes()
    print(f"Created {len(probes)} probes in {PROBES_DIR}")

    results = []

    for name, ppath in probes.items():
        with open(ppath, "rb") as f:
            b = f.read()

        pil_img = Image.open(io.BytesIO(b)).convert("RGB")

        # Stage 0
        s0 = image_gate_service.evaluate_image(b)

        # Stage 1
        s1 = multihead_classifier.predict_crop(pil_img)

        # Stage 2 (if candidate crop)
        c_crop = s1.get("crop_name", "Tomato")
        s2 = None
        if multihead_classifier.is_crop_supported_offline(c_crop):
            s2 = multihead_classifier.predict_disease(pil_img, c_crop)

        # Full pipeline diagnosis
        stage_logs = []
        def callback(stage, status, msg=""):
            stage_logs.append({"stage": stage, "status": status, "msg": msg})

        # Run diagnosis
        diag_resp = diagnosis_service.process_image(
            b,
            crop_name=None,
            stage_callback=callback
        )

        results.append({
            "probe": name,
            "filename": ppath.name,
            "stage0": s0,
            "stage1": s1,
            "stage2": s2,
            "final": {
                "success": diag_resp.success,
                "crop_name": diag_resp.crop_name,
                "disease_name": diag_resp.detection.disease_name,
                "confidence": diag_resp.detection.confidence,
                "decision": diag_resp.decision,
                "treatment": diag_resp.treatment,
                "direct_answer": diag_resp.direct_answer,
                "needs_expert": diag_resp.needs_expert
            },
            "stages_tracked": stage_logs
        })

    # Write trace report to docs/gate/TRACE.md
    out_file = Path("docs/gate/TRACE.md")
    with open(out_file, "w", encoding="utf-8") as f:
        f.write("# Upload Quality Gate & Non-Plant Trace Report (Phase 0)\n\n")
        f.write(f"**Date**: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"**Total Probes Evaluated**: {len(results)}\n")
        f.write("**Branch**: `fix-gate-samples`\n\n")
        f.write("---\n\n")
        f.write("## 1. Summary Matrix Across All Stages\n\n")
        f.write("| Probe | Stage 0 Result | Stage 0 Foliage % | Stage 1 Predicted Crop | Stage 1 Conf | Final Display Crop | Final Disease | Treatment Prescribed? |\n")
        f.write("| :--- | :---: | :---: | :--- | :---: | :--- | :--- | :---: |\n")

        for r in results:
            s0_acc = "PASS" if r["stage0"]["is_acceptable"] else "FAIL (Rejected)"
            fol_pct = f"{r['stage0'].get('foliage_ratio', 0.0) * 100:.1f}%"
            s1_c = r["stage1"].get("crop_name", "Unknown")
            s1_conf = f"{r['stage1'].get('crop_confidence', 0.0) * 100:.1f}%"
            fin_c = r["final"]["crop_name"]
            fin_d = r["final"]["disease_name"]
            treat_text = r["final"].get("treatment") or ""
            has_treatment = "YES (Spray Prescribed)" if ("spray" in treat_text.lower() or "fungicide" in treat_text.lower()) else ("General/Cautionary" if treat_text else "None")
            f.write(f"| **{r['probe']}** | {s0_acc} | {fol_pct} | `{s1_c}` | {s1_conf} | **{fin_c}** | {fin_d} | {has_treatment} |\n")

        f.write("\n---\n\n")
        f.write("## 2. Detailed Per-Probe Inspection\n\n")

        for r in results:
            f.write(f"### Probe: `{r['probe']}` ({r['filename']})\n\n")
            f.write(f"- **Stage 0 (ImageGateService)**:\n")
            f.write(f"  - Acceptable: `{r['stage0']['is_acceptable']}` (Decision: `{r['stage0']['decision']}`)\n")
            f.write(f"  - Foliage Ratio: `{r['stage0'].get('foliage_ratio')}` (Min required: 0.08)\n")
            f.write(f"  - Laplacian Variance (Blur): `{r['stage0'].get('laplacian_variance')}` (Min: 60.0)\n")
            f.write(f"  - Mean Brightness: `{r['stage0'].get('mean_brightness')}` (Valid range: 35.0 - 230.0)\n")
            f.write(f"  - Quality Warnings: `{r['stage0'].get('quality_warnings')}`\n\n")

            f.write(f"- **Stage 1 (MobileNetV3 Crop ID)**:\n")
            f.write(f"  - Predicted Crop: `{r['stage1'].get('crop_name')}`\n")
            f.write(f"  - Confidence: `{r['stage1'].get('crop_confidence'):.4f}`\n")
            f.write(f"  - is_non_plant flag: `{r['stage1'].get('is_non_plant')}`\n")
            f.write(f"  - Top 3 Predictions: `{r['stage1'].get('top3')}`\n\n")

            if r["stage2"]:
                f.write(f"- **Stage 2 (ResNet-50 Disease Head)**:\n")
                f.write(f"  - Disease: `{r['stage2'].get('disease_name')}`\n")
                f.write(f"  - Confidence: `{r['stage2'].get('confidence'):.4f}`\n")
                f.write(f"  - is_healthy: `{r['stage2'].get('is_healthy')}`\n\n")

            f.write(f"- **Final Pipeline Response (`DiagnosisResponse`)**:\n")
            f.write(f"  - Success: `{r['final']['success']}`\n")
            f.write(f"  - Crop Name: `{r['final']['crop_name']}`\n")
            f.write(f"  - Disease Name: `{r['final']['disease_name']}`\n")
            f.write(f"  - Direct Answer: `{r['final']['direct_answer']}`\n")
            f.write(f"  - Treatment: `{r['final']['treatment']}`\n")
            f.write(f"  - Needs Expert: `{r['final']['needs_expert']}`\n\n")

            f.write(f"- **Popup Stages Log**:\n")
            for st in r["stages_tracked"]:
                f.write(f"  - `[{st['stage']}]` -> `{st['status']}` ({st['msg']})\n")
            f.write("\n---\n\n")

    print(f"Trace completed and report written to {out_file}")

if __name__ == "__main__":
    run_trace()
