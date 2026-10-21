# Phase 1 Recognition Architecture & Execution Plan

**Project**: Smart Agriculture AI Assistant  
**Author**: Lead AI Systems & Agronomy Engineer  
**Status**: Ready for User Signoff (STOP Before Long Training Runs)  
**Target Focus**: Accuracy First, Multi-Stage Classification, Zero Data Leakage  

---

## 1. Multi-Stage Recognition Architecture

To eliminate the fundamental flaws identified in Phase 0 (forcing non-plants into tomato blight, diagnosing unsupported crops, and lack of crop awareness), the recognition engine is redesigned into a 5-stage sequential decision pipeline:

```mermaid
flowchart TD
    A["Farmer Uploads Leaf Photo"] --> B["Stage 0: Botanical Gate / Non-Plant Filter"]
    B -->|"Confidence < 0.70 / Non-Plant"| C["Reject: 'Non-Plant Upload Detected' -> Direct to Expert"]
    B -->|"Valid Plant Foliage"| D["Stage 1: Multi-Crop Identification Backbone"]
    
    D --> E{"Identified Crop"}
    E -->|"Tomato"| F1["Stage 2: Tomato Disease Head (10 Classes)"]
    E -->|"Potato"| F2["Stage 2: Potato Disease Head (3 Classes)"]
    E -->|"Chilli / Pepper"| F3["Stage 2: Pepper Disease Head (2 Classes)"]
    E -->|"Rice"| F4["Stage 2: Rice Disease Head (4 Classes)"]
    E -->|"Sugarcane / Cotton / Soybean"| F5["Stage 2: Regional Crop Head (Phase 1.2)"]
    E -->|"Other Plant / Unsupported"| F6["Safe Fallback: Crop Notice Banner + Expert Referral"]
    
    F1 & F2 & F3 & F4 --> G["Stage 3: Decision Calibration & Temperature Scaling"]
    G --> H{"Calibrated Confidence >= 0.70?"}
    H -->|"Yes"| I["Stage 4: YOLO Lesion Localization (Validated Crops Only)"]
    H -->|"No"| J["Escalate to Specialist: needs_expert=True"]
    
    I --> K["Verified Agronomic Clinical Verdict & Treatment Plan"]
```

### Stage 0: Botanical Gate / Non-Plant Filter
- **Purpose**: Distinguishes authentic foliar plant tissue from non-plant objects (soil, hands, tractors, buildings, animals, documents, skies).
- **Classes**: `Plant Foliage` vs. `Non-Plant / Background`.
- **Training Source**: Negative OOD dataset (32+ real photographs) + Crop foliage.

### Stage 1: Crop Identification Model
- **Purpose**: Predicts the crop species before any disease diagnosis.
- **Classes**: Tomato, Potato, Chilli/Pepper, Rice, Sugarcane, Cotton, Soybean, Onion, Groundnut, Banana, Maize, Grapes, Pomegranate + `Other Plant` + `Not a Plant`.
- **Backbone**: **MobileNetV3-Large** or **EfficientNet-B0** (pretrained on ImageNet). Needs significantly fewer images per crop than disease classification.

### Stage 2: Crop-Specific Disease Classifier Heads
Hierarchical, isolated expert models trained exclusively on single crop distributions:
1. **Tomato Disease Head** (10 classes: Bacterial Spot, Early Blight, Late Blight, Leaf Mold, Septoria, Spider Mites, Target Spot, Yellow Leaf Curl, Mosaic Virus, Healthy).
2. **Potato Disease Head** (3 classes: Early Blight, Late Blight, Healthy).
3. **Pepper / Chilli Disease Head** (2 classes: Bacterial Spot, Healthy).
4. **Rice Disease Head** (4 classes: Bacterial Blight, Blast, Brown Spot, Tungro).
5. **Regional Heads** (Sugarcane, Soybean, Cotton: staged sequentially as verified datasets are integrated).

### Stage 3: YOLO Lesion Detection & True Severity
- **Strict Guardrail**: Active ONLY for validated crops (**Banana, Cauliflower, Chilli, Groundnut, Radish**).
- **Severity Metric**: Actual infected lesion surface area percentage. Multiplication by arbitrary `2.5` removed.
- **Uncalibrated Crops**: Bounding boxes suppressed; severity marked `"Simulated"`.

### Stage 4: Temperature-Scaled Decision Calibration
- Softmax outputs are calibrated via post-hoc temperature scaling ($T > 1.0$) on validation holdouts to eliminate overconfident false positives on out-of-distribution inputs.
- If calibrated confidence $< 0.70$, system flags `needs_expert=True` and provides actionable guidance to consult a local Krishi Vigyan Kendra (KVK) agronomist.

---

## 2. Dataset Registry & Image Counts Summary

All datasets reside externally in `C:\Users\anisa\Documents\Plant Dataset\`:

| Dataset Identifier | Image Count | Classes | Lab / Field | License | Assigned Platform Role |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **PlantVillage (Original)** | 41,276 | 15 classes (3 crops) | Laboratory | CC-BY 4.0 | Stage 2 Training (Group-Split by Perceptual Hash) |
| **PlantDoc In-The-Wild** | 2,573 | 29 classes | **Real Field** | CC-BY 4.0 | **STRICTLY TEST-ONLY** (Zero-shot generalization benchmark) |
| **Multi-Crop Roboflow** | 21,875 | 30 classes (5 crops) | Field/Lab | Roboflow CC-BY | Stage 3 YOLO Lesion Detection (5 crops only) |
| **Rice Leaf Disease** | 5,932 | 4 classes (Rice) | Field | CC0 / Public Domain | Stage 2 Rice Disease Head |
| **Fruit & Veg Diseases (FVD)** | 29,277 | 28 classes (Produce) | Post-Harvest | CC0 / Public Domain | Stage 0/1 Harvest Produce Gate |
| **Real OOD Negative Set** | 32 | Soil, hands, vehicles | Real Photos | CC0 / Public Domain | Stage 0 OOD Rejection Evaluation |
| **Total Images Available** | **100,965+** | - | - | - | - |

---

## 3. Training-Time & Hardware Estimates

### Hardware Comparison: Local RTX 2050 Mobile vs. Cloud GPUs

| Model / Pipeline Component | Architecture | Dataset Size | Local RTX 2050 (4GB VRAM)<br>*(Batch Size 16, AMP FP16)* | Google Colab (Tesla T4 16GB)<br>*(Batch Size 64, AMP FP16)* | Kaggle GPU (T4 / P100 16GB)<br>*(Batch Size 64, AMP FP16)* | Recommended Training Platform |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Stage 1: Crop ID Model** | MobileNetV3-Large | ~25,000 imgs | **~10 - 12 mins** (15 epochs)<br>*Safe for local laptop* | **~3.5 mins** | **~3.0 mins** | **Local RTX 2050 or Colab** |
| **Stage 2: Tomato Head** (10 cls) | ResNet-50 / EfficientNet-B0 | ~14,000 imgs | **~13 - 15 mins** (15 epochs)<br>*Safe with BS=16* | **~4.0 mins** | **~3.5 mins** | **Local RTX 2050 or Colab** |
| **Stage 2: Potato Head** (3 cls) | ResNet-50 / EfficientNet-B0 | ~1,500 imgs | **~1.5 - 2.0 mins** (15 epochs) | **~35 secs** | **~30 secs** | **Local RTX 2050** |
| **Stage 2: Pepper Head** (2 cls) | ResNet-50 / EfficientNet-B0 | ~1,800 imgs | **~2.0 mins** (15 epochs) | **~40 secs** | **~35 secs** | **Local RTX 2050** |
| **Stage 2: Rice Head** (4 cls) | ResNet-50 / EfficientNet-B0 | ~4,200 imgs | **~4.5 - 5.5 mins** (15 epochs) | **~1.5 mins** | **~1.2 mins** | **Local RTX 2050** |
| **Stage 3: YOLOv8n Lesion Det.** | YOLOv8n (640x640) | ~15,000 imgs | **~2.5 - 3.0 HOURS** (50 epochs)<br>*High thermal load / fan noise* | **~40 - 45 mins** | **~35 - 40 mins** | **Google Colab / Kaggle (Recommended)** |

> [!TIP]
> **Recommended Execution Strategy**:
> - Train the lightweight **Stage 1 Crop ID Backbone** and **Stage 2 Disease Heads** locally on your RTX 2050 Mobile. Each run finishes in under 15 minutes without exceeding 4GB VRAM.
> - Reserve YOLO training or 512x512 high-resolution fine-tuning for free Google Colab / Kaggle sessions to avoid laptop thermal wear.

---

## 4. Phase 1 Execution Checklist & Signoff Gate

- [x] **A. Quick Honesty Fixes**:
  - [x] Removed hardcoded 3-PDF list from chatbot (sources default to "No verified sources used").
  - [x] Removed `[1, 2, 3]` fallback; empty DB returns `[]` and "Guidance not available yet - consult an expert."
  - [x] YOLO restricted to validated crops (Banana, Cauliflower, Chilli, Groundnut, Radish). Multiplier `2.5` removed; severity marked "Simulated".
  - [x] Diagnosis page displays notice of supported crops (Pepper, Potato, Tomato).
  - [x] Set `FEATURE_SMS=false` (Twilio inactive).
- [x] **B. Corrected Phase 0 Evidence**:
  - [x] Evaluated 15-class CNN on supported-crop field photos only: **3/7 (42.9%)** with label mapping table and per-photo breakdown.
  - [x] Evaluated unsupported-crop field photos: **1/15 (6.7%)** scored > 0.70 (`Corn leaf blight` at **71.7%**).
  - [x] Tested 32 REAL photographs across soil, hands, insects, fruits, vehicles, buildings, blurry foliage: Mean confidence 43.5%, **3/32 (9.4%)** scored > 0.70, **0.0%** OOD rejection.
  - [x] Audited git tracking: 71 files tracked, 0 model binaries, 0 dataset images, `.git` size is **2.72 MB**.
- [x] **C. Housekeeping**:
  - [x] Relocated `data/dataset_split` (20,638 images) out of repo to `C:\Users\anisa\Documents\Plant Dataset\dataset_split`.
  - [x] Computed SHA-256 for all 24 binaries, identified identical duplicates, identified deployed model (`123f84d5...`), and proposed deduplication plan.
  - [x] Verified RapidAPI (404 host delisted reported as FAILED), Kaggle (200 live listing OK), WeatherAPI (MISSING/blank), data.gov.in (read timeout handled), Gemini (`gemini-3.8-flash` 200 OK).
  - [x] Executed single commit for A, B, and C (`adfcafc`).
- [x] **D. Phase 1 Preparation**:
  - [x] Created `backend/data/taxonomy/maharashtra_crops.yaml` (9 zones, 36 districts, Marathi names, seasons, endemic pathogens).
  - [x] Created `backend/data/registry/dataset_registry.yaml` (image counts per crop, lab vs field, group-split rules).
  - [x] Created `LICENSES_AND_ATTRIBUTION.md`.
  - [x] Created `MANUAL_STEPS.md`.
  - [x] Created training-time estimates (RTX 2050 Mobile vs. Colab vs. Kaggle).
- [ ] **STOP: Awaiting User Approval Before Initiating Any Training Runs.**
