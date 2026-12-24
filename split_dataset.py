"""
Split a per-class-folder dataset into train/val/test.

Expected input layout:
    source/
        ClassA/ img1.jpg img2.jpg ...
        ClassB/ img1.jpg img2.jpg ...

Produces:
    dest/train/ClassA/... dest/val/ClassA/... dest/test/ClassA/...

Usage:
    python split_dataset.py --source "C:/path/to/your/dataset" --dest "C:/path/to/dataset_split"
"""
import argparse
import random
import shutil
from pathlib import Path

IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, help="Folder containing one subfolder per class")
    ap.add_argument("--dest", required=True, help="Output folder for train/val/test split")
    ap.add_argument("--val_ratio", type=float, default=0.15)
    ap.add_argument("--test_ratio", type=float, default=0.15)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--copy", action="store_true", help="Copy files instead of the default (copy2, preserves metadata)")
    args = ap.parse_args()

    random.seed(args.seed)
    source = Path(args.source)
    dest = Path(args.dest)
    class_dirs = sorted([p for p in source.iterdir() if p.is_dir()])

    if not class_dirs:
        raise SystemExit(f"No class subfolders found inside {source}")

    print(f"Found {len(class_dirs)} classes in {source}\n")
    summary = []

    for cls_dir in class_dirs:
        images = [p for p in cls_dir.iterdir() if p.is_file() and p.suffix.lower() in IMG_EXTS]
        n = len(images)
        if n == 0:
            print(f"  Skipping '{cls_dir.name}' (no direct image files found)")
            continue

        random.shuffle(images)

        n_val = max(1, int(n * args.val_ratio)) if n > 0 else 0
        n_test = max(1, int(n * args.test_ratio)) if n > 0 else 0
        n_train = n - n_val - n_test

        if n_train <= 0:
            print(f"  WARNING: '{cls_dir.name}' has only {n} images — too few to split safely. Skipping split ratios, putting all in train.")
            splits = {"train": images, "val": [], "test": []}
        else:
            splits = {
                "train": images[: n_train],
                "val": images[n_train: n_train + n_val],
                "test": images[n_train + n_val:],
            }

        for split_name, files in splits.items():
            out_dir = dest / split_name / cls_dir.name
            out_dir.mkdir(parents=True, exist_ok=True)
            for f in files:
                shutil.copy2(f, out_dir / f.name)

        summary.append((cls_dir.name, n, len(splits["train"]), len(splits["val"]), len(splits["test"])))
        print(f"  {cls_dir.name:30s} total={n:5d}  train={len(splits['train']):5d}  val={len(splits['val']):4d}  test={len(splits['test']):4d}")

    print(f"\nDone. Split dataset written to: {dest.resolve()}")
    totals = [sum(s[i] for s in summary) for i in (1, 2, 3, 4)]
    print(f"Totals: images={totals[0]}  train={totals[1]}  val={totals[2]}  test={totals[3]}")


if __name__ == "__main__":
    main()
