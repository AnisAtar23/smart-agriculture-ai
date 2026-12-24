"""
Step 2: Training 38-Class Plant Disease Classifier (Augmented PlantVillage Dataset)
Architecture: ResNet-50 (Transfer Learning with ImageNet weights)
Optimized for NVIDIA RTX 2050 (AMP Mixed Precision, CUDA Auto-tuning)
"""

import argparse
import json
import os
import sys
import time
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import torch
import torch.nn as nn
from sklearn.metrics import accuracy_score, f1_score
from torch.cuda.amp import GradScaler, autocast
from torch.optim import AdamW
from torch.optim.lr_scheduler import CosineAnnealingLR
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms

IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]

DEFAULT_DATASET_DIR = r"C:\Users\anisa\Documents\Plant Dataset\archive (6)\New Plant Diseases Dataset(Augmented)\New Plant Diseases Dataset(Augmented)"
DEFAULT_OUT_DIR = "checkpoints/step2_augmented_38class"


def check_cuda_device():
    print("=" * 70)
    print("🔍 SYSTEM & HARDWARE VERIFICATION")
    print("=" * 70)
    print(f"PyTorch Version : {torch.__version__}")
    cuda_available = torch.cuda.is_available()
    print(f"CUDA Available  : {cuda_available}")

    if cuda_available:
        device_name = torch.cuda.get_device_name(0)
        vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
        print(f"GPU Device      : {device_name} ({vram_gb:.2f} GB VRAM)")
        torch.backends.cudnn.benchmark = True
        device = torch.device("cuda:0")
    else:
        print("⚠️ Warning: CUDA not detected! Running on CPU (training will be slower).")
        device = torch.device("cpu")
    print("=" * 70)
    return device


def build_model(arch: str, num_classes: int):
    print(f"🔨 Building model architecture: {arch} (Output classes: {num_classes})")
    if arch == "resnet50":
        weights = models.ResNet50_Weights.DEFAULT
        model = models.resnet50(weights=weights)
        in_features = model.fc.in_features
        model.fc = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(in_features, num_classes)
        )
        backbone_params = [p for n, p in model.named_parameters() if not n.startswith("fc")]
        head_params = [p for n, p in model.named_parameters() if n.startswith("fc")]
    elif arch == "efficientnet_b0":
        weights = models.EfficientNet_B0_Weights.DEFAULT
        model = models.efficientnet_b0(weights=weights)
        in_features = model.classifier[1].in_features
        model.classifier = nn.Sequential(
            nn.Dropout(0.3),
            nn.Linear(in_features, num_classes)
        )
        backbone_params = [p for n, p in model.named_parameters() if not n.startswith("classifier")]
        head_params = [p for n, p in model.named_parameters() if n.startswith("classifier")]
    else:
        raise ValueError(f"Unsupported architecture: {arch}")

    return model, backbone_params, head_params


def set_trainable(params, trainable: bool):
    for p in params:
        p.requires_grad = trainable


def run_epoch(model, loader, device, criterion, optimizer=None, scaler=None, use_amp=True, desc=""):
    is_train = optimizer is not None
    model.train() if is_train else model.eval()

    total_loss = 0.0
    all_preds = []
    all_labels = []
    total_samples = len(loader.dataset)
    num_batches = len(loader)
    
    start_time = time.time()
    last_print = start_time

    with torch.set_grad_enabled(is_train):
        for batch_idx, (images, labels) in enumerate(loader):
            images = images.to(device, non_blocking=True)
            labels = labels.to(device, non_blocking=True)

            if is_train:
                optimizer.zero_grad(set_to_none=True)
                if use_amp and device.type == "cuda":
                    with autocast():
                        outputs = model(images)
                        loss = criterion(outputs, labels)
                    scaler.scale(loss).backward()
                    scaler.step(optimizer)
                    scaler.update()
                else:
                    outputs = model(images)
                    loss = criterion(outputs, labels)
                    loss.backward()
                    optimizer.step()
            else:
                if use_amp and device.type == "cuda":
                    with autocast():
                        outputs = model(images)
                        loss = criterion(outputs, labels)
                else:
                    outputs = model(images)
                    loss = criterion(outputs, labels)

            total_loss += loss.item() * images.size(0)
            preds = outputs.argmax(dim=1).detach().cpu().numpy()
            all_preds.extend(preds)
            all_labels.extend(labels.detach().cpu().numpy())

            # Progress output every 50 batches or 10 seconds
            curr_time = time.time()
            if (batch_idx + 1) % 50 == 0 or (batch_idx + 1) == num_batches:
                elapsed = curr_time - start_time
                speed = (batch_idx + 1) / elapsed
                batches_left = num_batches - (batch_idx + 1)
                eta_sec = batches_left / max(speed, 1e-5)
                running_acc = (np.array(all_preds) == np.array(all_labels)).mean() * 100
                running_loss = total_loss / len(all_preds)
                
                gpu_mem = ""
                if device.type == "cuda":
                    mem_used = torch.cuda.memory_allocated() / (1024 ** 2)
                    gpu_mem = f" | GPU Mem: {mem_used:.0f}MB"
                
                print(
                    f"  [{desc}] Batch {batch_idx+1}/{num_batches} ({((batch_idx+1)/num_batches)*100:5.1f}%) "
                    f"- Loss: {running_loss:.4f} - Acc: {running_acc:5.2f}% - ETA: {eta_sec:4.0f}s{gpu_mem}",
                    end="\r" if (batch_idx + 1) < num_batches else "\n",
                    flush=True
                )

    avg_loss = total_loss / total_samples
    acc = accuracy_score(all_labels, all_preds)
    macro_f1 = f1_score(all_labels, all_preds, average="macro")
    return avg_loss, acc, macro_f1


def find_dataset_subdirs(data_dir: Path):
    train_dir = data_dir / "train"
    if not train_dir.exists():
        raise FileNotFoundError(f"Cannot find train folder at: {train_dir}")

    # Check valid or val folder
    val_dir = data_dir / "valid"
    if not val_dir.exists():
        val_dir = data_dir / "val"
    if not val_dir.exists():
        raise FileNotFoundError(f"Cannot find valid or val folder inside: {data_dir}")

    return train_dir, val_dir


def train(args):
    device = check_cuda_device()
    use_amp = (device.type == "cuda")
    scaler = GradScaler() if use_amp else None

    data_dir = Path(args.data_dir)
    if not data_dir.exists():
        print(f"❌ Error: Dataset path not found: {data_dir}")
        sys.exit(1)

    train_dir, val_dir = find_dataset_subdirs(data_dir)
    out_dir = Path(args.out)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"\n📂 Train Data Directory: {train_dir}")
    print(f"📂 Val Data Directory  : {val_dir}")
    print(f"💾 Output Checkpoints  : {out_dir}")

    # Data Transforms
    train_tf = transforms.Compose([
        transforms.RandomResizedCrop(args.img_size, scale=(0.8, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomVerticalFlip(),
        transforms.RandomRotation(20),
        transforms.ColorJitter(brightness=0.2, contrast=0.2, saturation=0.2, hue=0.1),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])

    val_tf = transforms.Compose([
        transforms.Resize((args.img_size, args.img_size)),
        transforms.ToTensor(),
        transforms.Normalize(IMAGENET_MEAN, IMAGENET_STD),
    ])

    print("\n⏳ Loading datasets into memory...")
    train_ds = datasets.ImageFolder(train_dir, transform=train_tf)
    val_ds = datasets.ImageFolder(val_dir, transform=val_tf)

    num_classes = len(train_ds.classes)
    print(f"✅ Loaded {len(train_ds):,} training images across {num_classes} classes.")
    print(f"✅ Loaded {len(val_ds):,} validation images across {len(val_ds.classes)} classes.")

    if train_ds.classes != val_ds.classes:
        raise ValueError("Mismatch between training and validation class names!")

    # Save class mappings
    class_names = train_ds.classes
    class_to_idx = train_ds.class_to_idx
    with open(out_dir / "class_to_idx.json", "w") as f:
        json.dump(class_to_idx, f, indent=2)
    with open(out_dir / "class_names.json", "w") as f:
        json.dump(class_names, f, indent=2)
    print(f"💾 Saved class mapping to {out_dir / 'class_to_idx.json'}")

    # Data Loaders
    pin_mem = (device.type == "cuda")
    train_loader = DataLoader(
        train_ds,
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=args.num_workers,
        pin_memory=pin_mem,
        persistent_workers=(args.num_workers > 0)
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=args.num_workers,
        pin_memory=pin_mem,
        persistent_workers=(args.num_workers > 0)
    )

    # Build model
    model, backbone_params, head_params = build_model(args.arch, num_classes)
    model.to(device)
    criterion = nn.CrossEntropyLoss()

    history = {
        "train_loss": [],
        "val_loss": [],
        "train_acc": [],
        "val_acc": [],
        "val_f1": []
    }
    best_f1 = -1.0
    best_acc = 0.0
    epochs_without_improvement = 0

    # -------------------------------------------------------------
    # PHASE 1: Warmup Classifier Head (Frozen Backbone)
    # -------------------------------------------------------------
    if args.freeze_epochs > 0:
        print(f"\n" + "=" * 70)
        print(f"🚀 PHASE 1: Training Classifier Head ({args.freeze_epochs} Warmup Epochs)")
        print(f"=" * 70)
        set_trainable(backbone_params, False)
        set_trainable(head_params, True)

        optimizer = AdamW(head_params, lr=args.head_lr, weight_decay=1e-4)

        for epoch in range(1, args.freeze_epochs + 1):
            t0 = time.time()
            desc = f"Head Ep {epoch}/{args.freeze_epochs}"
            train_loss, train_acc, _ = run_epoch(
                model, train_loader, device, criterion, optimizer, scaler, use_amp, desc=desc
            )
            val_loss, val_acc, val_f1 = run_epoch(
                model, val_loader, device, criterion, optimizer=None, scaler=scaler, use_amp=use_amp, desc="Val"
            )

            history["train_loss"].append(train_loss)
            history["val_loss"].append(val_loss)
            history["train_acc"].append(train_acc)
            history["val_acc"].append(val_acc)
            history["val_f1"].append(val_f1)

            elapsed = time.time() - t0
            print(
                f"✅ [Phase 1 - Epoch {epoch:2d}/{args.freeze_epochs}] "
                f"Train Loss: {train_loss:.4f} | Acc: {train_acc*100:5.2f}% || "
                f"Val Loss: {val_loss:.4f} | Acc: {val_acc*100:5.2f}% | F1: {val_f1:.4f} ({elapsed:.1f}s)"
            )

            if val_f1 > best_f1:
                best_f1 = val_f1
                best_acc = val_acc
                torch.save(model.state_dict(), out_dir / "best_model.pt")
                # Also save complete deployment dictionary
                torch.save({
                    "arch": args.arch,
                    "num_classes": num_classes,
                    "classes": class_names,
                    "class_to_idx": class_to_idx,
                    "state_dict": model.state_dict(),
                    "val_f1": best_f1,
                    "val_acc": best_acc
                }, out_dir / "best_model_full.pth")

    # -------------------------------------------------------------
    # PHASE 2: Fine-Tuning Entire Network with Cosine Annealing
    # -------------------------------------------------------------
    print(f"\n" + "=" * 70)
    print(f"🎯 PHASE 2: Fine-Tuning Full Network ({args.finetune_epochs} Epochs, Early Stop Patience={args.patience})")
    print(f"=" * 70)
    set_trainable(backbone_params, True)
    set_trainable(head_params, True)

    # Differential learning rates: smaller for backbone, slightly larger for head
    optimizer = AdamW([
        {"params": backbone_params, "lr": args.finetune_lr},
        {"params": head_params, "lr": args.finetune_lr * 5.0}
    ], weight_decay=1e-4)

    scheduler = CosineAnnealingLR(optimizer, T_max=args.finetune_epochs, eta_min=1e-7)

    for epoch in range(1, args.finetune_epochs + 1):
        t0 = time.time()
        desc = f"FT Ep {epoch}/{args.finetune_epochs}"
        train_loss, train_acc, _ = run_epoch(
            model, train_loader, device, criterion, optimizer, scaler, use_amp, desc=desc
        )
        val_loss, val_acc, val_f1 = run_epoch(
            model, val_loader, device, criterion, optimizer=None, scaler=scaler, use_amp=use_amp, desc="Val"
        )
        scheduler.step()

        history["train_loss"].append(train_loss)
        history["val_loss"].append(val_loss)
        history["train_acc"].append(train_acc)
        history["val_acc"].append(val_acc)
        history["val_f1"].append(val_f1)

        elapsed = time.time() - t0
        print(
            f"🎯 [Phase 2 - Epoch {epoch:2d}/{args.finetune_epochs}] "
            f"Train Loss: {train_loss:.4f} | Acc: {train_acc*100:5.2f}% || "
            f"Val Loss: {val_loss:.4f} | Acc: {val_acc*100:5.2f}% | F1: {val_f1:.4f} ({elapsed:.1f}s)"
        )

        if val_f1 > best_f1:
            best_f1 = val_f1
            best_acc = val_acc
            epochs_without_improvement = 0
            torch.save(model.state_dict(), out_dir / "best_model.pt")
            torch.save({
                "arch": args.arch,
                "num_classes": num_classes,
                "classes": class_names,
                "class_to_idx": class_to_idx,
                "state_dict": model.state_dict(),
                "val_f1": best_f1,
                "val_acc": best_acc
            }, out_dir / "best_model_full.pth")
            print(f"  ⭐ New Best Model Saved! Val F1: {best_f1:.4f} | Accuracy: {best_acc*100:.2f}%")
        else:
            epochs_without_improvement += 1
            print(f"  ⚠️ No improvement for {epochs_without_improvement}/{args.patience} epochs.")
            if epochs_without_improvement >= args.patience:
                print(f"\n⏹️ Early Stopping Triggered! Best Val F1: {best_f1:.4f}")
                break

    # Save training curves & stats
    epochs_range = range(1, len(history["train_loss"]) + 1)
    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    axes[0].plot(epochs_range, history["train_loss"], label="Train Loss", color="#e74c3c", linewidth=2)
    axes[0].plot(epochs_range, history["val_loss"], label="Val Loss", color="#3498db", linewidth=2)
    axes[0].set_title("Loss Trajectory", fontsize=12, fontweight="bold")
    axes[0].set_xlabel("Epoch")
    axes[0].set_ylabel("Loss")
    axes[0].grid(True, linestyle="--", alpha=0.6)
    axes[0].legend()

    axes[1].plot(epochs_range, [x*100 for x in history["train_acc"]], label="Train Acc (%)", color="#2ecc71", linewidth=2)
    axes[1].plot(epochs_range, [x*100 for x in history["val_acc"]], label="Val Acc (%)", color="#9b59b6", linewidth=2)
    axes[1].plot(epochs_range, [x*100 for x in history["val_f1"]], label="Val Macro-F1 (%)", color="#f39c12", linestyle="--", linewidth=2)
    axes[1].set_title("Accuracy & F1 Trajectory", fontsize=12, fontweight="bold")
    axes[1].set_xlabel("Epoch")
    axes[1].set_ylabel("Percentage (%)")
    axes[1].grid(True, linestyle="--", alpha=0.6)
    axes[1].legend()

    fig.tight_layout()
    plot_path = out_dir / "training_curves.png"
    fig.savefig(plot_path, dpi=200)
    plt.close(fig)

    with open(out_dir / "history.json", "w") as f:
        json.dump(history, f, indent=2)

    print("\n" + "=" * 70)
    print("🏆 TRAINING COMPLETE")
    print("=" * 70)
    print(f"Best Validation Macro-F1: {best_f1:.4f} ({best_acc*100:.2f}% Accuracy)")
    print(f"Artifacts saved in: {out_dir.resolve()}")
    print(f" - Model Weights    : {out_dir / 'best_model.pt'}")
    print(f" - Full Model Pkg   : {out_dir / 'best_model_full.pth'}")
    print(f" - Class Mapping    : {out_dir / 'class_to_idx.json'}")
    print(f" - History & Curves : {out_dir / 'history.json'}, {plot_path}")
    print("=" * 70)


def main():
    parser = argparse.ArgumentParser(description="Step 2: 38-Class Plant Disease Classifier Training")
    parser.add_argument("--data_dir", default=DEFAULT_DATASET_DIR, help="Path to 38-class dataset root")
    parser.add_argument("--out", default=DEFAULT_OUT_DIR, help="Output directory for checkpoints and metrics")
    parser.add_argument("--arch", default="resnet50", choices=["resnet50", "efficientnet_b0"], help="Backbone")
    parser.add_argument("--img_size", type=int, default=224, help="Input image size (default: 224)")
    parser.add_argument("--batch_size", type=int, default=64, help="Batch size (64 recommended for RTX 2050 4GB)")
    parser.add_argument("--freeze_epochs", type=int, default=2, help="Epochs for warmup head training")
    parser.add_argument("--finetune_epochs", type=int, default=10, help="Epochs for full fine-tuning")
    parser.add_argument("--head_lr", type=float, default=1e-3, help="Learning rate for head")
    parser.add_argument("--finetune_lr", type=float, default=1e-4, help="Learning rate for backbone")
    parser.add_argument("--patience", type=int, default=3, help="Early stopping patience")
    parser.add_argument("--num_workers", type=int, default=2, help="Number of data loader worker threads")
    args = parser.parse_args()

    train(args)


if __name__ == "__main__":
    main()
