"""
Evaluate a trained checkpoint on the held-out test set.

Usage:
    python evaluate.py --data_dir "C:/path/to/dataset_split" --checkpoint checkpoints/best_model.pt --arch resnet50
"""
import argparse
import json
from pathlib import Path

import torch
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms
from sklearn.metrics import classification_report, confusion_matrix
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]


def build_model(arch: str, num_classes: int):
    if arch == "resnet50":
        model = models.resnet50(weights=None)
        model.fc = torch.nn.Linear(model.fc.in_features, num_classes)
    elif arch == "efficientnet_b0":
        model = models.efficientnet_b0(weights=None)
        model.classifier[1] = torch.nn.Linear(model.classifier[1].in_features, num_classes)
    else:
        raise ValueError(f"Unsupported arch: {arch}")
    return model


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_dir", required=True, help="Folder containing a test/ subfolder")
    ap.add_argument("--checkpoint", required=True)
    ap.add_argument("--class_map", default=None, help="Defaults to class_to_idx.json next to the checkpoint")
    ap.add_argument("--arch", default="resnet50", choices=["resnet50", "efficientnet_b0"])
    ap.add_argument("--img_size", type=int, default=224)
    ap.add_argument("--batch_size", type=int, default=32)
    ap.add_argument("--num_workers", type=int, default=0, help="Number of dataloader workers (0 is safest on Windows)")
    ap.add_argument("--out", default=None, help="Where to save the confusion matrix image (defaults next to checkpoint)")
    args = ap.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ckpt_path = Path(args.checkpoint)
    class_map_path = Path(args.class_map) if args.class_map else ckpt_path.parent / "class_to_idx.json"
    out_path = Path(args.out) if args.out else ckpt_path.parent / "confusion_matrix.png"

    with open(class_map_path) as f:
        class_to_idx = json.load(f)
    idx_to_class = {v: k for k, v in class_to_idx.items()}
    classes = [idx_to_class[i] for i in range(len(idx_to_class))]

    tf = transforms.Compose([
        transforms.Resize((args.img_size, args.img_size)),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])
    test_ds = datasets.ImageFolder(Path(args.data_dir) / "test", transform=tf)

    if test_ds.classes != classes:
        print("WARNING: test folder class order differs from training class_to_idx.json.")
        print(f"  test folder classes: {test_ds.classes}")
        print(f"  training classes:    {classes}")
        print("  Proceeding using the training class order for consistent reporting.\n")

    test_loader = DataLoader(test_ds, batch_size=args.batch_size, shuffle=False, num_workers=args.num_workers)

    model = build_model(args.arch, len(classes))
    model.load_state_dict(torch.load(ckpt_path, map_location=device))
    model.to(device)
    model.eval()

    all_preds, all_labels = [], []
    with torch.no_grad():
        for images, labels in test_loader:
            images = images.to(device)
            outputs = model(images)
            preds = outputs.argmax(dim=1).cpu().tolist()
            all_preds.extend(preds)
            all_labels.extend(labels.tolist())

    print("\n=== Classification report (test set) ===")
    print(classification_report(all_labels, all_preds, target_names=classes, digits=3, zero_division=0))

    cm = confusion_matrix(all_labels, all_preds)
    fig, ax = plt.subplots(figsize=(max(6, len(classes) * 0.5), max(6, len(classes) * 0.5)))
    im = ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(len(classes))); ax.set_xticklabels(classes, rotation=90)
    ax.set_yticks(range(len(classes))); ax.set_yticklabels(classes)
    ax.set_xlabel("Predicted"); ax.set_ylabel("Actual")
    ax.set_title("Confusion matrix (test set)")
    fig.colorbar(im)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    print(f"\nConfusion matrix saved to: {out_path.resolve()}")


if __name__ == "__main__":
    main()
