import os
import json
import shutil
from pathlib import Path

SOURCE_ROOT = Path(r"C:\Users\anisa\Documents\Plant Dataset")
GATE_ROOT = Path(r"C:\Users\anisa\Documents\gate_eval_pack")
DEST_ROOT = Path(r"C:\Users\anisa\Documents\eval_healthy_fruit_pack")

VALID_ARCHIVE6 = SOURCE_ROOT / "archive (6)" / "New Plant Diseases Dataset(Augmented)" / "New Plant Diseases Dataset(Augmented)" / "valid"
FRUIT_ARCHIVE8 = SOURCE_ROOT / "archive (8)" / "Fruit And Vegetable Diseases Dataset"
PLANTDOC_TEST = SOURCE_ROOT / "PlantDoc-Dataset-master" / "test"
COTTON_DIR = SOURCE_ROOT / "Cotton"
SUGARCANE_DIR = SOURCE_ROOT / "Sugarcane" / "Images"

def build_pack():
    DEST_ROOT.mkdir(parents=True, exist_ok=True)
    manifest = []
    
    # Helper to copy & add to manifest
    def add_sample(src_path, category, crop, is_healthy, disease_name, part, condition):
        if not src_path.exists():
            return
        dest_folder = DEST_ROOT / category
        dest_folder.mkdir(parents=True, exist_ok=True)
        dest_path = dest_folder / src_path.name
        # avoid collisions
        idx = 1
        while dest_path.exists():
            dest_path = dest_folder / f"{src_path.stem}_{idx}{src_path.suffix}"
            idx += 1
        shutil.copy2(src_path, dest_path)
        manifest.append({
            "id": len(manifest) + 1,
            "filename": dest_path.name,
            "rel_path": str(dest_path.relative_to(DEST_ROOT)),
            "abs_path": str(dest_path),
            "category": category,
            "crop": crop,
            "is_plant": category not in ["non_plant"],
            "is_healthy": is_healthy,
            "disease_name": disease_name,
            "part": part,
            "condition": condition
        })

    print("1. Curating Healthy Leaves (Clear Conditions)...")
    healthy_clear_specs = [
        (VALID_ARCHIVE6 / "Tomato___healthy", "Tomato", 15),
        (VALID_ARCHIVE6 / "Potato___healthy", "Potato", 12),
        (VALID_ARCHIVE6 / "Pepper,_bell___healthy", "Pepper", 12),
        (VALID_ARCHIVE6 / "Apple___healthy", "Apple", 12),
        (VALID_ARCHIVE6 / "Corn_(maize)___healthy", "Corn", 12),
        (VALID_ARCHIVE6 / "Grape___healthy", "Grape", 12),
        (VALID_ARCHIVE6 / "Soybean___healthy", "Soybean", 12),
    ]
    for folder, crop, n in healthy_clear_specs:
        if folder.exists():
            files = [f for f in folder.iterdir() if f.is_file()][:n]
            for f in files:
                add_sample(f, "healthy_leaves_clear", crop, True, "Healthy", "leaf", "clear")

    # Cotton & Sugarcane healthy leaves
    cotton_healthy = COTTON_DIR / "Cotton plant disease" / "Cotton plant disease" / "Healthy leaf edited"
    if not cotton_healthy.exists():
        for d in COTTON_DIR.rglob("*Healthy leaf*"):
            if d.is_dir():
                cotton_healthy = d
                break
    if cotton_healthy.exists():
        files = [f for f in cotton_healthy.iterdir() if f.is_file()][:10]
        for f in files:
            add_sample(f, "healthy_leaves_clear", "Cotton", True, "Healthy", "leaf", "clear")

    sugarcane_healthy = SUGARCANE_DIR / "Healthy"
    if sugarcane_healthy.exists():
        files = [f for f in sugarcane_healthy.iterdir() if f.is_file()][:10]
        for f in files:
            add_sample(f, "healthy_leaves_clear", "Sugarcane", True, "Healthy", "leaf", "clear")

    print("2. Curating Healthy Leaves (Field Conditions from PlantDoc)...")
    plantdoc_healthy_specs = [
        (PLANTDOC_TEST / "Tomato leaf", "Tomato", 10),
        (PLANTDOC_TEST / "Bell_pepper leaf", "Pepper", 8),
        (PLANTDOC_TEST / "Apple leaf", "Apple", 8),
        (PLANTDOC_TEST / "grape leaf", "Grape", 8),
        (PLANTDOC_TEST / "Soyabean leaf", "Soybean", 8),
    ]
    for folder, crop, n in plantdoc_healthy_specs:
        if folder.exists():
            files = [f for f in folder.iterdir() if f.is_file()][:n]
            for f in files:
                add_sample(f, "healthy_leaves_field", crop, True, "Healthy", "leaf", "field")

    print("3. Curating Diseased Leaves (Clear Conditions)...")
    diseased_clear_specs = [
        (VALID_ARCHIVE6 / "Tomato___Early_blight", "Tomato", "Early Blight", 8),
        (VALID_ARCHIVE6 / "Tomato___Late_blight", "Tomato", "Late Blight", 8),
        (VALID_ARCHIVE6 / "Potato___Early_blight", "Potato", "Early Blight", 8),
        (VALID_ARCHIVE6 / "Corn_(maize)___Common_rust_", "Corn", "Common Rust", 8),
        (VALID_ARCHIVE6 / "Corn_(maize)___Northern_Leaf_Blight", "Corn", "Northern Corn Leaf Blight", 8),
        (VALID_ARCHIVE6 / "Grape___Black_rot", "Grape", "Black Rot", 8),
        (VALID_ARCHIVE6 / "Apple___Apple_scab", "Apple", "Apple Scab", 8),
    ]
    for folder, crop, dis, n in diseased_clear_specs:
        if folder.exists():
            files = [f for f in folder.iterdir() if f.is_file()][:n]
            for f in files:
                add_sample(f, "diseased_leaves_clear", crop, False, dis, "leaf", "clear")

    # Cotton & Sugarcane diseased leaves
    cotton_dis = COTTON_DIR / "Cotton leaves" / "Bacterial blight"
    if not cotton_dis.exists():
        for d in COTTON_DIR.rglob("*blight*"):
            if d.is_dir():
                cotton_dis = d
                break
    if cotton_dis.exists():
        files = [f for f in cotton_dis.iterdir() if f.is_file()][:8]
        for f in files:
            add_sample(f, "diseased_leaves_clear", "Cotton", False, "Bacterial Blight", "leaf", "clear")

    sugarcane_redrot = SUGARCANE_DIR / "RedRot"
    if sugarcane_redrot.exists():
        files = [f for f in sugarcane_redrot.iterdir() if f.is_file()][:8]
        for f in files:
            add_sample(f, "diseased_leaves_clear", "Sugarcane", False, "Red Rot", "leaf", "clear")

    print("4. Curating Diseased Leaves (Field Conditions from PlantDoc)...")
    plantdoc_dis_specs = [
        (PLANTDOC_TEST / "Tomato Early blight leaf", "Tomato", "Early Blight", 8),
        (PLANTDOC_TEST / "Tomato leaf late blight", "Tomato", "Late Blight", 8),
        (PLANTDOC_TEST / "Corn leaf blight", "Corn", "Northern Corn Leaf Blight", 8),
        (PLANTDOC_TEST / "grape leaf black rot", "Grape", "Black Rot", 8),
        (PLANTDOC_TEST / "Potato leaf late blight", "Potato", "Late Blight", 8),
    ]
    for folder, crop, dis, n in plantdoc_dis_specs:
        if folder.exists():
            files = [f for f in folder.iterdir() if f.is_file()][:n]
            for f in files:
                add_sample(f, "diseased_leaves_field", crop, False, dis, "leaf", "field")

    print("5. Curating Healthy Fruits...")
    healthy_fruit_specs = [
        (FRUIT_ARCHIVE8 / "Tomato__Healthy", "Tomato", 8),
        (FRUIT_ARCHIVE8 / "Bellpepper__Healthy", "Pepper", 8),
        (FRUIT_ARCHIVE8 / "Apple__Healthy", "Apple", 8),
        (FRUIT_ARCHIVE8 / "Orange__Healthy", "Orange", 8),
        (FRUIT_ARCHIVE8 / "Banana__Healthy", "Banana", 8),
        (FRUIT_ARCHIVE8 / "Mango__Healthy", "Mango", 8),
        (FRUIT_ARCHIVE8 / "Grape__Healthy", "Grape", 8),
    ]
    for folder, crop, n in healthy_fruit_specs:
        if folder.exists():
            files = [f for f in folder.iterdir() if f.is_file()][:n]
            for f in files:
                add_sample(f, "healthy_fruit", crop, True, "Healthy", "fruit", "fruit")

    print("6. Curating Diseased Fruits...")
    diseased_fruit_specs = [
        (FRUIT_ARCHIVE8 / "Tomato__Rotten", "Tomato", "Fruit Rot", 8),
        (FRUIT_ARCHIVE8 / "Apple__Rotten", "Apple", "Fruit Rot", 8),
        (FRUIT_ARCHIVE8 / "Orange__Rotten", "Orange", "Fruit Rot", 8),
        (FRUIT_ARCHIVE8 / "Banana__Rotten", "Banana", "Fruit Rot", 8),
    ]
    for folder, crop, dis, n in diseased_fruit_specs:
        if folder.exists():
            files = [f for f in folder.iterdir() if f.is_file()][:n]
            for f in files:
                add_sample(f, "diseased_fruit", crop, False, dis, "fruit", "fruit")

    print("7. Curating Non-Plants & Other Plants...")
    if GATE_ROOT.exists():
        non_plant_dirs = [
            (GATE_ROOT / "non_plant" / "faces_and_selfies", 8),
            (GATE_ROOT / "non_plant" / "hands_arms_only", 8),
            (GATE_ROOT / "non_plant" / "green_not_plant", 8),
            (GATE_ROOT / "non_plant" / "objects", 8),
        ]
        for folder, n in non_plant_dirs:
            if folder.exists():
                files = [f for f in folder.iterdir() if f.is_file()][:n]
                for f in files:
                    add_sample(f, "non_plant", "Non-Plant", None, "Non-Plant", "non_plant", "n/a")

        other_plant_dir = GATE_ROOT / "plant" / "other_plants_unsupported"
        if other_plant_dir.exists():
            files = [f for f in other_plant_dir.iterdir() if f.is_file()][:16]
            for f in files:
                add_sample(f, "other_plants", "Other-Plant", None, "Unsupported Plant", "other_plant", "field")

    manifest_path = DEST_ROOT / "manifest.json"
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2)

    print(f"\nEvaluation set build complete! Total samples: {len(manifest)}")
    print(f"Manifest written to {manifest_path}")

    # Summary by category
    cats = {}
    for m in manifest:
        cats[m["category"]] = cats.get(m["category"], 0) + 1
    for c, cnt in sorted(cats.items()):
        print(f"  {c}: {cnt}")

if __name__ == "__main__":
    build_pack()
