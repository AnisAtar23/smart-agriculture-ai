"""
Stage 2: Sugarcane Disease Dataset Manifest Generator
Combines:
1) Sugarcane-Leaf-Disease-Detection-main/Sugarcane-Leaf-Disease-Detection-main/dataset/ (Healthy, RedRot, RedRust)
2) Balanced sample from Sugarcane/Images/Healthy for high-variety normal foliage baseline.
Partitions with dHash grouping into 70% Train, 15% Val, 15% Test.
Exports data/splits/sugarcane_group_split.csv and sugarcane_group_split.json.
"""

import os
import sys
import json
import random
from pathlib import Path
from collections import defaultdict
import pandas as pd
from PIL import Image

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
BASE_DIR = Path(r"C:\Users\anisa\Documents\Plant Dataset")
PATHOLOGY_DIR = BASE_DIR / "Sugarcane-Leaf-Disease-Detection-main" / "Sugarcane-Leaf-Disease-Detection-main" / "dataset"
HEALTHY_DIR = BASE_DIR / "Sugarcane" / "Images" / "Healthy"
OUT_SPLITS_DIR = ROOT_DIR / "data" / "splits"
OUT_SPLITS_DIR.mkdir(parents=True, exist_ok=True)

def compute_dhash(img: Image.Image, hash_size: int = 8) -> str:
    gray = img.convert("L").resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
    pixels = list(gray.getdata())
    diff = []
    for row in range(hash_size):
        for col in range(hash_size):
            diff.append(pixels[row * (hash_size + 1) + col] > pixels[row * (hash_size + 1) + col + 1])
    decimal_val = 0
    hex_str = []
    for index, val in enumerate(diff):
        if val:
            decimal_val += 2 ** (index % 4)
        if (index % 4) == 3:
            hex_str.append(hex(decimal_val)[2:])
            decimal_val = 0
    return "".join(hex_str)

def hamming_distance(h1: str, h2: str) -> int:
    return bin(int(h1, 16) ^ int(h2, 16)).count("1")

def main():
    print("Collecting Sugarcane images...")
    records = []

    # 1. Pathology dataset: Healthy, RedRot, RedRust
    for c_dir in PATHOLOGY_DIR.iterdir():
        if c_dir.is_dir():
            class_name = f"Sugarcane_{c_dir.name}"
            for p in c_dir.iterdir():
                if p.suffix.lower() in [".jpg", ".jpeg", ".png", ".bmp"]:
                    try:
                        with Image.open(p) as img:
                            dh = compute_dhash(img)
                    except Exception:
                        dh = "0" * 16
                    records.append({
                        "filename": p.name,
                        "full_path": str(p),
                        "crop": "Sugarcane",
                        "class_name": class_name,
                        "dhash_hex": dh,
                    })

    # 2. Add extra healthy images (up to 75 to keep balance with RedRot 74 & RedRust 75)
    extra_healthy = [p for p in HEALTHY_DIR.iterdir() if p.suffix.lower() in [".jpg", ".jpeg", ".png"]]
    random.seed(42)
    random.shuffle(extra_healthy)
    for p in extra_healthy[:75]:
        try:
            with Image.open(p) as img:
                dh = compute_dhash(img)
        except Exception:
            dh = "0" * 16
        records.append({
            "filename": f"ext_{p.name}",
            "full_path": str(p),
            "crop": "Sugarcane",
            "class_name": "Sugarcane_Healthy",
            "dhash_hex": dh,
        })

    print(f"Total collected: {len(records)} images")
    class_groups = defaultdict(list)
    for r in records:
        class_groups[r["class_name"]].append(r)

    grouped_records = []
    for c_name, items in class_groups.items():
        clusters = []
        for it in items:
            assigned = False
            for cluster in clusters:
                if hamming_distance(it["dhash_hex"], cluster[0]["dhash_hex"]) <= 3:
                    cluster.append(it)
                    assigned = True
                    break
            if not assigned:
                clusters.append([it])

        print(f"Class '{c_name}': {len(items)} images clustered into {len(clusters)} distinct leaf groups")
        random.shuffle(clusters)
        n_clusters = len(clusters)
        n_train = int(n_clusters * 0.70)
        n_val = int(n_clusters * 0.15)

        for idx, cluster in enumerate(clusters):
            group_id = f"grp_{c_name}_{idx+1:05d}"
            split = "train" if idx < n_train else ("val" if idx < n_train + n_val else "test")
            for item in cluster:
                item["group_id"] = group_id
                item["split"] = split
                grouped_records.append(item)

    df = pd.DataFrame(grouped_records)
    print("\nDataset Split Summary across Splits:")
    print(df.groupby(["split", "class_name"]).size().unstack(fill_value=0))

    csv_path = OUT_SPLITS_DIR / "sugarcane_group_split.csv"
    json_path = OUT_SPLITS_DIR / "sugarcane_group_split.json"
    df.to_csv(csv_path, index=False)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(grouped_records, f, indent=2)

    print(f"\nSaved manifest to:")
    print(f"  CSV:  {csv_path}")
    print(f"  JSON: {json_path}")

if __name__ == "__main__":
    main()
