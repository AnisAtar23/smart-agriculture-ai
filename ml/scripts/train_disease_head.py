"""
Stage 2: Crop-Specific Disease Classification Head Training & Calibration Script
Default: Tomato Disease Head (10 Classes)
Governed by Phase 1.4 & Phase 1.2.D Calibration Specification:
- Trained strictly on zero-leakage group-split manifests (data/splits/plantvillage_group_split.csv)
- Automatic Mixed Precision (AMP fp16) on NVIDIA RTX 2050 Mobile (4GB VRAM)
- Post-hoc Temperature Scaling calibration (T) learned on validation holdout
- Expected Calibration Error (ECE) calculation before and after calibration
- Exports model checkpoint, class map, metrics.json, and calibration temperature to backend/models/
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

class DiseaseDataset(Dataset):
    def __init__(self, df: pd.DataFrame, class_to_idx: dict, transform=None):
        self.df = df.reset_index(drop=True)
        self.class_to_idx = class_to_idx
        self.transform = transform

    def __len__(self):
        return len(self.df)

    def __getitem__(self, idx):
        row = self.df.iloc[idx]
        img_path = row["full_path"]
        class_name = row["class_name"]
        label = self.class_to_idx[class_name]
        try:
            with Image.open(img_path) as img:
                img_rgb = img.convert("RGB")
        except Exception:
            img_rgb = Image.new("RGB", (224, 224), (128, 128, 128))

        if self.transform:
            tensor = self.transform(img_rgb)
        else:
            tensor = transforms.ToTensor()(img_rgb)

        return tensor, label

class TemperatureScaler(nn.Module):
    """
    Learns a scalar temperature T = exp(log_temp) > 0 on the validation set to calibrate model confidence.
    """
    def __init__(self):
        super().__init__()
        self.log_temp = nn.Parameter(torch.zeros(1))

    def forward(self, logits):
        return logits / torch.exp(self.log_temp)

def compute_ece(probs: np.ndarray, targets: np.ndarray, n_bins: int = 15) -> float:
    """Computes Expected Calibration Error (ECE)."""
    bin_boundaries = np.linspace(0, 1, n_bins + 1)
    confidences = np.max(probs, axis=1)
    predictions = np.argmax(probs, axis=1)
    accuracies = (predictions == targets)

    ece = 0.0
    for bin_lower, bin_upper in zip(bin_boundaries[:-1], bin_boundaries[1:]):
        in_bin = (confidences > bin_lower) & (confidences <= bin_upper)
        prop_in_bin = np.mean(in_bin)
        if prop_in_bin > 0:
            accuracy_in_bin = np.mean(accuracies[in_bin])
            avg_confidence_in_bin = np.mean(confidences[in_bin])
            ece += np.abs(avg_confidence_in_bin - accuracy_in_bin) * prop_in_bin

    return float(ece)

def get_git_commit():
    try:
        res = subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True, check=True)
        return res.stdout.strip()
    except Exception:
        return "UNKNOWN"

def train_disease_head(config_path: str, max_epochs: int = None, dry_run: bool = False):
    print("=" * 70, flush=True)
    print("STAGE 2 CROP-SPECIFIC DISEASE HEAD TRAINING & CALIBRATION", flush=True)
    print("=" * 70, flush=True)

    with open(config_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"Device: {device} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})", flush=True)

    seed = cfg["training"].get("seed", 42)
    torch.manual_seed(seed)
    np.random.seed(seed)

    manifest_csv = Path(cfg["dataset"]["manifest_csv"])
    if not manifest_csv.exists():
        print(f"ERROR: Manifest missing at {manifest_csv}", flush=True)
        sys.exit(1)

    df_all = pd.read_csv(manifest_csv)
    crop_filter = cfg["dataset"].get("crop_filter", "Tomato")
    df_crop = df_all[df_all["crop"] == crop_filter].reset_index(drop=True)

    class_names = [cfg["classes"][i] for i in range(len(cfg["classes"]))]
    class_to_idx = {name: idx for idx, name in enumerate(class_names)}
    num_classes = len(class_names)

    train_df = df_crop[df_crop["split"] == "train"].reset_index(drop=True)
    val_df = df_crop[df_crop["split"] == "val"].reset_index(drop=True)
    test_df = df_crop[df_crop["split"] == "test"].reset_index(drop=True)

    if dry_run:
        print("[DRY RUN MODE] Limiting to 100 samples per split for sanity check.", flush=True)
        train_df = train_df.sample(n=min(120, len(train_df)), random_state=seed)
        val_df = val_df.sample(n=min(40, len(val_df)), random_state=seed)
        test_df = test_df.sample(n=min(40, len(test_df)), random_state=seed)

    print(f"Crop: {crop_filter} | {num_classes} classes", flush=True)
    print(f"Train samples: {len(train_df)} | Val samples: {len(val_df)} | Test samples: {len(test_df)}", flush=True)

    # Transforms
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
    train_loader = DataLoader(DiseaseDataset(train_df, class_to_idx, train_transform), batch_size=batch_size, shuffle=True, num_workers=0, pin_memory=True)
    val_loader = DataLoader(DiseaseDataset(val_df, class_to_idx, eval_transform), batch_size=batch_size, shuffle=False, num_workers=0, pin_memory=True)
    test_loader = DataLoader(DiseaseDataset(test_df, class_to_idx, eval_transform), batch_size=batch_size, shuffle=False, num_workers=0, pin_memory=True)

    # Model: ResNet-50
    arch = cfg["model"].get("architecture", "resnet50")
    print(f"Instantiating {arch} for {num_classes} disease classes...", flush=True)
    if arch == "resnet50":
        model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
        in_features = model.fc.in_features
        model.fc = nn.Sequential(
            nn.Dropout(p=cfg["model"].get("dropout", 0.3)),
            nn.Linear(in_features, num_classes)
        )
    else:
        model = models.efficientnet_b0(weights=models.EfficientNet_B0_Weights.DEFAULT)
        in_features = model.classifier[1].in_features
        model.classifier[1] = nn.Linear(in_features, num_classes)

    model = model.to(device)

    # Optimizer, Loss, Scheduler
    lr = float(cfg["training"]["optimizer"].get("lr", 2e-4))
    weight_decay = float(cfg["training"]["optimizer"].get("weight_decay", 1e-2))
    optimizer = torch.optim.AdamW(model.parameters(), lr=lr, weight_decay=weight_decay)

    total_epochs = max_epochs if max_epochs is not None else cfg["training"].get("epochs", 15)
    scheduler = torch.optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=total_epochs, eta_min=1e-6)
    criterion = nn.CrossEntropyLoss(label_smoothing=cfg["training"]["loss"].get("label_smoothing", 0.1))

    scaler = torch.amp.GradScaler('cuda') if device.type == "cuda" else None

    out_dir = Path(cfg["checkpoint"]["output_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    best_macro_f1 = 0.0
    best_epoch = 0
    patience = cfg["early_stopping"].get("patience", 4)
    epochs_no_improve = 0

    history = []
    start_time = time.time()

    print(f"\nStarting training loop for {total_epochs} epochs (AMP fp16: {scaler is not None})...\n", flush=True)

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
              f"Val Loss: {epoch_val_loss:.4f}, Val Acc: {val_acc*100:5.2f}%, Val F1: {val_macro_f1:.4f}", flush=True)

        if val_macro_f1 > best_macro_f1:
            best_macro_f1 = val_macro_f1
            best_epoch = epoch
            epochs_no_improve = 0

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
                print(f"\n[!] Early stopping triggered at epoch {epoch}.", flush=True)
                break

    total_training_time = time.time() - start_time
    print(f"\nTraining completed in {total_training_time/60:.2f} minutes. Best Epoch: {best_epoch} (Macro-F1: {best_macro_f1:.4f})", flush=True)

    # 5. Temperature Scaling Calibration on Validation Set
    print("\n--- Temperature Scaling Calibration (Phase 1.2.D) ---", flush=True)
    best_checkpoint = torch.load(out_dir / "best_model.pt", map_location=device, weights_only=False)
    model.load_state_dict(best_checkpoint["model_state_dict"])
    model.eval()

    val_logits_list, val_labels_list = [], []
    with torch.no_grad():
        for inputs, targets in val_loader:
            inputs = inputs.to(device)
            outputs = model(inputs)
            val_logits_list.append(outputs)
            val_labels_list.append(targets.to(device))

    val_logits = torch.cat(val_logits_list, dim=0)
    val_labels = torch.cat(val_labels_list, dim=0)

    # Compute uncalibrated ECE on validation set
    uncalibrated_probs = torch.softmax(val_logits, dim=1).cpu().numpy()
    ece_before = compute_ece(uncalibrated_probs, val_labels.cpu().numpy())

    # Optimize temperature T via LBFGS
    scaler_model = TemperatureScaler().to(device)
    nll_criterion = nn.CrossEntropyLoss()
    optimizer_t = torch.optim.LBFGS([scaler_model.log_temp], lr=0.01, max_iter=50)

    def eval_temp():
        optimizer_t.zero_grad()
        loss = nll_criterion(scaler_model(val_logits), val_labels)
        loss.backward()
        return loss

    optimizer_t.step(eval_temp)
    learned_temperature = float(torch.exp(scaler_model.log_temp).item())

    # Compute calibrated ECE
    with torch.no_grad():
        calibrated_probs = torch.softmax(scaler_model(val_logits), dim=1).cpu().numpy()
    ece_after = compute_ece(calibrated_probs, val_labels.cpu().numpy())

    print(f"Optimal Learned Temperature (T): {learned_temperature:.4f}", flush=True)
    print(f"Validation ECE: {ece_before*100:.2f}% -> {ece_after*100:.2f}% (Reduced Calibration Error by {abs(ece_before-ece_after)*100:.2f}%)", flush=True)

    # Save Temperature Calibration Parameter
    temp_path = out_dir / "temperature_calibration.json"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump({
            "temperature": round(learned_temperature, 4),
            "val_ece_before": round(ece_before, 4),
            "val_ece_after": round(ece_after, 4)
        }, f, indent=2)
    print(f"Saved calibration parameters to {temp_path.resolve()}", flush=True)

    # 6. Final Evaluation on Held-Out Test Set (with Temperature Scaling)
    print("\n--- Final Evaluation on Held-Out Test Split ---", flush=True)
    test_logits_list, test_labels_list = [], []
    with torch.no_grad():
        for inputs, targets in test_loader:
            inputs = inputs.to(device)
            outputs = model(inputs)
            test_logits_list.append(outputs)
            test_labels_list.append(targets.to(device))

    test_logits = torch.cat(test_logits_list, dim=0)
    test_labels = torch.cat(test_labels_list, dim=0)

    test_probs_calibrated = torch.softmax(test_logits / learned_temperature, dim=1).cpu().numpy()
    test_targets_np = test_labels.cpu().numpy()
    test_preds = np.argmax(test_probs_calibrated, axis=1)

    test_acc = float(np.mean(test_preds == test_targets_np))
    test_macro_f1 = float(f1_score(test_targets_np, test_preds, average="macro", zero_division=0))
    test_ece = compute_ece(test_probs_calibrated, test_targets_np)
    prec, rec, f1, _ = precision_recall_fscore_support(test_targets_np, test_preds, labels=list(range(num_classes)), average=None, zero_division=0)

    per_class_metrics = {}
    for i, name in enumerate(class_names):
        per_class_metrics[name] = {
            "precision": round(float(prec[i]), 4),
            "recall": round(float(rec[i]), 4),
            "f1": round(float(f1[i]), 4)
        }

    print(f"Held-Out Test Accuracy: {test_acc*100:.2f}% | Test Macro-F1: {test_macro_f1:.4f} | Test ECE: {test_ece*100:.2f}%\n", flush=True)
    print(f"{'Disease Class':<40} | Precision | Recall | F1-Score", flush=True)
    print("-" * 70, flush=True)
    for name, m in per_class_metrics.items():
        print(f"{name:<40} | {m['precision']:<9.4f} | {m['recall']:<6.4f} | {m['f1']:<8.4f}", flush=True)

    # 7. Save Metrics
    metrics_path = out_dir / "metrics.json"
    metrics_data = {
        "model_name": f"Stage 2 {crop_filter} Disease Head",
        "architecture": arch,
        "crop": crop_filter,
        "num_classes": num_classes,
        "classes": cfg["classes"],
        "git_commit": get_git_commit(),
        "training_duration_s": round(total_training_time, 2),
        "best_epoch": best_epoch,
        "best_val_macro_f1": round(best_macro_f1, 4),
        "test_accuracy": round(test_acc * 100, 2),
        "test_macro_f1": round(test_macro_f1, 4),
        "learned_temperature": round(learned_temperature, 4),
        "test_ece": round(test_ece, 4),
        "per_class_metrics": per_class_metrics,
        "training_history": history
    }
    with open(metrics_path, "w", encoding="utf-8") as f:
        json.dump(metrics_data, f, indent=2)
    print(f"\nSaved metrics: {metrics_path.resolve()}", flush=True)

    class_map_path = out_dir / "class_to_idx.json"
    with open(class_map_path, "w", encoding="utf-8") as f:
        json.dump({name: i for i, name in cfg["classes"].items()}, f, indent=2)
    print(f"Saved class map: {class_map_path.resolve()}", flush=True)

    return metrics_data

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train Stage 2 Crop Disease Head")
    parser.add_argument("--config", type=str, default="ml/configs/tomato_disease_head.yaml", help="Path to config YAML")
    parser.add_argument("--epochs", type=int, default=None, help="Override number of epochs")
    parser.add_argument("--dry-run", action="store_true", help="Run a fast sanity check on 120 samples")
    args = parser.parse_args()

    train_disease_head(config_path=args.config, max_epochs=args.epochs, dry_run=args.dry_run)
