# Manual Steps & Operations Guide: Smart Agriculture AI Assistant

This document outlines all mandatory manual setup steps, external dataset configurations, Kaggle API usage, and compute environment setup for training and deploying models.

---

## 1. External Dataset Storage Configuration

Per the repository integrity guidelines, all raw images and dataset directories are stored **outside** the Git repository to keep git operations fast and history clean.

- **Primary Dataset Directory**: `C:\Users\anisa\Documents\Plant Dataset\`
- **Contents**:
  ```
  C:\Users\anisa\Documents\Plant Dataset\
  ├── archive/                       # PlantVillage original unaugmented images
  ├── archive (6)/                   # New Plant Diseases Dataset (Augmented) - Do NOT use for splits
  ├── archive (7)/                   # Rice Leaf Disease Images (4 classes)
  ├── archive (8)/                   # Fruit and Vegetable Diseases Dataset (Produce images)
  ├── Multi-Crop Disease Dataset/    # Roboflow YOLO multicrop images (5 crops)
  ├── PlantDoc-Dataset-master/       # In-the-wild benchmark (TEST-ONLY)
  └── dataset_split/                 # Relocated initial 15-class split
  ```

> [!IMPORTANT]
> Never copy or unpack dataset images inside the Git workspace (`c:\Users\anisa\.gemini\antigravity-ide\scratch\smart-agriculture`). The data path is configured via `DATASET_ROOT` in `ml/.env`.

---

## 2. Kaggle API Token Setup & Dataset Downloads

Your Kaggle authentication is configured in `ml/.env` using your verified token (`KAGGLE_API_TOKEN`).

### 2.1 Verifying Live Kaggle Access
Run the connectivity verification script from the repository root:
```bash
.\.venv\Scripts\python.exe scripts/check_keys.py
```
Expected output:
```
Kaggle API (Dataset Hub Live) : OK (200 Live Listing Verified)
```

### 2.2 Optional Dataset Download Commands (If needed for Sugarcane, Cotton, Soybean)
When adding new regional crop datasets in Phase 1, use the Kaggle CLI with your credentials:
```bash
# Example: Downloading Cotton disease dataset to external directory
cd "C:\Users\anisa\Documents\Plant Dataset"
kaggle datasets download -d janmejaybickoo/cotton-disease-dataset --unzip -p cotton_dataset/
```

---

## 3. Hardware Compute Environments: RTX 2050 vs. Cloud GPU

### 3.1 Local GPU: NVIDIA GeForce RTX 2050 Mobile
- **Compute Architecture**: Ampere (GA107), 2048 CUDA cores
- **VRAM**: **4,096 MB (4 GB) GDDR6**
- **System Memory**: 16 GB RAM
- **Best Use Cases**:
  - Model inference, evaluation scripts, and verification tests.
  - Training lightweight backbones (MobileNetV3-Large, EfficientNet-B0) with Batch Size 16 and Automatic Mixed Precision (`torch.cuda.amp.autocast(dtype=torch.float16)`).
  - Tabular XGBoost / Scikit-Learn training.
- **Constraints**:
  - ResNet-50 training with Batch Size > 32 will trigger **CUDA Out of Memory (OOM)**.
  - Laptop thermal throttling during continuous multi-hour training runs.

### 3.2 Cloud GPU: Google Colab / Kaggle Kernels (Recommended for Heavy Training)
- **Compute Architecture**: NVIDIA Tesla T4 (16 GB VRAM) or P100 (16 GB VRAM)
- **Best Use Cases**:
  - Multi-crop ResNet-50 disease heads (Tomato 10 classes, Potato, Pepper).
  - YOLOv8 multicrop lesion detection training.
  - High-resolution (384x384 or 512x512) fine-tuning.
  - Batch Size 64 or 128 for stable batch normalization statistics.

---

## 4. Perceptual Hash Group-Split Protocol (Zero Data Leakage)

To eliminate data leakage caused by multiple photos of the same physical leaf or identical lab backgrounds:

1. **Step 1: Compute Perceptual Hashes**:
   Each image in `PlantVillage/` is processed with `imagehash.dhash()` (difference hash) and `imagehash.phash()` (DCT perceptual hash).
2. **Step 2: Near-Duplicate Clustering**:
   Images sharing a Hamming distance $\le 4$ are assigned the identical `group_id`.
3. **Step 3: Group Partitioning**:
   Use `sklearn.model_selection.GroupShuffleSplit(n_splits=1, test_size=0.15, random_state=42)` grouped strictly by `group_id`.
   - **Train**: 70% of leaf groups
   - **Val**: 15% of leaf groups
   - **Test**: 15% of leaf groups
4. **Step 4: Zero Augmented Duplicates**:
   All spatial transformations (rotation, color jitter, affine) are applied **dynamically in memory** via PyTorch transforms during training only.

---

## 5. Verification & Health Check Commands

To verify the platform at any time, run:

```powershell
# 1. Verify all API keys and external service connections
.\.venv\Scripts\python.exe scripts/check_keys.py

# 2. Run corrected Phase 0 empirical evaluations (Supported vs Unsupported, 32 Real Photos, Git audit)
.\.venv\Scripts\python.exe scripts/evaluate_phase0_corrections.py

# 3. Run backend unit test suite
.\.venv\Scripts\python.exe -m unittest discover -s backend/tests -p "test_*.py"
```
