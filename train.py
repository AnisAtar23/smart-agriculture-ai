"""
Train a crop-disease classifier with transfer learning (ResNet50 by default).

Expects a folder structure produced by split_dataset.py:
    data_dir/train/<class>/*.jpg
    data_dir/val/<class>/*.jpg

Usage:
    python train.py --data_dir "C:/path/to/dataset_split" --out checkpoints --epochs 15
"""
import argparse
import json
import time
from pathlib import Path

import torch
import torch.nn as nn
from torch.optim import Adam
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms
from sklearn.metrics import f1_score, accuracy_score
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]


def build_model(arch: str, num_classes: int):
    if arch == "resnet50":
        weights = models.ResNet50_Weights.DEFAULT
        model = models.resnet50(weights=weights)
        in_features = model.fc.in_features
        model.fc = nn.Linear(in_features, num_classes)
        backbone_params = [p for n, p in model.named_parameters() if not n.startswith("fc")]
    elif arch == "efficientnet_b0":
        weights = models.EfficientNet_B0_Weights.DEFAULT
        model = models.efficientnet_b0(weights=weights)
        in_features = model.classifier[1].in_features
        model.classifier[1] = nn.Linear(in_features, num_classes)
        backbone_params = [p for n, p in model.named_parameters() if not n.startswith("classifier")]
    else:
        raise ValueError(f"Unsupported arch: {arch}")
    return model, backbone_params


def set_backbone_trainable(backbone_params, trainable: bool):
    for p in backbone_params:
        p.requires_grad = trainable


def run_epoch(model, loader, device, optimizer=None):
    is_train = optimizer is not None
    model.train() if is_train else model.eval()

    total_loss, all_preds, all_labels = 0.0, [], []
    criterion = nn.CrossEntropyLoss()

    with torch.set_grad_enabled(is_train):
        for images, labels in loader:
            images, labels = images.to(device), labels.to(device)
            outputs = model(images)
            loss = criterion(outputs, labels)

            if is_train:
                optimizer.zero_grad()
                loss.backward()
                optimizer.step()

            total_loss += loss.item() * images.size(0)
            preds = outputs.argmax(dim=1).detach().cpu().tolist()
            all_preds.extend(preds)
            all_labels.extend(labels.detach().cpu().tolist())

    avg_loss = total_loss / len(loader.dataset)
    acc = accuracy_score(all_labels, all_preds)
    macro_f1 = f1_score(all_labels, all_preds, average="macro")
    return avg_loss, acc, macro_f1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data_dir", required=True, help="Folder containing train/ and val/ subfolders")
    ap.add_argument("--arch", default="resnet50", choices=["resnet50", "efficientnet_b0"])
    ap.add_argument("--out", default="checkpoints", help="Where to save the best model + mapping + plots")
    ap.add_argument("--img_size", type=int, default=224)
    ap.add_argument("--batch_size", type=int, default=32)
    ap.add_argument("--freeze_epochs", type=int, default=3, help="Epochs training only the head")
    ap.add_argument("--finetune_epochs", type=int, default=12, help="Epochs training the full network")
    ap.add_argument("--head_lr", type=float, default=1e-3)
    ap.add_argument("--finetune_lr", type=float, default=1e-5)
    ap.add_argument("--patience", type=int, default=4, help="Early-stopping patience, in epochs, on val macro-F1")
    ap.add_argument("--num_workers", type=int, default=0, help="Number of dataloader workers (0 is safest on Windows)")
    args = ap.parse_args()

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Using device: {device}")
    if device.type == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)} ({torch.cuda.get_device_properties(0).total_memory / (1024**3):.2f} GB VRAM)")
        torch.backends.cudnn.benchmark = True
    else:
        print("No GPU detected — running on CPU.")

    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    train_tf = transforms.Compose([
        transforms.RandomResizedCrop(args.img_size, scale=(0.8, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])
    val_tf = transforms.Compose([
        transforms.Resize((args.img_size, args.img_size)),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])

    data_dir = Path(args.data_dir)
    train_path = data_dir / "train"
    val_path = data_dir / "valid" if (data_dir / "valid").exists() else data_dir / "val"

    train_ds = datasets.ImageFolder(train_path, transform=train_tf)
    val_ds = datasets.ImageFolder(val_path, transform=val_tf)

    # Sanity check: class lists must match between train and val
    if train_ds.classes != val_ds.classes:
        raise SystemExit(
            f"Class mismatch between train and val!\ntrain: {train_ds.classes}\nval: {val_ds.classes}"
        )

    num_classes = len(train_ds.classes)
    print(f"Classes ({num_classes}): {train_ds.classes}")

    train_loader = DataLoader(train_ds, batch_size=args.batch_size, shuffle=True, num_workers=args.num_workers)
    val_loader = DataLoader(val_ds, batch_size=args.batch_size, shuffle=False, num_workers=args.num_workers)

    # Save class_to_idx now, so it's available even if training is interrupted
    with open(out_dir / "class_to_idx.json", "w") as f:
        json.dump(train_ds.class_to_idx, f, indent=2)

    model, backbone_params = build_model(args.arch, num_classes)
    model.to(device)

    history = {"train_loss": [], "val_loss": [], "train_acc": [], "val_acc": [], "val_f1": []}
    best_f1 = -1.0
    epochs_without_improvement = 0

    # ---- Phase 1: train head only ----
    print(f"\n=== Phase 1: training head only ({args.freeze_epochs} epochs) ===")
    set_backbone_trainable(backbone_params, trainable=False)
    optimizer = Adam(filter(lambda p: p.requires_grad, model.parameters()), lr=args.head_lr)

    for epoch in range(1, args.freeze_epochs + 1):
        t0 = time.time()
        train_loss, train_acc, _ = run_epoch(model, train_loader, device, optimizer)
        val_loss, val_acc, val_f1 = run_epoch(model, val_loader, device, optimizer=None)
        history["train_loss"].append(train_loss); history["val_loss"].append(val_loss)
        history["train_acc"].append(train_acc); history["val_acc"].append(val_acc)
        history["val_f1"].append(val_f1)
        print(f"[head {epoch}/{args.freeze_epochs}] "
              f"train_loss={train_loss:.4f} train_acc={train_acc:.3f} | "
              f"val_loss={val_loss:.4f} val_acc={val_acc:.3f} val_f1={val_f1:.3f} "
              f"({time.time()-t0:.1f}s)")
        if val_f1 > best_f1:
            best_f1 = val_f1
            torch.save(model.state_dict(), out_dir / "best_model.pt")

    # ---- Phase 2: fine-tune full network ----
    print(f"\n=== Phase 2: fine-tuning full network (up to {args.finetune_epochs} epochs, patience={args.patience}) ===")
    set_backbone_trainable(backbone_params, trainable=True)
    optimizer = Adam(model.parameters(), lr=args.finetune_lr)

    for epoch in range(1, args.finetune_epochs + 1):
        t0 = time.time()
        train_loss, train_acc, _ = run_epoch(model, train_loader, device, optimizer)
        val_loss, val_acc, val_f1 = run_epoch(model, val_loader, device, optimizer=None)
        history["train_loss"].append(train_loss); history["val_loss"].append(val_loss)
        history["train_acc"].append(train_acc); history["val_acc"].append(val_acc)
        history["val_f1"].append(val_f1)
        print(f"[finetune {epoch}/{args.finetune_epochs}] "
              f"train_loss={train_loss:.4f} train_acc={train_acc:.3f} | "
              f"val_loss={val_loss:.4f} val_acc={val_acc:.3f} val_f1={val_f1:.3f} "
              f"({time.time()-t0:.1f}s)")

        if val_f1 > best_f1:
            best_f1 = val_f1
            epochs_without_improvement = 0
            torch.save(model.state_dict(), out_dir / "best_model.pt")
            print(f"  -> new best model saved (val_f1={best_f1:.3f})")
        else:
            epochs_without_improvement += 1
            if epochs_without_improvement >= args.patience:
                print(f"  Early stopping: no val_f1 improvement for {args.patience} epochs.")
                break

    # ---- Save training curves ----
    epochs_range = range(1, len(history["train_loss"]) + 1)
    fig, axes = plt.subplots(1, 2, figsize=(12, 4))
    axes[0].plot(epochs_range, history["train_loss"], label="train")
    axes[0].plot(epochs_range, history["val_loss"], label="val")
    axes[0].set_title("Loss"); axes[0].set_xlabel("epoch"); axes[0].legend()
    axes[1].plot(epochs_range, history["train_acc"], label="train acc")
    axes[1].plot(epochs_range, history["val_acc"], label="val acc")
    axes[1].plot(epochs_range, history["val_f1"], label="val macro-F1", linestyle="--")
    axes[1].set_title("Accuracy / F1"); axes[1].set_xlabel("epoch"); axes[1].legend()
    fig.tight_layout()
    fig.savefig(out_dir / "training_curves.png", dpi=150)

    with open(out_dir / "history.json", "w") as f:
        json.dump(history, f, indent=2)

    print(f"\nBest val macro-F1: {best_f1:.3f}")
    print(f"Saved: {out_dir/'best_model.pt'}, {out_dir/'class_to_idx.json'}, {out_dir/'training_curves.png'}")


if __name__ == "__main__":
    main()
