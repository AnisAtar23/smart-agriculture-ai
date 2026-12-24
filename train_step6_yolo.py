"""
Step 6: Multi-Crop YOLO Lesion & Severity Detector Training (30 Classes)
Dataset: Roboflow Multi-Crop Disease Dataset (21,875 Annotated Images)
Hardware: NVIDIA GeForce RTX 2050 (AMP Mixed Precision, CUDA 12.4)
"""

import argparse
import os
import shutil
import sys
from pathlib import Path
import torch

YAML_PATH = Path("data/yolo_multicrop.yaml").resolve()
DEFAULT_PROJECT = "checkpoints"
DEFAULT_NAME = "step6_yolo_multicrop"
DEPLOY_TARGET = Path("models/yolo/yolo_severity_detector.pt")


def check_cuda_device():
    print("=" * 70)
    print("🔍 STEP 6: MULTI-CROP YOLO LESION & SEVERITY DETECTOR")
    print("=" * 70)
    print(f"PyTorch Version : {torch.__version__}")
    cuda_available = torch.cuda.is_available()
    print(f"CUDA Available  : {cuda_available}")

    if cuda_available:
        device_name = torch.cuda.get_device_name(0)
        vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024 ** 3)
        print(f"GPU Acceleration: {device_name} ({vram_gb:.2f} GB VRAM)")
        device = 0
    else:
        print("⚠️ Warning: CUDA not detected! Running on CPU.")
        device = "cpu"
    print("=" * 70)
    return device


def train_yolo(args):
    device = check_cuda_device()

    try:
        from ultralytics import YOLO
    except ImportError:
        print("❌ Error: Ultralytics is not installed. Please run: pip install ultralytics")
        sys.exit(1)

    if not YAML_PATH.exists():
        print(f"❌ Error: Dataset config not found at: {YAML_PATH}")
        sys.exit(1)

    print(f"\n📂 Dataset YAML : {YAML_PATH}")
    print(f"🧠 Model Arch   : {args.model}")
    print(f"📊 Image Size   : {args.imgsz}x{args.imgsz}")
    print(f"📦 Batch Size   : {args.batch}")
    print(f"🔄 Epochs       : {args.epochs}")

    # Initialize model
    model = YOLO(args.model)

    # Train
    print("\n🚀 Starting YOLO training on RTX 2050...")
    results = model.train(
        data=str(YAML_PATH),
        epochs=args.epochs,
        imgsz=args.imgsz,
        batch=args.batch,
        device=device,
        project=args.project,
        name=args.name,
        workers=args.workers,
        amp=True,
        exist_ok=True,
        plots=True,
        save=True
    )

    # Locate best.pt
    run_dir = Path(args.project) / args.name
    best_pt = run_dir / "weights" / "best.pt"

    if best_pt.exists():
        DEPLOY_TARGET.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(best_pt, DEPLOY_TARGET)
        print("\n" + "=" * 70)
        print("🏆 STEP 6 YOLO TRAINING COMPLETE")
        print("=" * 70)
        print(f"Best Weights Saved: {best_pt}")
        print(f"📦 Auto-Exported to: {DEPLOY_TARGET.resolve()}")
        print("=" * 70)
    else:
        print(f"⚠️ Training completed, check weights at: {run_dir}")


def main():
    parser = argparse.ArgumentParser(description="Step 6: Multi-Crop YOLO Lesion Detector Training")
    parser.add_argument("--model", default="yolo11n.yaml", help="Base model architecture or weights (yolo11n.yaml or yolov8n.yaml)")
    parser.add_argument("--epochs", type=int, default=10, help="Number of training epochs")
    parser.add_argument("--imgsz", type=int, default=512, help="Input image size (512 is fast & fits 4GB VRAM)")
    parser.add_argument("--batch", type=int, default=16, help="Batch size for 4GB VRAM")
    parser.add_argument("--project", default=DEFAULT_PROJECT, help="Output project folder")
    parser.add_argument("--name", default=DEFAULT_NAME, help="Run name")
    parser.add_argument("--workers", type=int, default=2, help="DataLoader workers")
    args = parser.parse_args()

    train_yolo(args)


if __name__ == "__main__":
    main()
