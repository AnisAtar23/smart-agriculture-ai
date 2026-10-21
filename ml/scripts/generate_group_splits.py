"""
Zero-Leakage Group Split Generator for PlantVillage Dataset
Governed by Phase 1.3 Data & Group Splitting Specification:
- Computes 64-bit difference hash (dHash) for all original unaugmented images.
- Clusters near-duplicates with Hamming distance <= 4 and/or matching UUID prefixes into group_ids.
- Deterministically splits by group_id: 70% Train, 15% Validation, 15% Test.
- Ensures ZERO group leakage between train, validation, and test splits.
- Saves manifest to data/splits/plantvillage_group_split.csv and .json.
"""

import sys
import os
import json
import time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np
import pandas as pd
from PIL import Image

# Ensure UTF-8 output on Windows console
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

# Disjoint Set Union (Union-Find) for near-duplicate clustering
class UnionFind:
    def __init__(self, elements):
        self.parent = {el: el for el in elements}
        self.rank = {el: 0 for el in elements}

    def find(self, i):
        path = []
        while self.parent[i] != i:
            path.append(i)
            i = self.parent[i]
        for node in path:
            self.parent[node] = i
        return i

    def union(self, i, j):
        root_i = self.find(i)
        root_j = self.find(j)
        if root_i != root_j:
            if self.rank[root_i] < self.rank[root_j]:
                self.parent[root_i] = root_j
            elif self.rank[root_i] > self.rank[root_j]:
                self.parent[root_j] = root_i
            else:
                self.parent[root_j] = root_i
                self.rank[root_i] += 1
            return True
        return False

def compute_dhash(img_path: Path, hash_size: int = 8) -> int:
    """Computes a 64-bit difference hash (dHash) as an integer."""
    try:
        with Image.open(img_path) as img:
            gray = img.convert('L').resize((hash_size + 1, hash_size), Image.Resampling.BILINEAR)
            pixels = np.asarray(gray)
            diff = pixels[:, 1:] > pixels[:, :-1]
            val = 0
            for b in diff.flatten():
                val = (val << 1) | int(b)
            return val
    except Exception as e:
        return 0

def extract_uuid_prefix(filename: str) -> str:
    """Extracts the initial UUID prefix before ___ if present."""
    if "___" in filename:
        return filename.split("___")[0].strip()
    return ""

def process_single_image(args):
    img_path, class_name, crop_name = args
    h_int = compute_dhash(img_path)
    uuid_pref = extract_uuid_prefix(img_path.name)
    return {
        "filename": img_path.name,
        "full_path": str(img_path),
        "class_name": class_name,
        "crop": crop_name,
        "dhash": h_int,
        "dhash_hex": f"{h_int:016x}",
        "uuid_prefix": uuid_pref
    }

def main():
    root_dataset = Path(r"C:\Users\anisa\Documents\Plant Dataset\archive\PlantVillage")
    if not root_dataset.exists():
        print(f"ERROR: Dataset path not found: {root_dataset}")
        sys.exit(1)

    output_dir = Path("data/splits")
    output_dir.mkdir(parents=True, exist_ok=True)

    print("=" * 70)
    print("PLANTVILLAGE ZERO-LEAKAGE GROUP SPLIT GENERATOR (Phase 1 Step 1.3)")
    print("=" * 70)
    print(f"Dataset Root: {root_dataset}")
    print(f"Output Directory: {output_dir.resolve()}")

    subdirs = sorted([d for d in root_dataset.iterdir() if d.is_dir() and d.name != "PlantVillage"])
    print(f"Detected {len(subdirs)} Disease Classes across Pepper, Potato, Tomato\n")

    crop_mapping = {
        "Pepper": "Pepper",
        "Potato": "Potato",
        "Tomato": "Tomato"
    }

    tasks = []
    for d in subdirs:
        class_name = d.name
        crop = "Unknown"
        for k in crop_mapping:
            if class_name.startswith(k):
                crop = k
                break
        
        # Avoid duplicate matching on case-insensitive Windows filesystem
        files = [f for f in d.iterdir() if f.is_file() and f.suffix.lower() in [".jpg", ".jpeg", ".png"]]
        for f in files:
            tasks.append((f, class_name, crop))

    total_images = len(tasks)
    print(f"Total raw unaugmented images discovered: {total_images}")
    print("Computing 64-bit perceptual dHash across all images using thread pool...")

    t0 = time.time()
    records = []
    with ThreadPoolExecutor(max_workers=8) as executor:
        for rec in executor.map(process_single_image, tasks):
            records.append(rec)
    t_hash = time.time() - t0
    print(f"Computed {len(records)} dHashes in {t_hash:.2f} seconds ({len(records)/t_hash:.1f} imgs/sec)")

    df = pd.DataFrame(records)

    # Near-duplicate clustering within each class
    # Two images are clustered if:
    # 1. Matching UUID prefix (same photographed plant specimen) OR
    # 2. Hamming distance <= 4 on 64-bit dHash
    print("\nClustering near-duplicates into unified leaf groups (Hamming threshold <= 4)...")
    t0_cluster = time.time()
    
    group_assignments = []
    total_groups_formed = 0

    for class_name, group_df in df.groupby("class_name"):
        indices = group_df.index.tolist()
        uf = UnionFind(indices)

        # 1. Cluster by UUID prefix
        prefix_map = {}
        for idx in indices:
            pref = group_df.loc[idx, "uuid_prefix"]
            if pref:
                if pref in prefix_map:
                    uf.union(idx, prefix_map[pref])
                else:
                    prefix_map[pref] = idx

        # 2. Cluster by Hamming distance <= 4
        hashes = group_df["dhash"].to_numpy()
        n = len(indices)
        
        # Fast comparison using bitwise XOR and bit_count
        for i in range(n):
            h_i = hashes[i]
            idx_i = indices[i]
            for j in range(i + 1, n):
                h_j = hashes[j]
                idx_j = indices[j]
                dist = (int(h_i) ^ int(h_j)).bit_count()
                if dist <= 4:
                    uf.union(idx_i, idx_j)

        # Assign unique group_id string
        root_to_group = {}
        for idx in indices:
            root = uf.find(idx)
            if root not in root_to_group:
                total_groups_formed += 1
                root_to_group[root] = f"grp_{class_name}_{total_groups_formed:06d}"
            group_assignments.append((idx, root_to_group[root]))

    for idx, grp_id in group_assignments:
        df.loc[idx, "group_id"] = grp_id

    t_cluster = time.time() - t0_cluster
    num_unique_groups = df["group_id"].nunique()
    print(f"Clustering completed in {t_cluster:.2f} seconds.")
    print(f"Total Unique Leaf Groups / Clusters Formed: {num_unique_groups} (Reduction: {total_images - num_unique_groups} near-duplicates linked)")

    # Group-level Stratified Partitioning (70% Train, 15% Val, 15% Test)
    # Ensuring no group is split across sets
    print("\nPartitioning groups into Train (70%), Val (15%), Test (15%)...")
    np.random.seed(42)

    df["split"] = ""
    split_counts = {"train": 0, "val": 0, "test": 0}

    for class_name, group_df in df.groupby("class_name"):
        unique_grps = group_df["group_id"].unique()
        # Count images per group for balanced allocation
        grp_sizes = group_df["group_id"].value_counts().to_dict()
        
        # Shuffle groups deterministically
        shuffled_grps = np.random.permutation(unique_grps)
        
        target_total = len(group_df)
        target_train = int(0.70 * target_total)
        target_val = int(0.15 * target_total)

        train_grps, val_grps, test_grps = set(), set(), set()
        cur_train, cur_val, cur_test = 0, 0, 0

        for grp in shuffled_grps:
            size = grp_sizes[grp]
            if cur_train + size <= target_train or (cur_val >= target_val and cur_test >= (target_total - target_train - target_val)):
                train_grps.add(grp)
                cur_train += size
            elif cur_val + size <= target_val:
                val_grps.add(grp)
                cur_val += size
            else:
                test_grps.add(grp)
                cur_test += size

        for idx in group_df.index:
            grp = group_df.loc[idx, "group_id"]
            if grp in train_grps:
                df.loc[idx, "split"] = "train"
                split_counts["train"] += 1
            elif grp in val_grps:
                df.loc[idx, "split"] = "val"
                split_counts["val"] += 1
            else:
                df.loc[idx, "split"] = "test"
                split_counts["test"] += 1

    # Verify ZERO leakage
    train_groups = set(df[df["split"] == "train"]["group_id"])
    val_groups = set(df[df["split"] == "val"]["group_id"])
    test_groups = set(df[df["split"] == "test"]["group_id"])

    overlap_train_val = len(train_groups.intersection(val_groups))
    overlap_train_test = len(train_groups.intersection(test_groups))
    overlap_val_test = len(val_groups.intersection(test_groups))

    print("\n--- Zero-Leakage Group Integrity Verification ---")
    print(f"Overlap Train & Val:  {overlap_train_val} groups")
    print(f"Overlap Train & Test: {overlap_train_test} groups")
    print(f"Overlap Val & Test:   {overlap_val_test} groups")

    if overlap_train_val > 0 or overlap_train_test > 0 or overlap_val_test > 0:
        print("CRITICAL FAILURE: Group leakage detected!")
        sys.exit(1)
    else:
        print("[VERIFIED] ZERO Group Leakage across all splits!")

    # Distribution Report
    print("\n--- Final Image Distribution across Splits ---")
    for s in ["train", "val", "test"]:
        cnt = len(df[df["split"] == s])
        grp_cnt = df[df["split"] == s]["group_id"].nunique()
        print(f"  {s.upper():<6}: {cnt:>5} images ({cnt/total_images*100:>5.2f}%) across {grp_cnt:>5} unique leaf groups")

    print("\n--- Per-Class Distribution Matrix ---")
    class_matrix = pd.crosstab(df["class_name"], df["split"])
    print(class_matrix.to_string())

    # Export manifests
    csv_path = output_dir / "plantvillage_group_split.csv"
    json_path = output_dir / "plantvillage_group_split.json"
    stats_path = output_dir / "plantvillage_split_stats.json"

    export_df = df[["filename", "full_path", "crop", "class_name", "group_id", "split", "dhash_hex"]]
    export_df.to_csv(csv_path, index=False)
    print(f"\nSaved CSV manifest: {csv_path.resolve()} ({len(export_df)} rows)")

    export_df.to_json(json_path, orient="records", indent=2)
    print(f"Saved JSON manifest: {json_path.resolve()}")

    stats = {
        "dataset": "PlantVillage Original (Unaugmented)",
        "source_root": str(root_dataset),
        "total_images": total_images,
        "total_unique_groups": num_unique_groups,
        "hamming_distance_threshold": 4,
        "zero_leakage_verified": True,
        "split_counts": {s: int(len(df[df["split"] == s])) for s in ["train", "val", "test"]},
        "split_percentages": {s: round(len(df[df["split"] == s]) / total_images * 100, 2) for s in ["train", "val", "test"]},
        "class_breakdown": class_matrix.to_dict()
    }
    with open(stats_path, "w", encoding="utf-8") as f:
        json.dump(stats, f, indent=2)
    print(f"Saved Stats Report: {stats_path.resolve()}")
    print("\nPhase 1 Step 1.3 Group Split Execution Complete!")

if __name__ == "__main__":
    main()
