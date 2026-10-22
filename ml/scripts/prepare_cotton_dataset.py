"""
Stage 2: Cotton Disease Dataset Manifest Generator
Scans C:\\Users\\anisa\\Documents\\Plant Dataset\\Cotton (2)\\cotton\\
Computes 64-bit perceptual dHash to prevent duplicate leakage between train and test.
Partitions into 70% Train, 15% Val, 15% Test.
Exports data/splits/cotton_group_split.csv and cotton_group_split.json.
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
DATA_DIR = Path(r"C:\Users\anisa\Documents\Plant Dataset\Cotton (2)\cotton")
OUT_SPLITS_DIR = ROOT_DIR / "data" / "splits"
OUT_SPLITS_DIR.mkdir(parents=True, exist_ok=True)

def compute_dhash(img: Image.Image, hash_size: int = 8) -> str:
    """Computes difference hash (dHash) for visual deduplication."""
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
    print(f"Scanning Cotton dataset from: {DATA_DIR}")
    if not DATA_DIR.exists():
        print(f"Error: {DATA_DIR} does not exist.")
        sys.exit(1)

    classes = [d.name for d in sorted(DATA_DIR.iterdir()) if d.is_dir()]
    print(f"Found {len(classes)} classes: {classes}")

    records = []
    for c in classes:
        c_dir = DATA_DIR / c
        img_paths = [p for p in c_dir.iterdir() if p.suffix.lower() in [".jpg", ".jpeg", ".png", ".bmp"]]
        print(f"  Class '{c}': {len(img_paths)} images")
        for p in img_paths:
            try:
                with Image.open(p) as img:
                    dhash = compute_dhash(img)
            except Exception as e:
                dhash = "0" * 16

            records.append({
                "filename": p.name,
                "full_path": str(p),
                "crop": "Cotton",
                "class_name": f"Cotton_{c}",
                "dhash_hex": dhash,
            })

    print(f"\nTotal images collected: {len(records)}")

    # Group duplicate or near-duplicate images within each class using dHash (Hamming <= 3)
    class_groups = defaultdict(list)
    for r in records:
        class_groups[r["class_name"]].append(r)

    grouped_records = []
    random.seed(42)

    for c_name, items in class_groups.items():
        clusters = [] # list of lists
        for it in items:
            assigned = False
            for cluster in clusters:
                rep_hash = cluster[0]["dhash_hex"]
                if hamming_distance(it["dhash_hex"], rep_hash) <= 3:
                    cluster.append(it)
                    assigned = True
                    break
            if not assigned:
                clusters.append([it])

        print(f"Class '{c_name}': {len(items)} images clustered into {len(clusters)} distinct leaf groups")

        # Shuffle clusters and assign split
        random.shuffle(clusters)
        n_clusters = len(clusters)
        n_train = int(n_clusters * 0.70)
        n_val = int(n_clusters * 0.15)
        # remainder to test

        for idx, cluster in enumerate(clusters):
            group_id = f"grp_{c_name}_{idx+1:05d}"
            if idx < n_train:
                split = "train"
            elif idx < n_train + n_val:
                split = "val"
            else:
                split = "test"

            for item in cluster:
                item["group_id"] = group_id
                item["split"] = split
                grouped_records.append(item)

    df = pd.DataFrame(grouped_records)
    print("\nDataset Split Summary across Splits:")
    print(df.groupby(["split", "class_name"]).size().unstack(fill_value=0))

    csv_path = OUT_SPLITS_DIR / "cotton_group_split.csv"
    json_path = OUT_SPLITS_DIR / "cotton_group_split.json"
    df.to_csv(csv_path, index=False)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(grouped_records, f, indent=2)

    print(f"\nSaved manifest to:")
    print(f"  CSV:  {csv_path}")
    print(f"  JSON: {json_path}")

if __name__ == "__main__":
    main()
