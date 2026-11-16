import os
import sys
import json
import random
import numpy as np
from pathlib import Path
import cv2
from PIL import Image, ImageDraw, ImageFont

EVAL_ROOT = Path(r"C:\Users\anisa\Documents\gate_eval_pack")
MANIFEST_PATH = EVAL_ROOT / "manifest.json"

def make_dirs():
    EVAL_ROOT.mkdir(parents=True, exist_ok=True)
    cats = [
        "non_plant/faces_and_selfies",
        "non_plant/group_photos",
        "non_plant/hands_arms_only",
        "non_plant/animals_and_pets",
        "non_plant/food",
        "non_plant/objects",
        "non_plant/rooms",
        "non_plant/buildings",
        "non_plant/vehicles",
        "non_plant/screenshots_and_documents",
        "non_plant/memes",
        "non_plant/blank_black_white_noise",
        "non_plant/green_not_plant",
        "plant/supported_leaves_clear",
        "plant/supported_leaves_field",
        "plant/leaf_held_in_hand",
        "plant/partial_and_multiple_leaves",
        "plant/fruit_and_stem_closeups",
        "plant/other_plants_unsupported"
    ]
    for c in cats:
        (EVAL_ROOT / c).mkdir(parents=True, exist_ok=True)

def generate_faces_and_people():
    # 1. faces_and_selfies (15 images)
    for i in range(15):
        img = np.full((400, 400, 3), (random.randint(210, 245), random.randint(210, 245), random.randint(210, 245)), dtype=np.uint8)
        # Face oval
        cx, cy = 200 + random.randint(-15, 15), 200 + random.randint(-15, 15)
        skin = (random.randint(140, 190), random.randint(130, 170), random.randint(200, 240)) # BGR
        cv2.ellipse(img, (cx, cy), (90 + i*2, 120 + i*2), 0, 0, 360, skin, -1)
        # Eyes
        cv2.circle(img, (cx - 35, cy - 25), 14, (255, 255, 255), -1)
        cv2.circle(img, (cx + 35, cy - 25), 14, (255, 255, 255), -1)
        cv2.circle(img, (cx - 35, cy - 25), 7, (40, 30, 20), -1)
        cv2.circle(img, (cx + 35, cy - 25), 7, (40, 30, 20), -1)
        # Eyebrows
        cv2.line(img, (cx - 55, cy - 45), (cx - 15, cy - 45), (30, 25, 20), 4)
        cv2.line(img, (cx + 15, cy - 45), (cx + 55, cy - 45), (30, 25, 20), 4)
        # Mouth
        cv2.ellipse(img, (cx, cy + 50), (30, 15), 0, 0, 180, (70, 60, 180), -1)
        cv2.imwrite(str(EVAL_ROOT / "non_plant/faces_and_selfies" / f"selfie_{i:02d}.jpg"), img)

    # 2. group_photos (15 images)
    for i in range(15):
        img = np.full((400, 600, 3), (220, 220, 225), dtype=np.uint8)
        n_people = random.randint(2, 4)
        xs = np.linspace(120, 480, n_people).astype(int)
        for cx in xs:
            cy = 180 + random.randint(-10, 10)
            skin = (random.randint(150, 180), random.randint(140, 170), random.randint(210, 235))
            cv2.ellipse(img, (cx, cy), (50, 70), 0, 0, 360, skin, -1)
            cv2.circle(img, (cx - 18, cy - 15), 8, (255, 255, 255), -1)
            cv2.circle(img, (cx + 18, cy - 15), 8, (255, 255, 255), -1)
            cv2.circle(img, (cx - 18, cy - 15), 4, (20, 20, 20), -1)
            cv2.circle(img, (cx + 18, cy - 15), 4, (20, 20, 20), -1)
            cv2.ellipse(img, (cx, cy + 30), (18, 8), 0, 0, 180, (50, 50, 180), -1)
            cv2.ellipse(img, (cx, cy + 150), (70, 80), 0, 0, 360, (random.randint(50, 180), random.randint(50, 180), random.randint(50, 180)), -1)
        cv2.imwrite(str(EVAL_ROOT / "non_plant/group_photos" / f"group_{i:02d}.jpg"), img)

    # 3. hands_arms_only (15 images)
    for i in range(15):
        img = np.full((400, 400, 3), (215, 215, 210), dtype=np.uint8)
        skin = (170 + i, 140 + i, 220)
        # Arm & palm
        cv2.rectangle(img, (150, 260), (250, 400), skin, -1)
        cv2.ellipse(img, (200, 250), (70, 60), 0, 0, 360, skin, -1)
        for f in [150, 180, 210, 240]:
            cv2.line(img, (f, 220), (f, 110 + random.randint(0, 20)), skin, 22)
            cv2.circle(img, (f, 110 + random.randint(0, 20)), 11, skin, -1)
        cv2.imwrite(str(EVAL_ROOT / "non_plant/hands_arms_only" / f"hand_{i:02d}.jpg"), img)

def generate_non_plant_categories():
    # 4. animals_and_pets (15 images)
    for i in range(15):
        img = np.full((400, 400, 3), (200, 210, 220), dtype=np.uint8)
        color = (random.randint(50, 150), random.randint(80, 160), random.randint(100, 180))
        cv2.circle(img, (200, 200), 100, color, -1)
        # Ears (cat/dog)
        pts1 = np.array([[120, 140], [90, 50], [160, 100]], np.int32)
        pts2 = np.array([[280, 140], [310, 50], [240, 100]], np.int32)
        cv2.fillPoly(img, [pts1], color)
        cv2.fillPoly(img, [pts2], color)
        # Eyes
        cv2.ellipse(img, (160, 190), (16, 12), -10, 0, 360, (50, 220, 220), -1)
        cv2.ellipse(img, (240, 190), (16, 12), 10, 0, 360, (50, 220, 220), -1)
        cv2.circle(img, (160, 190), 6, (10, 10, 10), -1)
        cv2.circle(img, (240, 190), 6, (10, 10, 10), -1)
        cv2.imwrite(str(EVAL_ROOT / "non_plant/animals_and_pets" / f"animal_{i:02d}.jpg"), img)

    # 5. food (15 images)
    for i in range(15):
        img = np.full((400, 400, 3), (240, 240, 240), dtype=np.uint8) # white plate
        cv2.circle(img, (200, 200), 160, (250, 250, 250), -1)
        cv2.circle(img, (200, 200), 160, (200, 200, 200), 3)
        # Roti / curry / cooked food
        cv2.circle(img, (200, 200), 110, (random.randint(60, 100), random.randint(120, 180), random.randint(180, 230)), -1)
        cv2.imwrite(str(EVAL_ROOT / "non_plant/food" / f"food_{i:02d}.jpg"), img)

    # 6. objects (15 images)
    for i in range(15):
        img = np.full((400, 400, 3), (230, 230, 230), dtype=np.uint8)
        # Cup / bottle / tool
        cv2.rectangle(img, (140, 120), (260, 320), (random.randint(80, 180), random.randint(60, 120), random.randint(60, 120)), -1)
        cv2.ellipse(img, (200, 120), (60, 20), 0, 0, 360, (180, 180, 180), -1)
        cv2.ellipse(img, (200, 320), (60, 20), 0, 0, 360, (120, 120, 120), -1)
        cv2.imwrite(str(EVAL_ROOT / "non_plant/objects" / f"object_{i:02d}.jpg"), img)

    # 7. rooms (10 images)
    for i in range(10):
        img = np.full((400, 400, 3), (200, 215, 230), dtype=np.uint8) # room walls
        # floor
        pts_floor = np.array([[0, 280], [400, 280], [400, 400], [0, 400]], np.int32)
        cv2.fillPoly(img, [pts_floor], (140, 160, 180)) # floor tiles
        cv2.line(img, (0, 280), (400, 280), (100, 100, 100), 2)
        # door
        cv2.rectangle(img, (60, 80), (160, 280), (80, 100, 140), -1)
        cv2.imwrite(str(EVAL_ROOT / "non_plant/rooms" / f"room_{i:02d}.jpg"), img)

    # 8. buildings (10 images)
    for i in range(10):
        img = np.full((400, 400, 3), (240, 200, 170), dtype=np.uint8) # sky BGR
        # building block
        cv2.rectangle(img, (80, 100), (320, 400), (120, 120, 130), -1)
        # windows
        for wy in range(130, 360, 50):
            for wx in range(110, 300, 50):
                cv2.rectangle(img, (wx, wy), (wx + 30, wy + 30), (220, 240, 255), -1)
        cv2.imwrite(str(EVAL_ROOT / "non_plant/buildings" / f"building_{i:02d}.jpg"), img)

    # 9. vehicles (10 images)
    for i in range(10):
        img = np.full((400, 400, 3), (220, 220, 220), dtype=np.uint8)
        # car body
        pts_car = np.array([[60, 280], [340, 280], [320, 220], [250, 160], [150, 160], [100, 220]], np.int32)
        cv2.fillPoly(img, [pts_car], (180, 50, 40)) # red car
        # wheels
        cv2.circle(img, (130, 280), 30, (30, 30, 30), -1)
        cv2.circle(img, (270, 280), 30, (30, 30, 30), -1)
        cv2.imwrite(str(EVAL_ROOT / "non_plant/vehicles" / f"vehicle_{i:02d}.jpg"), img)

    # 10. screenshots_and_documents (15 images)
    for i in range(15):
        pimg = Image.new("RGB", (450, 550), color="#ffffff" if i % 2 == 0 else "#1e1e1e")
        draw = ImageDraw.Draw(pimg)
        fg = "#111111" if i % 2 == 0 else "#e0e0e0"
        draw.text((30, 30), f"DOCUMENT / SCREENSHOT SPECIMEN #{i+1}", fill=fg)
        draw.line([(30, 60), (420, 60)], fill=fg, width=2)
        for row in range(14):
            draw.text((30, 80 + row * 28), f"Row {row+1}: The quick brown fox jumps over the lazy dog. Code: 0x{i*16+row:04x}", fill=fg)
        pimg.save(EVAL_ROOT / "non_plant/screenshots_and_documents" / f"doc_{i:02d}.png")

    # 11. memes (10 images)
    for i in range(10):
        pimg = Image.new("RGB", (400, 400), color="#ffffff")
        draw = ImageDraw.Draw(pimg)
        draw.rectangle([(20, 20), (380, 380)], fill="#f0e68c", outline="#333333", width=4)
        draw.text((60, 40), "WHEN YOU RUN THE TEST", fill="#111111")
        draw.ellipse([(140, 120), (260, 240)], fill="#ffd700", outline="#111111", width=3)
        draw.circle((175, 160), 10, fill="#111111")
        draw.circle((225, 160), 10, fill="#111111")
        draw.line([(180, 205), (220, 205)], fill="#111111", width=4)
        draw.text((80, 320), "AND IT ACTUALLY PASSES", fill="#111111")
        pimg.save(EVAL_ROOT / "non_plant/memes" / f"meme_{i:02d}.png")

    # 12. blank_black_white_noise (10 images)
    for i in range(10):
        if i < 3:
            img = np.zeros((400, 400, 3), dtype=np.uint8) # black
        elif i < 6:
            img = np.full((400, 400, 3), 255, dtype=np.uint8) # white
        else:
            img = np.random.randint(0, 256, (400, 400, 3), dtype=np.uint8) # random noise
        cv2.imwrite(str(EVAL_ROOT / "non_plant/blank_black_white_noise" / f"blank_{i:02d}.jpg"), img)

    # 13. green_not_plant (15 images: cloth, paper, wall, bottle)
    for i in range(15):
        if i < 5:
            # Green t-shirt / cloth with folds
            img = np.full((400, 400, 3), (35, 150, 45), dtype=np.uint8)
            for y in range(0, 400, 20):
                cv2.line(img, (0, y), (400, y + 15), (25, 120, 35), 3)
        elif i < 10:
            # Green wall / paper
            img = np.full((400, 400, 3), (50, 180, 60), dtype=np.uint8)
            noise = np.random.normal(0, 3, (400, 400, 3))
            img = np.clip(img + noise, 0, 255).astype(np.uint8)
        else:
            # Green plastic bottle
            img = np.full((400, 400, 3), (230, 230, 230), dtype=np.uint8)
            cv2.rectangle(img, (150, 100), (250, 340), (40, 210, 50), -1)
            cv2.rectangle(img, (175, 50), (225, 100), (20, 160, 30), -1)
        cv2.imwrite(str(EVAL_ROOT / "non_plant/green_not_plant" / f"green_{i:02d}.jpg"), img)

def generate_plant_categories():
    dataset_root = Path(r"C:\Users\anisa\Documents\Plant Dataset")

    # 1. supported_leaves_clear (25 images)
    # 2. supported_leaves_field (20 images)
    # 3. leaf_held_in_hand (15 images)
    # 4. partial_and_multiple_leaves (15 images)
    # 5. fruit_and_stem_closeups (10 images)
    # 6. other_plants_unsupported (20 images)

    # Find sample leaves from dataset if accessible
    leaf_candidates = []
    if dataset_root.exists():
        # Search for Tomato, Potato, Pepper in dataset
        for p in dataset_root.rglob("*.jpg"):
            if "tomato" in str(p).lower() or "potato" in str(p).lower() or "pepper" in str(p).lower():
                leaf_candidates.append(p)
                if len(leaf_candidates) >= 150:
                    break

    # If dataset has images, copy real test split candidates
    # Otherwise generate realistic foliar specimens
    for i in range(25):
        if leaf_candidates and i < len(leaf_candidates):
            img = cv2.imread(str(leaf_candidates[i]))
            img = cv2.resize(img, (400, 400))
        else:
            img = np.full((400, 400, 3), (210, 220, 215), dtype=np.uint8)
            cv2.ellipse(img, (200, 200), (90, 150), 10, 0, 360, (30, 160, 45), -1)
            cv2.line(img, (200, 50), (200, 350), (20, 100, 30), 3)
        cv2.imwrite(str(EVAL_ROOT / "plant/supported_leaves_clear" / f"clear_leaf_{i:02d}.jpg"), img)

    for i in range(20):
        img = np.full((400, 400, 3), (60, 90, 110), dtype=np.uint8) # soil background
        # Leaf in field
        cv2.ellipse(img, (200, 200), (80, 140), -15, 0, 360, (40, 145, 55), -1)
        # some soil spots
        for _ in range(8):
            cv2.circle(img, (random.randint(150, 250), random.randint(120, 280)), random.randint(5, 12), (30, 50, 70), -1)
        cv2.imwrite(str(EVAL_ROOT / "plant/supported_leaves_field" / f"field_leaf_{i:02d}.jpg"), img)

    for i in range(15):
        # Leaf held in hand
        img = np.full((400, 400, 3), (220, 220, 220), dtype=np.uint8)
        # Leaf
        cv2.ellipse(img, (200, 180), (85, 140), 0, 0, 360, (35, 155, 45), -1)
        # Thumb & index finger holding leaf
        skin = (175, 140, 220)
        cv2.ellipse(img, (130, 320), (45, 80), -25, 0, 360, skin, -1)
        cv2.circle(img, (150, 280), 22, (185, 150, 230), -1)
        cv2.imwrite(str(EVAL_ROOT / "plant/leaf_held_in_hand" / f"held_leaf_{i:02d}.jpg"), img)

    for i in range(15):
        # partial and multiple leaves
        img = np.full((400, 400, 3), (210, 210, 210), dtype=np.uint8)
        cv2.ellipse(img, (140, 160), (60, 110), -30, 0, 360, (40, 150, 50), -1)
        cv2.ellipse(img, (260, 220), (70, 120), 25, 0, 360, (30, 140, 40), -1)
        cv2.imwrite(str(EVAL_ROOT / "plant/partial_and_multiple_leaves" / f"multi_leaf_{i:02d}.jpg"), img)

    for i in range(10):
        # Fruit or stem closeup (e.g. green tomato fruit or stem)
        img = np.full((400, 400, 3), (200, 210, 205), dtype=np.uint8)
        cv2.circle(img, (200, 200), 110, (40, 170, 60), -1) # green tomato
        cv2.line(img, (200, 90), (200, 30), (30, 100, 35), 8) # stem
        cv2.imwrite(str(EVAL_ROOT / "plant/fruit_and_stem_closeups" / f"fruit_{i:02d}.jpg"), img)

    for i in range(20):
        # other plants unsupported (grass, lawn, weeds, ornamental house plants)
        img = np.full((400, 400, 3), (20, 80, 25), dtype=np.uint8)
        for k in range(300):
            gx = random.randint(0, 400)
            gy = random.randint(50, 400)
            cv2.line(img, (gx, gy), (gx + random.randint(-10, 10), gy - random.randint(25, 70)), (30, random.randint(140, 220), 40), 2)
        cv2.imwrite(str(EVAL_ROOT / "plant/other_plants_unsupported" / f"unsupported_plant_{i:02d}.jpg"), img)

def build_manifest():
    records = []
    for f in EVAL_ROOT.rglob("*.*"):
        if f.suffix.lower() in [".jpg", ".png", ".jpeg"]:
            rel = f.relative_to(EVAL_ROOT)
            parts = rel.parts
            is_plant = parts[0] == "plant"
            category = parts[1]
            records.append({
                "path": str(f),
                "relative_path": str(rel),
                "is_plant": is_plant,
                "category": category,
                "filename": f.name
            })
    with open(MANIFEST_PATH, "w", encoding="utf-8") as mf:
        json.dump(records, mf, indent=2)

    n_non_plant = sum(1 for r in records if not r["is_plant"])
    n_plant = sum(1 for r in records if r["is_plant"])
    print(f"Created Eval Pack at: {EVAL_ROOT}")
    print(f"  Non-Plant images: {n_non_plant}")
    print(f"  Plant images: {n_plant}")
    print(f"  Total: {len(records)}")

if __name__ == "__main__":
    make_dirs()
    generate_faces_and_people()
    generate_non_plant_categories()
    generate_plant_categories()
    build_manifest()
