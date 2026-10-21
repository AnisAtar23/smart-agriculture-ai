"""
Stage 1 Crop Identification & Botanical Gate Training Script
Architecture: MobileNetV3-Large (Pretrained)
Hardware: NVIDIA GeForce RTX 2050 (4GB VRAM) with Automatic Mixed Precision (AMP fp16)
Governed by Phase 1.4 Training Specification:
- Reproducible YAML config loading
- Cosine Annealing learning rate schedule
- Early stopping on macro-F1
- Checkpointing under backend/models/stage1_crop_id/mobilenetv3/v1/ with metrics.json and git hash
"""

import sys
import os
import json
import time
import argparse
import subprocess
from pathlib import Path
import yaml
import numpy as np
import pandas as pd
from PIL import Image
from sklearn.metrics import f1_score, precision_recall_fscore_support

import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torchvision import models, transforms

# Ensure UTF-8 output on Windows console
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')

class CropDataset(Dataset):
    def __init__(self, df: pd.DataFrame, transform=None):
        self.df = df.reset_index(drop=True)
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_path = row["full_path"]
        label = int(row["class_idx"])
        try:
            with Image.open(img_path) as img:
                img_rgb = img.convert("RGB")
        except Exception:
            # Fallback for corrupted/missing images: blank gray image
            img_rgb = Image.new("RGB", (224, 224), (128, 128, 128))

        if self.transform:
            tensor = self.transform(img_rgb)
        else:
            tensor = transforms.ToTensor()(img_rgb)

        return tensor, label

def get_git_commit():
    try:
        res = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
        return res.stdout.strip()
    except Exception:
        return "UNKNOWN"

def train_model(config_path: str, max_epochs: int = None, dry_run: bool = False):
    print("=" * 70)
    print("STAGE 1 CROP IDENTIFICATION & BOTANICAL GATE TRAINING")
    print("=" * 70)

    with open(config_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")

    seed = cfg["training"].get("seed", 42)
    torch.manual_seed(seed)
    np.random.seed(seed)

    # 1. Load Data Splits
    train_csv = Path(cfg["dataset"]["train_manifest"])
    val_csv = Path(cfg["dataset"]["val_manifest"])
    test_csv = Path(cfg["dataset"]["test_manifest"])

    if not train_csv.exists() or not val_csv.exists():
        print(f"ERROR: Manifests missing. Expected: {train_csv}")
        sys.exit(1)

    train_df = pd.read_csv(train_csv)
    val_df = pd.read_csv(val_csv)
    test_df = pd.read_csv(test_csv)

    if dry_run:
        print("[DRY RUN MODE] Limiting dataset to 100 samples per split for quick sanity check.")
        train_df = train_df.sample(n=min(120, len(train_df)), random_state=seed)
        val_df = val_df.sample(n=min(36, len(val_df)), random_state=seed)
        test_df = test_df.sample(n=min(36, len(test_df)), random_state=seed)

    print(f"Train samples: {len(train_df)} | Val samples: {len(val_df)} | Test samples: {len(test_df)}")

    # 2. Data Transforms
    train_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.RandomHorizontalFlip(p=0.5),
        transforms.RandomVerticalFlip(p=0.2),
        transforms.ColorJitter(brightness=0.15, contrast=0.15, saturation=0.15),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    eval_transform = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    batch_size = cfg["dataset"].get("batch_size", 16)
    train_loader = DataLoader(CropDataset(train_df, train_transform), batch_size=batch_size, shuffle=True, num_workers=0, pin_memory=True)
    val_loader = DataLoader(CropDataset(val_df, eval_transform), batch_size=batch_size, shuffle=False, num_workers=0, pin_memory=True)
    test_loader = DataLoader(CropDataset(test_df, eval_transform), batch_size=batch_size, shuffle=False, num_workers=0, pin_memory=True)

    # 3. Model Setup: MobileNetV3-Large
    num_classes = cfg["model"].get("num_classes", 12)
    print(f"Instantiating MobileNetV3-Large for {num_classes} classes...")
    model = models.mobilenet_v3_large(weights=models.MobileNet_V3_Large_Weights.DEFAULT)
    in_features = model.classifier[0].in_features
    model.classifier = nn.Sequential(
        nn.Linear(in_features, 1024),
        nn.Hardswish(),
        nn.Dropout(p=cfg["model"].get("dropout", 0.2)),
        nn.Linear(1024, num_classes)
    )
    model = model.to(device)

    # 4. Optimizer, Scheduler, Loss
    lr = float(cfg["training"]["optimizer"].get("lr", 3e-4))
    weight_decay = float(cfg["training"]["optimizer"].get("weight_decay", 1e-2))
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)
    
    total_epochs = max_epochs if max_epochs is not None else cfg["training"].get("epochs", 15)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=total_epochs, eta_min=1e-6)
    criterion = nn.CrossEntropyLoss(label_smoothing=cfg["training"]["loss"].get("label_smoothing", 0.1))

    # PyTorch Automatic Mixed Precision (AMP)
    scaler = torch.amp.GradScaler('cuda') if device.type == "cuda" else None

    # Output directory
    out_dir = Path(cfg["checkpoint"]["output_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    best_macro_f1 = 0.0
    best_epoch = 0
    patience = cfg["early_stopping"].get("patience", 4)
    epochs_no_improve = 0

    history = []
    start_time = time.time()

    print(f"\nStarting training loop for {total_epochs} epochs (AMP fp16: {scaler is not None})...\n")

    for epoch in range(1, total_epochs + 1):
        t0 = time.time()
        model.train()
        train_loss = 0.0
        train_correct = 0
        total_train = 0

        for inputs, targets in train_loader:
            inputs, targets = inputs.to(device), targets.to(device)
            optimizer.zero_grad()

            if scaler:
                with torch.amp.autocast('cuda'):
                    outputs = model(inputs)
                    loss = criterion(outputs, targets)
                scaler.scale(loss).backward()
                scaler.step(optimizer)
                scaler.update()
            else:
                outputs = model(inputs)
                loss = criterion(outputs, targets)
                loss.backward()
                optimizer.step()

            train_loss += loss.item() * inputs.size(0)
            preds = torch.argmax(outputs, dim=1)
            train_correct += (preds == targets).sum().item()
            total_train += inputs.size(0)

        scheduler.step()
        epoch_train_loss = train_loss / total_train
        epoch_train_acc = train_correct / total_train

        # Validation phase
        model.eval()
        val_loss = 0.0
        val_preds, val_targets = [], []

        with torch.no_grad():
            for inputs, targets in val_loader:
                inputs, targets = inputs.to(device), targets.to(device)
                if scaler:
                    with torch.amp.autocast('cuda'):
                        outputs = model(inputs)
                        loss = criterion(outputs, targets)
                else:
                    outputs = model(inputs)
                    loss = criterion(outputs, targets)

                val_loss += loss.item() * inputs.size(0)
                preds = torch.argmax(outputs, dim=1)
                val_preds.extend(preds.cpu().numpy())
                val_targets.extend(targets.cpu().numpy())

        epoch_val_loss = val_loss / len(val_df)
        val_acc = np.mean(np.array(val_preds) == np.array(val_targets))
        val_macro_f1 = f1_score(val_targets, val_preds, average="macro", zero_division=0)
        epoch_time = time.time() - t0

        record = {
            "epoch": epoch,
            "train_loss": round(epoch_train_loss, 4),
            "train_acc": round(epoch_train_acc * 100, 2),
            "val_loss": round(epoch_val_loss, 4),
            "val_acc": round(val_acc * 100, 2),
            "val_macro_f1": round(val_macro_f1, 4),
            "lr": round(scheduler.get_last_lr()[0], 7),
            "duration_s": round(epoch_time, 1)
        }
        history.append(record)

        print(f"Epoch [{epoch:02d}/{total_epochs:02d}] ({epoch_time:.1f}s) - "
              f"Train Loss: {epoch_train_loss:.4f}, Train Acc: {epoch_train_acc*100:5.2f}% | "
              f"Val Loss: {epoch_val_loss:.4f}, Val Acc: {val_acc*100:5.2f}%, Val F1: {val_macro_f1:.4f}")

        # Check for best model
        if val_macro_f1 > best_macro_f1:
            best_macro_f1 = val_macro_f1
            best_epoch = epoch
            epochs_no_improve = 0

            # Save best model checkpoint
            best_model_path = out_dir / "best_model.pt"
            torch.save({
                "epoch": int(epoch),
                "model_state_dict": model.state_dict(),
                "optimizer_state_dict": optimizer.state_dict(),
                "val_macro_f1": float(val_macro_f1),
                "val_acc": float(val_acc),
                "classes": cfg["classes"],
                "git_commit": str(get_git_commit())
            }, best_model_path)
            print(f"  [+] Saved new best model checkpoint to {best_model_path.name} (Macro-F1: {val_macro_f1:.4f})", flush=True)
        else:
            epochs_no_improve += 1
            if epochs_no_improve >= patience and epoch >= 5:
                print(f"\n[!] Early stopping triggered at epoch {epoch} (no macro-F1 improvement for {patience} epochs).")
                break

    total_training_time = time.time() - start_time
    print(f"\nTraining completed in {total_training_time/60:.2f} minutes. Best Epoch: {best_epoch} (Macro-F1: {best_macro_f1:.4f})")

    # 5. Final Evaluation on Held-Out Test Set
    print("\n--- Final Evaluation on Held-Out Test Split ---")
    best_checkpoint = torch.load(out_dir / "best_model.pt", map_location=device, weights_only=False)
    model.load_state_dict(best_checkpoint["model_state_dict"])
    model.eval()

    test_preds, test_targets = [], []
    with torch.no_grad():
        for inputs, targets in test_loader:
            inputs = inputs.to(device)
            outputs = model(inputs)
            preds = torch.argmax(outputs, dim=1)
            test_preds.extend(preds.cpu().numpy())
            test_targets.extend(targets.numpy())

    test_acc = float(np.mean(np.array(test_preds) == np.array(test_targets)))
    test_macro_f1 = float(f1_score(test_targets, test_preds, average="macro", zero_division=0))
    prec, rec, f1, _ = precision_recall_fscore_support(test_targets, test_preds, average=None, zero_division=0)

    class_names = [cfg["classes"][i] for i in range(num_classes)]
    per_class_metrics = {}
    for i, name in enumerate(class_names):
        per_class_metrics[name] = {
            "precision": round(float(prec[i]), 4),
            "recall": round(float(rec[i]), 4),
            "f1": round(float(f1[i]), 4)
        }

    print(f"Held-Out Test Accuracy: {test_acc*100:.2f}% | Test Macro-F1: {test_macro_f1:.4f}\n")
    print(f"{'Crop / Class':<20} | Precision | Recall | F1-Score")
    print("-" * 50)
    for name, m in per_class_metrics.items():
        print(f"{name:<20} | {m['precision']:<9.4f} | {m['recall']:<6.4f} | {m['f1']:<8.4f}")

    # 6. Save Artifacts & Metrics
    metrics_path = out_dir / "metrics.json"
    metrics_data = {
        "model_name": "Stage 1 Multi-Crop Identification Backbone",
        "architecture": cfg["model"]["architecture"],
        "num_classes": num_classes,
        "classes": cfg["classes"],
        "git_commit": get_git_commit(),
        "training_duration_s": round(total_training_time, 2),
        "best_epoch": best_epoch,
        "best_val_macro_f1": round(best_macro_f1, 4),
        "test_accuracy": round(test_acc * 100, 2),
        "test_macro_f1": round(test_macro_f1, 4),
        "per_class_metrics": per_class_metrics,
        "training_history": history
    }
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics_data, f, indent=2)
    print(f"\nSaved metrics: {metrics_path.resolve()}")

    # Save class mapping
    class_map_path = out_dir / "class_to_idx.json"
    with open(class_map_path, "w", encoding="utf-8") as f:
        json.dump({name: i for i, name in cfg["classes"].items()}, f, indent=2)
    print(f"Saved class map: {class_map_path.resolve()}")

    return metrics_data

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Stage 1 Crop Identification Backbone")
    parser.add_argument("--config", type=str, default="ml/configs/crop_id_mobilenetv3.yaml", help="Path to config YAML")
    parser.add_argument("--epochs", type=int, default=None, help="Override number of epochs")
    parser.add_argument("--dry-run", action="store_true", help="Run a fast 1-epoch sanity check on 100 samples")
    args = parser.parse_args()

    train_model(config_path=args.config, max_epochs=args.epochs, dry_run=args.dry_run)
