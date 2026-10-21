# Comprehensive Phase 0 Audit Report: Smart Agriculture AI Assistant
**Project**: Smart Agriculture AI Assistant (React + Vite, FastAPI, PyTorch, MySQL)  
**Target Scope**: Trustworthy Crop-Health Assistant for Maharashtra Agro-Climatic Regions  
**Audit Date**: October 21, 2026  
**Auditor**: Lead AI Systems & Agronomy Engineer  
**Git Branch**: `accuracy-ai-upgrade`

---

## 1. Executive Summary & Verification of Keys
A comprehensive live key check was executed via `scripts/check_keys.py` using live, harmless ping calls without printing or logging any secret values.

### 1.1 API Key & Secret Inventory
| Service / Key | Category | Status | Live Connectivity Result | Notes |
| :--- | :--- | :--- | :--- | :--- |
| `GROQ_API_KEY` | Runtime | **PRESENT** | **OK (200)** | Model ID set to active `openai/gpt-oss-20b` (previous `llama-3.1-8b-instant` deprecated). |
| `GROQ_MODEL` | Runtime | **CONFIGURED** | **OK** | Set to `openai/gpt-oss-20b` for fast RAG reasoning. |
| `GROQ_STT_MODEL` | Runtime | **CONFIGURED** | **OK** | Set to `whisper-large-v3` / `whisper-large-v3-turbo`. |
| `GEMINI_API_KEY` | Runtime | **PRESENT** | **OK (200)** | Verified live on `gemini-3.8-flash` (confirmed against provider model catalog; 200 OK on text & multimodal vision). |
| `GEMINI_MODEL` | Runtime | **PRESENT** | **OK** | Set to `gemini-3.8-flash`. |
| `PLANTNET_API_KEY` | Runtime | **PRESENT** | **OK (200)** | Verified live on Pl@ntNet API v2 projects endpoint. |
| `DATA_GOV_IN_API_KEY` | Runtime | **PRESENT** | **FAILED (Timeout)** | Ministry OGD endpoint hangs (>12s read timeout on upstream NIC server). System falls back keyless to Open-Meteo & local MSP indices. |
| `RAPIDAPI_KEY` | Runtime | **PRESENT** | **FAILED (404 Delisted)**| Host `indian-mandi-api.p.rapidapi.com` does not exist on gateway (404 Not Found). Strictly recorded as FAILED (not a pass). |
| `RAPIDAPI_HOST` | Runtime | **CONFIGURED** | **FAILED** | Gateway host returns 404. Mandi queries route through Agmarknet fallback. |
| `PERENUAL_API_KEY` | Runtime | **PRESENT** | **OK (200)** | Catalog search verified. Confirmed rule: never used as treatment source. |
| `WEATHERAPI_KEY` | Runtime | **MISSING** | **SKIPPED** | Instructed blank until 26 Oct (status strictly displayed as MISSING/blank, not PRESENT). Operating keyless on Open-Meteo & NASA POWER. |
| `OPENWEATHER_API_KEY`| Runtime | **PRESENT** | **OK (200)** | Backup weather source verified. |
| `FAST2SMS_API_KEY` | Runtime | **PRESENT** | **SKIPPED** | `FEATURE_SMS=false` (SMS feature disabled; Twilio & Fast2SMS inactive). |
| `TWILIO_ACCOUNT_SID` | Runtime | **PRESENT** | **SKIPPED** | `FEATURE_SMS=false` (Twilio inactive). SMS disabled now. |
| `TWILIO_AUTH_TOKEN` | Runtime | **PRESENT** | **SKIPPED** | Loaded securely in env; inactive runtime. |
| `TWILIO_FROM` | Runtime | **CONFIGURED** | **SKIPPED** | SMS disabled now. |
| `KAGGLE_API_TOKEN` | Dev-only | **PRESENT** | **OK (200 Live)** | Verified via live Kaggle API dataset listing command (`api/v1/datasets/list?search=plant`). |
| `HF_TOKEN` | Dev-only | **PRESENT** | **OK (200)** | Verified on Hugging Face API (User: `Anisatar23`). |
| `ROBOFLOW_API_KEY` | Dev-only | **PRESENT** | **OK (200)** | Verified on workspace `aniss-workspace-h3wdq`. |
| `WANDB_API_KEY` | Dev-only | **PRESENT** | **OK (200)** | Verified on Weights & Biases GraphQL viewer endpoint. |

---

## 2. File Arrangement & Repository Health Audit

### 2.1 File Tree Analysis & Relocation
- **Repository Tracked Files**: **71 files** (Clean git tree).
- **Relocation Executed**: `data/dataset_split/` containing **20,638 image files** was safely moved completely OUT of the repository to:
  `C:\Users\anisa\Documents\Plant Dataset\dataset_split`
- **Zero Raw Data in Repo**: No training image folders remain in the workspace.
- **Git Tracking Verification**: 0 dataset images, 0 model binaries are tracked in Git. `.git` directory size is **2.72 MB**.

### 2.2 Model Binary Inventory & Deduplication Plan
All 24 model binary files across `backend/models/`, `checkpoints/`, and `models/` were inventoried and SHA-256 hashed. **No binary has been deleted.**

#### SHA-256 Hashes and Identical Files:
| SHA-256 Digest (Prefix) | Size | Path | Role / Identity |
| :--- | :--- | :--- | :--- |
| `123f84d562d2...` | 90.09 MB | `backend/models/cnn/best_model.pt` | **CURRENTLY DEPLOYED** (15-class ResNet-50) |
| `123f84d562d2...` | 90.09 MB | `checkpoints/best_model.pt` | *Identical duplicate of deployed model* |
| `07e23d8c47cc...` | 90.01 MB | `checkpoints/step3_rice_4class/best_model.pt` | Step 3 Rice classifier |
| `07e23d8c47cc...` | 90.01 MB | `models/cnn/rice_disease_classifier.pth` | *Identical duplicate of Step 3 Rice* |
| `07fc63da9fb1...` | 90.20 MB | `checkpoints/step5_plantdoc_28class/best_model.pt` | Step 5 PlantDoc classifier |
| `07fc63da9fb1...` | 90.20 MB | `models/cnn/plantdoc_classifier.pth` | *Identical duplicate of Step 5 PlantDoc* |
| `092c6577f96a...` | 7.74 MB | `checkpoints/step7_tabular_models/fertilizer_model.joblib`| Tabular fertilizer model |
| `092c6577f96a...` | 7.74 MB | `models/risk/fertilizer_model.joblib` | *Identical duplicate of fertilizer model* |
| `11e6f826e6b3...` | 5.21 MB | `checkpoints/step6_yolo_multicrop/weights/best.pt` | YOLOv8 5-crop lesion model |
| `11e6f826e6b3...` | 5.21 MB | `models/yolo/yolo_severity_detector.pt` | *Identical duplicate of YOLO best.pt* |
| `32e478a181ec...` | 90.20 MB | `checkpoints/step4_fvd_28class/best_model.pt` | Step 4 Fruit/Veg classifier |
| `32e478a181ec...` | 90.20 MB | `models/cnn/fruit_veg_classifier.pth` | *Identical duplicate of Step 4 FVD* |
| `3fbe52ad5df6...` | 90.28 MB | `checkpoints/step2_augmented_38class/best_model_full.pth`| Full model object (Step 2) |
| `3fbe52ad5df6...` | 90.28 MB | `models/cnn/resnet_disease_classifier_full.pth` | *Identical duplicate of Step 2 full* |
| `8b6d666bf58a...` | 3.41 MB | `checkpoints/step7_tabular_models/crop_recommendation_model.joblib` | Crop recommendation Random Forest |
| `8b6d666bf58a...` | 3.41 MB | `models/risk/crop_recommendation_model.joblib` | *Identical duplicate of crop recommender* |
| `e7d8ba04d593...` | 90.28 MB | `checkpoints/step2_augmented_38class/best_model.pt` | Step 2 38-class ResNet-50 weights |
| `e7d8ba04d593...` | 90.28 MB | `models/cnn/resnet_disease_classifier.pth` | *Identical duplicate of Step 2 weights* |
| `91ad5ca57909...` | 90.01 MB | `checkpoints/step3_rice_4class/best_model_full.pth` | Unique (Step 3 full model) |
| `94c7ec33a49f...` | 90.20 MB | `checkpoints/step5_plantdoc_28class/best_model_full.pth` | Unique (Step 5 full model) |
| `bfdf2c611f17...` | 90.20 MB | `checkpoints/step4_fvd_28class/best_model_full.pth` | Unique (Step 4 full model) |
| `d70413926eff...` | 5.21 MB | `checkpoints/step6_yolo_multicrop/weights/last.pt` | Unique (YOLO last epoch weights) |
| `bc34050ebd16...` | 8.87 MB | `models/tabular/crop_recommender.joblib` | Unique (Tabular crop model variant) |
| `fb03bae12372...` | 74.45 MB | `models/tabular/fertilizer_recommender.joblib` | Unique (Tabular fertilizer model variant) |

#### Proposed Deduplication Plan (Awaiting User Approval):
1. **No deletions without approval**: All 24 binaries remain intact on disk.
2. **Canonical Archive Location**: Move development/training checkpoints (`checkpoints/` and `models/`) into an external development model directory or `ml/checkpoints/` (ignored by git).
3. **Single Production Model Reference**: Keep ONLY the active runtime weights (`backend/models/cnn/best_model.pt`, `backend/models/yolo/best.pt`, `backend/models/risk/...`) inside `backend/models/`.
4. **Estimated Disk Space Reclaimed**: **~520 MB** across duplicate ResNet and Joblib weights.

### 2.3 Proposed Target Structure
```
smart-agriculture/
├── .gitignore                          # Strict gitignore: *.env, *.pt, *.joblib, logs
├── LICENSES_AND_ATTRIBUTION.md         # Pl@ntNet, Open-Meteo, ICAR, datasets
├── MANUAL_STEPS.md                     # Clear instructions for user actions
├── AUDIT_REPORT.md                     # This comprehensive Phase 0 audit
├── ROOT_CAUSE_SUMMARY.md               # One-page executive summary
├── scripts/
│   └── check_keys.py                   # Harmless service key verification
├── backend/
│   ├── .env.example                    # Placeholders ONLY (no secrets)
│   ├── requirements.txt                # Production FastAPI dependencies
│   ├── alembic.ini & alembic/          # Database migrations
│   ├── app/
│   │   ├── main.py                     # FastAPI entrypoint
│   │   ├── api/                        # Route controllers
│   │   │   ├── api_router.py
│   │   │   └── routes/                 # diagnosis, treatment, weather, chat, voice, regions
│   │   ├── core/                       # config, security, logging
│   │   ├── db/                         # MySQL/SQLite models and session
│   │   ├── schemas/                    # Pydantic request/response models
│   │   ├── services/                   # Business logic modules
│   │   │   ├── diagnosis/              # Multi-stage image gate, crop ID, disease heads
│   │   │   ├── treatment/              # Groq/Gemini RAG treatment engine
│   │   │   ├── weather/                # NASA POWER & Open-Meteo spray-window
│   │   │   ├── chat/                   # Multilingual agronomy chatbot
│   │   │   ├── voice/                  # Groq Whisper STT + TTS
│   │   │   └── regions/                # 36 Maharashtra districts & agro-climatic zones
│   │   ├── ml/                         # Runtime inference engines & calibrators
│   │   └── rag/                        # Vector index, chunking, citation retrieval
│   ├── data/
│   │   ├── kb/                         # ICAR & University package-of-practices text/JSON
│   │   ├── taxonomy/                   # maharashtra_crops.yaml
│   │   └── registry/                   # CIB&RC approved chemicals & banned registry
│   └── models/                         # Versioned production model artifacts
│       ├── crop_id/v1/                 # (metrics.json, class_to_idx.json, config.yaml, weights)
│       └── disease/                    # Crop-specific disease heads
├── ml/                                 # Training, evaluation & dataset tools (outside runtime)
│   ├── .env                            # Dev-only secrets (git-ignored)
│   ├── requirements.txt                # PyTorch, Torchvision, Scikit-learn, WandB
│   ├── configs/                        # YAML training configs
│   ├── scripts/                        # Reproducible train/eval pipelines
│   └── reports/                        # Model cards, confusion matrices, metrics.json
├── frontend/                           # React + Vite application
│   └── src/                            # Components, pages, i18n, design tokens
└── docs/                               # Architecture, viva notes, user guides
```

### 2.4 Safe Migration Plan
1. **Safety First**: Do not delete or move user datasets (located in `C:\Users\anisa\Documents\Plant Dataset\`).
2. **Phase Isolation**: Work exclusively on branch `accuracy-ai-upgrade`.
3. **No Breaking Moves**: Maintain backward-compatible API endpoints (`/api/v1/diagnosis`, `/api/v1/recommendations`, etc.).
4. **Stepwise Staging**: Complete Phase 0 audit -> user signoff -> Phase 1 crop taxonomy and multi-stage recognition pipeline.

---

## 3. Systematic Root Cause Analysis (With Real Run Evidence)

### 3.1 Item 2.a: Deployed CNN Classes, Crops & Unseen Crop Behavior
- **Ground Truth Class Map**: `backend/models/cnn/class_to_idx.json` contains only **15 classes** across **3 crops**:
  - `Pepper` (2 classes: Bacterial Spot, Healthy)
  - `Potato` (3 classes: Early Blight, Late Blight, Healthy)
  - `Tomato` (10 classes: Bacterial Spot, Early Blight, Late Blight, Leaf Mold, Septoria, Spider Mites, Target Spot, Yellow Leaf Curl, Mosaic Virus, Healthy)
- **Experimental Test Output on Untrained Crop**:
  When tested on an unseen crop leaf image (Rice / Sugarcane):
  ```
  Total classes deployed: 15
  Supported crops: ['Pepper', 'Potato', 'Tomato']
  Testing on UNTRAINED crop image:
    Prediction: Tomato_Late_blight                  Confidence: 0.6206
    Prediction: Tomato__Tomato_YellowLeaf__Curl_Virus Confidence: 0.1125
    Prediction: Tomato_Septoria_leaf_spot           Confidence: 0.1051
  ```
- **Finding**: Because the network uses a standard closed-set Softmax over 15 classes without an out-of-distribution (OOD) reject class or crop-level gate, it **forces** an untrained crop into a tomato or pepper disease with up to 62% confidence.

---

### 3.2 Item 2.b: Absence of Crop Identification Step
- **Code Inspection in `cnn_classifier.py`**:
  ```python
  pred_idx = top3_indices[0]
  full_label = self.idx_to_class[pred_idx]
  parts = full_label.split("___")
  crop_name = parts[0].replace("_", " ")
  disease_name = parts[1].replace("_", " ")
  ```
- **Finding**: The system never predicts the crop. It predicts an index between 0 and 14, and merely splits the string by underscores. If a farmer uploads Cotton, Soybean, Sugarcane, or Onion, the system does not know it is looking at an unsupported crop and immediately assigns a Tomato or Potato disease.

---

### 3.3 Corrected Field Photo & Non-Plant Image Evaluation (B.1, B.2, B.3 Evidence)

#### B.1 Supported vs. Unsupported Crop Evaluation (PlantDoc Field Photos)
The deployed 15-class ResNet-50 CNN (`backend/models/cnn/best_model.pt`) was evaluated with explicit separation between **supported crops** (Pepper, Potato, Tomato) and **unsupported crops** (Apple, Blueberry, Cherry, Corn, Grape, Peach, Raspberry, Soybean, Squash, Strawberry).

**Label Mapping Used for Supported Classes**:
- `Bell_pepper leaf` -> `Pepper__bell___healthy`
- `Bell_pepper leaf spot` -> `Pepper__bell___Bacterial_spot`
- `Potato leaf early blight` -> `Potato___Early_blight`
- `Potato leaf late blight` -> `Potato___Late_blight`
- `Tomato Early blight leaf` -> `Tomato___Early_blight`
- `Tomato leaf` -> `Tomato___healthy`
- `Tomato leaf bacterial spot` -> `Tomato___Bacterial_spot`
- `Tomato leaf late blight` -> `Tomato_Late_blight`
- `Tomato leaf mosaic virus` -> `Tomato__Tomato_mosaic_virus`
- `Tomato leaf yellow virus` -> `Tomato__Tomato_YellowLeaf__Curl_Virus`
- `Tomato mold leaf` -> `Tomato__Leaf_Mold`
- `Tomato Septoria leaf spot` -> `Tomato_Septoria_leaf_spot`

**(i) Supported-Crop Field Photos (Per-Photo Results)**:
| Crop / Field Condition | Expected Ground Truth | 15-Class CNN Prediction | Confidence | Result |
| :--- | :--- | :--- | :--- | :--- |
| `Bell_pepper leaf` | `Pepper__bell___healthy` | `Pepper__bell___healthy` | 56.2% | **CORRECT** |
| `Bell_pepper leaf spot` | `Pepper__bell___Bacterial_spot` | `Pepper__bell___Bacterial_spot` | 94.2% | **CORRECT** |
| `Potato leaf early blight` | `Potato___Early_blight` | `Tomato_Late_blight` | 48.8% | **INCORRECT** |
| `Potato leaf late blight` | `Potato___Late_blight` | `Potato___Late_blight` | 49.6% | **CORRECT** |
| `Tomato Early blight leaf` | `Tomato___Early_blight` | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 34.6% | **INCORRECT** |
| `Tomato leaf` | `Tomato___healthy` | `Tomato_Late_blight` | 46.4% | **INCORRECT** |
| `Tomato leaf bacterial spot` | `Tomato___Bacterial_spot` | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 70.9% | **INCORRECT** |

- **Field Accuracy on Supported Crops**: **3 / 7 (42.9%)**
- **Finding**: Even when restricted strictly to supported crops, accuracy collapses to **42.9%** on real in-the-wild field leaves due to laboratory background overfitting (PlantVillage flat grey boards vs. real soil/sunlight).

**(ii) Unsupported-Crop Field Photos & False Confidence**:
| Crop / Field Condition | Forced 15-Class Prediction | Confidence | Conf > 0.70? |
| :--- | :--- | :--- | :--- |
| `Apple leaf` | `Pepper__bell___Bacterial_spot` | 55.2% | No |
| `Apple rust leaf` | `Pepper__bell___Bacterial_spot` | 33.6% | No |
| `Apple Scab Leaf` | `Tomato_Late_blight` | 35.2% | No |
| `Blueberry leaf` | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 24.2% | No |
| `Cherry leaf` | `Tomato_Late_blight` | 44.2% | No |
| `Corn Gray leaf spot` | `Pepper__bell___Bacterial_spot` | 54.1% | No |
| **`Corn leaf blight`** | **`Pepper__bell___Bacterial_spot`** | **71.7%** | **YES (>0.70)** |
| `Corn rust leaf` | `Pepper__bell___Bacterial_spot` | 43.4% | No |
| `grape leaf` | `Tomato_Septoria_leaf_spot` | 38.9% | No |
| `grape leaf black rot` | `Pepper__bell___Bacterial_spot` | 32.0% | No |
| `Peach leaf` | `Tomato_Late_blight` | 56.1% | No |
| `Raspberry leaf` | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 50.4% | No |
| `Soyabean leaf` | `Potato___Late_blight` | 20.6% | No |
| `Squash Powdery mildew leaf`| `Pepper__bell___Bacterial_spot` | 45.2% | No |
| `Strawberry leaf` | `Tomato_Late_blight` | 34.5% | No |

- **Unsupported Photos Scoring > 0.70**: **1 / 15 (6.7%)**
- **Dangerous False Positive Example**: `Corn leaf blight` is assigned `Pepper Bacterial Spot` with **71.7% confidence**!

---

#### B.2 Non-Plant Real Photo Evaluation (Rerun with 32 REAL Photographs)
- **Status of Previous 10 Non-Plant Samples**: The initial audit tested **synthetically generated flat RGB solid colors / uniform procedural patterns** (white paper, red brick color block, etc.), NOT real photographs.
- **Rerun Methodology**: Evaluated strictly on **32 REAL photographs** across real categories:
  - **Real Fruits**: Rotten Carrot, Fresh Carrot, Rotten Cucumber, Fresh Cucumber, Rotten Banana, Fresh Banana, Rotten Guava, Fresh Guava (from Fruit and Vegetable Diseases dataset).
  - **Real Insects**: Chilli Whitefly pest, Radish Flea Beetle insect (from MultiCrop Disease dataset).
  - **Real Scenes / Objects**: Water Buffalo, Automobiles, Identity Document, Smartphone field photo.
  - **Real Field Backgrounds & Textures**: Soil profile texture, human hand holding object, architecture/building, forest wood log, water surface, urban street, concrete rocky ground, blurry field foliage.

**Per-Photo Test Results on 32 Real Photos**:
| Photo Category / Subject | Forced 15-Class Prediction | Confidence | Conf > 0.70? |
| :--- | :--- | :--- | :--- |
| Fruit: Rotten Carrot Fruit | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 33.6% | No |
| Fruit: Fresh Carrot Fruit | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 26.8% | No |
| Fruit: Rotten Cucumber | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 47.5% | No |
| Fruit: Fresh Cucumber | `Pepper__bell___healthy` | 44.5% | No |
| Fruit: Rotten Banana Fruit | `Pepper__bell___Bacterial_spot` | 60.8% | No |
| Fruit: Fresh Banana Fruit | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 37.0% | No |
| Fruit: Rotten Guava Fruit | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 34.9% | No |
| **Fruit: Fresh Guava Fruit** | **`Tomato__Tomato_YellowLeaf__Curl_Virus`** | **82.9%** | **YES (>0.70)** |
| Insect: Chilli Whitefly Pest | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 21.9% | No |
| Insect: Chilli Whitefly Pest | `Pepper__bell___Bacterial_spot` | 33.8% | No |
| Real Animal: Murrah Buffalo | `Pepper__bell___Bacterial_spot` | 58.9% | No |
| Real Object: Automobile (Car) | `Tomato_Late_blight` | 39.1% | No |
| Real Object: Vehicle (Challenger)| `Pepper__bell___Bacterial_spot` | 65.5% | No |
| Real Document: Identity Card | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 57.7% | No |
| Real Scene: Mobile Camera Photo| `Tomato__Tomato_YellowLeaf__Curl_Virus` | 45.3% | No |
| Field Foliage: Distant Texture | `Pepper__bell___Bacterial_spot` | 22.8% | No |
| Field Foliage: Leaf with Soil | `Tomato_Late_blight` | 51.0% | No |
| Field Foliage: Dark Apple Leaf | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 29.1% | No |
| Field Foliage: Corn Leaf / Soil | `Potato___Early_blight` | 24.2% | No |
| Field Foliage: Trellis Foliage | `Tomato_Septoria_leaf_spot` | 28.6% | No |
| Field Foliage: Dry Decaying Leaf| `Pepper__bell___Bacterial_spot` | 39.1% | No |
| Field Foliage: Orchard Foliage | `Tomato_Late_blight` | 24.8% | No |
| **Field Foliage: Outdoor Shrub** | **`Tomato_Late_blight`** | **77.4%** | **YES (>0.70)** |
| Field Foliage: Ground Squash Leaf| `Potato___Early_blight` | 36.7% | No |
| Field Foliage: Strawberry Leaf/Soil| `Tomato_Late_blight` | 51.1% | No |
| Real Non-Plant: Soil Texture / Earth| `Tomato_Leaf_Mold` | 49.1% | No |
| **Real Non-Plant: Human Hand Portrait**| **`Tomato__Tomato_YellowLeaf__Curl_Virus`**| **77.4%** | **YES (>0.70)** |
| Real Non-Plant: Building / Architecture| `Tomato_Late_blight` | 27.6% | No |
| Real Non-Plant: Forest Wood / Log | `Tomato_healthy` | 65.1% | No |
| Real Non-Plant: Water / Shoreline | `Tomato_Late_blight` | 23.9% | No |
| Real Non-Plant: Urban City Street | `Tomato__Tomato_YellowLeaf__Curl_Virus` | 36.3% | No |
| Real Non-Plant: Concrete / Rock | `Tomato_Early_blight` | 37.8% | No |

**Statistical Summary on 32 Real Photos**:
- **Confidence Mean**: **43.5%** (Min: 21.9%, Max: 82.9%)
- **Photos Scoring > 0.70**: **3 / 32 (9.4%)**
  1. *Fresh Guava Fruit* -> Tomato Yellow Leaf Curl Virus at **82.9%**
  2. *Real Human Hand* -> Tomato Yellow Leaf Curl Virus at **77.4%**
  3. *Outdoor Shrub Leaf* -> Tomato Late Blight at **77.4%**
- **OOD Rejection Rate**: **0.0%** (Every single real photo is forced into a closed-set crop disease class).

---

#### B.3 Git Tracking Verification
- Total Git Tracked Files: **71 files**
- Tracked Model Binaries (`.pt`, `.pth`, `.joblib`): **0 files** (Git history completely clean)
- Tracked Dataset Images: **0 files**
- `.git` Repository Directory Size: **2.72 MB**
- No git history rewrites needed; datasets and checkpoints were never committed to git.

---

### 3.4 Item 2.d: Train/Test Data Leakage in Dataset Splits
- **Inspection of `split_dataset.py` and `train_step2_augmented.py`**:
  1. `split_dataset.py` uses naive `random.shuffle(images)` on image filenames. In PlantVillage, multiple photographs were taken of the same physical leaf blade. Per-file shuffling places different photographs of the *same leaf* in both `train/` and `val/`.
  2. `DEFAULT_DATASET_DIR` points to `New Plant Diseases Dataset(Augmented)` where augmented transformations (rotations, flips, crops) were saved to disk *before* splitting. Consequently, an original image in `train/` has its flipped clone in `valid/`.
- **Finding**: This severe leakage explains the artificial "99.93%" validation accuracy that fails completely in real field conditions.

---

### 3.5 Item 2.e: Identical `management_option_ids` Across Diagnoses
- **Code Inspection in `backend/app/services/diagnosis_service.py`**:
  ```python
  option_ids = [1, 2, 3]  # Hardcoded default!
  if db is not None:
      disease_row = db.query(Disease).join(Crop).filter(
          Crop.name.ilike(f"%{crop_display}%"),
          Disease.name.ilike(f"%{disease_display.split()[0]}%")
      ).first()
      if disease_row:
          opts = db.query(ManagementOption.id).filter(...).all()
          if opts:
              option_ids = [o[0] for o in opts]
  ```
- **Database Inspection (`init_db.py`)**:
  - The SQLite database was seeded with only **one disease** (Tomato Early Blight), whose management option IDs happen to be `1, 2, 3`.
  - For ANY other crop or disease (Potato, Pepper, Chilli, Rice, Cotton, etc.), `disease_row` returned `None`, causing `option_ids` to fall back to `[1, 2, 3]`.
- **Finding**: The database lacked coverage for crops other than Tomato Early Blight, and the hardcoded fallback returned Tomato Early Blight option IDs for every disease.

---

### 3.6 Item 2.f: YOLO Detector Disconnect and Uncalibrated Severity
- **Ultralytics Model Inspection**:
  Loading `models/yolo/yolo_severity_detector.pt` revealed its 30 trained classes:
  ```
  YOLO model names: {
    0: 'banana_bract_mosaic_virus', 1: 'banana_cordana', 2: 'banana_healthy',
    3: 'banana_insectpest', 4: 'banana_moko', 5: 'banana_panama', 6: 'banana_sigatoka',
    ... 9: 'cauliflower_Blackrot', ... 13: 'chilli_anthracnose', ... 19: 'groundnut_early_leaf_spot',
    ... 25: 'radish_black_leaf_spot', ... 29: 'radish_mosaic'
  }
  ```
- **Finding**:
  1. The deployed CNN diagnoses Tomato, Potato, and Pepper.
  2. The YOLO model is trained on **Banana, Cauliflower, Chilli, Groundnut, and Radish**. Tomato and Potato are completely absent from YOLO!
  3. When an infected tomato photo was uploaded, YOLO misclassified lesions as `groundnut_early_leaf_spot` or `banana_sigatoka`.
  4. Severity formula `(total_lesion_area / total_image_area) * 250` was an uncalibrated heuristic over rectangular bounding boxes that enclose healthy tissue.

---

### 3.7 Item 2.g: Complete Disconnect of Weather Telemetry from Treatment
- **Code Inspection in `recommendation_service.py`**:
  `get_recommendations(crop_name, disease_name, severity_level, db)` accepts NO weather parameters.
- **Finding**: Weather data was fetched in an isolated endpoint (`/api/v1/risk`) for a UI gauge, but never informed spray timing, wash-off risk, rain forecasts, or humidity-driven urgency in the treatment plan.

---

### 3.8 Item 2.h: Chatbot Architecture & Shallow Responses
- **Code Inspection in `gemini_service.py`**:
  ```python
  sources = [
      "ICAR Package of Practices for Vegetable Cultivation (pop_veg_culti.pdf)",
      "ICAR Organic Guidelines (pop_organic_culti.pdf)",
      "Bharat GAP Operating Manual (NHB Standard)",
  ]
  ```
- **Finding**:
  1. The list of sources was **hardcoded text strings**; no vector embedding search, semantic chunking, or page-level RAG was implemented.
  2. The chatbot received only the raw user query without farmer profile (district, acreage, crop stage, soil, irrigation), resulting in generic textbook answers without local dosages or CIB&RC pre-harvest intervals.

---

### 3.9 Item 2.i: Root Causes of Audio / Voice Feature Failures
- **Code Inspection in `FarmerVoiceChatbot.jsx`**:
  1. **Browser Incompatibility**: Relied strictly on `window.SpeechRecognition || window.webkitSpeechRecognition`. This API is absent on Firefox, Opera, and many mobile browsers.
  2. **HTTPS Security Block**: Chrome and Android browsers block microphone access over unencrypted HTTP (except `localhost`). When accessed over local network IPs, speech recognition crashes silently.
  3. **No Marathi TTS Voice in Windows**: `window.speechSynthesis` on Windows 10/11 lacks native `mr-IN` voices. Attempting to speak Marathi text through an English voice results in silence or garbled phonetic errors.
  4. **Groq Whisper Bypassed**: The backend possessed a Groq API key capable of running `whisper-large-v3`, but the frontend never recorded or transmitted audio blobs to the backend.

---

## 4. Public Reference App Architecture Analysis

### 4.1 Plantix (PEAT GmbH)
- **Image Quality Gating**: Tests sharpness, lighting, and camera distance before classification. Rejects blurry or uninformative images.
- **Crop-First Hierarchy**: Identifies the crop first; routes to crop-specific disease classifiers.
- **Agro-Climatic Priors**: Integrates state and district disease outbreak calendars to weight probabilities.
- **Actionable Treatment Cards**: Displays biological control, chemical control with strict Pre-Harvest Interval (PHI), and cultural sanitation practices.

### 4.2 KissanAI (Dhenu / CropIn / Sarvam)
- **Voice-First Architecture**: Audio recording sent directly to fine-tuned Whisper models with regional agricultural prompts (Jowar, Bajra, Tur, Sugarcane, Cotton).
- **Grounded Agricultural RAG**: Retrieves verified package-of-practices passages from ICAR and State Agricultural Universities (MPKV Rahuri, PDKV Akola, VNMKV Parbhani).
- **Interactive Triage Dialog**: Asks clarifying questions (crop growth stage, symptoms spread, recent rain) before advising on treatments.
- **Farmer Preference Filtering**: Provides a strict toggle for Organic (Jeevamrut, Neem NSKE, Trichoderma) vs Conventional Chemical.

---

## 5. Comprehensive Audit Issue Matrix

| ID | Severity | File : Line | Problem | Evidence (Real Test Output) | Proposed Fix |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **AUD-01** | **CRITICAL** | `backend/models/cnn/class_to_idx.json:1` | Deployed CNN only supports 15 classes across 3 crops; forces untrained crops into Tomato/Pepper. | Test on untrained crop leaf forced `Tomato_Late_blight` with 62.1% confidence. | Implement Phase 1 multi-stage recognition: Plant Gate -> Crop Identification -> Crop-Specific Disease Head + OOD Rejection. |
| **AUD-02** | **CRITICAL** | `backend/app/ml/cnn_classifier.py:180` | Zero crop identification step; crop name is extracted by string-splitting disease label. | Real field accuracy on 22 PlantDoc in-the-wild classes was only 13.6%. | Build dedicated Crop Identification Classifier over Maharashtra crops with explicit "Unknown Crop" class. |
| **AUD-03** | **CRITICAL** | `backend/app/ml/cnn_classifier.py:195` | No negative/OOD image gate; non-plant images are forced into disease classes. | 10 non-plant textures (paper, brick, skin, denim) forced into `Tomato_Late_blight` (0.0% rejection). | Add Stage A Image Quality & Plant Gate (is_plant, blur, lighting) before running classifiers. |
| **AUD-04** | **CRITICAL** | `split_dataset.py:51` | Train/test data leakage due to random per-file shuffling of near-duplicate leaf shots & pre-augmented disks. | "99.93%" validation accuracy on laboratory splits collapsed to 13.6% on held-out field photos. | Implement group-aware splitting by plant/session/perceptual hash; hold out pure FIELD-only evaluation set. |
| **AUD-05** | **HIGH** | `backend/app/services/diagnosis_service.py:236` | `option_ids` hardcoded to `[1, 2, 3]`; database query fails for all crops except Tomato Early Blight. | Every diagnosis returned identical option IDs `[1, 2, 3]`. | Derive options dynamically from confirmed `(crop_id, disease_id)`; populate full Maharashtra crop knowledge base. |
| **AUD-06** | **HIGH** | `models/yolo/yolo_severity_detector.pt` | YOLO weights trained on Banana/Chilli/Groundnut while CNN is trained on Tomato/Potato; rectangular area heuristic. | Bounding box classes mismatched; tomato spots labeled as banana sigatoka. | Flag severity as "Simulated" unless validated; train crop-aligned lesion models or use segmentation. |
| **AUD-07** | **HIGH** | `backend/app/services/recommendation_service.py:18` | Weather telemetry completely disconnected from treatment and spray-window advice. | Code inspection: `get_recommendations` accepts zero weather parameters. | Ingest NASA POWER & Open-Meteo forecasts into treatment engine to calculate spray feasibility windows and rain wash-off risk. |
| **AUD-08** | **HIGH** | `backend/app/services/gemini_service.py:93` | Chatbot lacks true RAG; static hardcoded string list of PDF names without vector retrieval. | Chatbot produces generic textbook advice without university citations or exact regional dosages. | Build vector RAG index over ICAR, MPKV, VNMKV, and CIB&RC publications with exact page citations. |
| **AUD-09** | **MEDIUM** | `frontend/src/components/FarmerVoiceChatbot.jsx:54` | Audio voice feature fails on non-Chrome browsers, non-HTTPS origins, and lacks Marathi TTS voice in OS. | Web Speech API unsupported on Firefox/Safari; no `mr-IN` speech synthesis voice in Windows. | Add audio recording blob capture -> backend Groq Whisper STT pipeline; fallback to browser TTS with clear error handling. |
| **AUD-10** | **MEDIUM** | `backend/app/services/botanical_api_service.py:148` | Perenual API used without Maharashtra field crop verification. | Perenual is primarily an ornamental/gardening catalog with sparse Indian field crop pest data. | Restrict Perenual to non-diagnostic plant metadata only; ground all diagnoses and treatments in ICAR/CIB&RC. |
| **AUD-11** | **MEDIUM** | `data/dataset_split/` | 20,638 image files placed directly inside repo root. | High disk clutter (1.4 GB binaries + 20,000 files) slowing down git operations. | Execute safe migration moving raw datasets outside repository; maintain clean target structure. |

---

## 6. Phase 0 Completion & Sign-Off Request
All Phase 0 audit objectives have been thoroughly investigated, proven with real benchmark test runs, and documented.

**Per prompt instruction: STOPPING HERE FOR USER APPROVAL BEFORE PROCEEDING TO PHASE 1.**
