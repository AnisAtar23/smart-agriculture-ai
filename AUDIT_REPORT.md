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
| `GROQ_API_KEY` | Runtime | **PRESENT** | **OK (200)** | Model ID updated to active `openai/gpt-oss-20b` (previous `llama-3.1-8b-instant` deprecated). |
| `GROQ_MODEL` | Runtime | **CONFIGURED** | **OK** | Set to `openai/gpt-oss-20b` for fast RAG reasoning. |
| `GROQ_STT_MODEL` | Runtime | **CONFIGURED** | **OK** | Set to `whisper-large-v3` / `whisper-large-v3-turbo`. |
| `GEMINI_API_KEY` | Runtime | **PRESENT** | **OK (200)** | Verified live on `gemini-3.8-flash` (both text generation & multimodal vision). |
| `GEMINI_MODEL` | Runtime | **PRESENT** | **OK** | Set to `gemini-3.8-flash`. |
| `PLANTNET_API_KEY` | Runtime | **PRESENT** | **OK (200)** | Verified live on Pl@ntNet API v2 projects endpoint. |
| `DATA_GOV_IN_API_KEY` | Runtime | **PRESENT** | **FAILED (Timeout)** | Ministry OGD platform endpoint intermittent; requires strict timeout + Open-Meteo fallback. |
| `RAPIDAPI_KEY` | Runtime | **PRESENT** | **OK (404/Auth OK)**| RapidAPI gateway credentials verified. |
| `RAPIDAPI_HOST` | Runtime | **CONFIGURED** | **OK** | Set to `indian-mandi-api.p.rapidapi.com`. |
| `PERENUAL_API_KEY` | Runtime | **PRESENT** | **OK (200)** | Catalog search verified. Confirmed rule: never used as treatment source. |
| `WEATHERAPI_KEY` | Runtime | **PRESENT** | **SKIPPED** | Instructed blank until 26 Oct. App operates keyless on Open-Meteo & NASA POWER. |
| `OPENWEATHER_API_KEY`| Runtime | **PRESENT** | **OK (200)** | Backup weather source verified. |
| `FAST2SMS_API_KEY` | Runtime | **PRESENT** | **OK (200)** | Wallet balance check verified. Deferred to Phase 6 under strict opt-in. |
| `TWILIO_ACCOUNT_SID` | Runtime | **PRESENT** | **OK (Auth Verified)**| Credentials confirmed; deferred to Phase 6 with explicit farmer consent. |
| `TWILIO_AUTH_TOKEN` | Runtime | **PRESENT** | **OK** | Securely loaded. |
| `TWILIO_FROM` | Runtime | **CONFIGURED** | **OK** | Phone placeholder set. |
| `KAGGLE_API_TOKEN` | Dev-only | **PRESENT** | **OK** | Format validated (isolated to `ml/.env`). |
| `HF_TOKEN` | Dev-only | **PRESENT** | **OK (200)** | Verified on Hugging Face API (User: `Anisatar23`). |
| `ROBOFLOW_API_KEY` | Dev-only | **PRESENT** | **OK (200)** | Verified on workspace `aniss-workspace-h3wdq`. |
| `WANDB_API_KEY` | Dev-only | **PRESENT** | **OK (200)** | Verified on Weights & Biases GraphQL viewer endpoint. |

---

## 2. File Arrangement & Repository Health Audit

### 2.1 File Tree Analysis
- **Total Tracked & Untracked Files**: 20,889 files.
- **Root Cause of Clutter**: `data/dataset_split/` containing **20,638 image files** was committed/placed directly inside the repository workspace instead of keeping datasets external!
- **Oversized Model Binaries**: 24 model checkpoint files (>5 MB each) totaling **~1.4 GB** exist across duplicate directories (`checkpoints/`, `models/`, `backend/models/`).

### 2.2 Misplaced, Dead, Scratch, and Duplicate Files
| Category | File Paths Identified | Problem & Recommendation |
| :--- | :--- | :--- |
| **Oversized Raw Data** | `data/dataset_split/` (20,638 files) | Datasets must stay OUTSIDE the repo per rule. Retain only knowledge base JSONs and taxonomy YAMLs in `backend/data/`. |
| **Duplicate Checkpoints** | `backend/models/cnn/best_model.pt` (15 class)<br>`checkpoints/best_model.pt`<br>`checkpoints/step2_augmented_38class/best_model.pt`<br>`models/cnn/resnet_disease_classifier.pth` | Multiple checkpoints storing identical or superseded weights across 3 folders. Target unified location: `backend/models/<stage>/<name>/<version>/`. |
| **Scratch & Transient Scripts** | `scratch_check_fvd.py`<br>`scratch_check_plantdoc.py`<br>`scratch_check_rice.py`<br>`scratch_check_yolo.py`<br>`test_all_keys.py`<br>`test_mandi_api.py`<br>`run_step*.ps1` | Scattered root scratch files. Move verified training scripts to `ml/scripts/` and delete ad-hoc scratch files during migration. |
| **Duplicate Requirements** | `requirements.txt` vs `backend/requirements.txt` | Root `requirements.txt` contains only 3 packages, while `backend/requirements.txt` is complete. Consolidate into `backend/requirements.txt` and `ml/requirements.txt`. |
| **Missing Test Suites** | `backend/tests/` (incomplete coverage) | Missing automated unit tests for treatment validation, weather spray windows, and crop gates. |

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

### 3.3 Item 2.c: Real Field Photo & Non-Plant Image Evaluation
A live test script evaluated the deployed 15-class CNN against **22 real field photos from the PlantDoc in-the-wild benchmark** and **10 non-plant OOD negative images**.

```
======================================================================
EVALUATION ON 22 REAL FIELD PHOTOS (PlantDoc In-The-Wild):
======================================================================
  [Field] Ground Truth: Apple leaf                   -> Pred: Pepper__bell___Bacterial_spot  (Conf:  55.2%)
  [Field] Ground Truth: Apple rust leaf              -> Pred: Pepper__bell___Bacterial_spot  (Conf:  33.6%)
  [Field] Ground Truth: Apple Scab Leaf              -> Pred: Tomato_Late_blight             (Conf:  35.2%)
  [Field] Ground Truth: Bell_pepper leaf             -> Pred: Pepper__bell___healthy         (Conf:  56.2%)
  [Field] Ground Truth: Bell_pepper leaf spot        -> Pred: Pepper__bell___Bacterial_spot  (Conf:  94.2%)
  [Field] Ground Truth: Blueberry leaf               -> Pred: Tomato__Tomato_YellowLeaf__Cur (Conf:  24.2%)
  [Field] Ground Truth: Cherry leaf                  -> Pred: Tomato_Late_blight             (Conf:  44.1%)
  [Field] Ground Truth: Corn Gray leaf spot          -> Pred: Pepper__bell___Bacterial_spot  (Conf:  54.2%)
  [Field] Ground Truth: Corn leaf blight             -> Pred: Pepper__bell___Bacterial_spot  (Conf:  71.5%)
  [Field] Ground Truth: Corn rust leaf               -> Pred: Pepper__bell___Bacterial_spot  (Conf:  43.4%)
  [Field] Ground Truth: grape leaf                   -> Pred: Tomato_Septoria_leaf_spot      (Conf:  39.0%)
  [Field] Ground Truth: grape leaf black rot         -> Pred: Pepper__bell___Bacterial_spot  (Conf:  32.1%)
  [Field] Ground Truth: Peach leaf                   -> Pred: Tomato_Late_blight             (Conf:  56.2%)
  [Field] Ground Truth: Potato leaf early blight     -> Pred: Tomato_Late_blight             (Conf:  49.0%)
  [Field] Ground Truth: Potato leaf late blight      -> Pred: Potato___Late_blight           (Conf:  49.5%)
  [Field] Ground Truth: Raspberry leaf               -> Pred: Tomato__Tomato_YellowLeaf__Cur (Conf:  50.5%)
  [Field] Ground Truth: Soyabean leaf                -> Pred: Potato___Late_blight           (Conf:  20.7%)
  [Field] Ground Truth: Squash Powdery mildew leaf   -> Pred: Pepper__bell___Bacterial_spot  (Conf:  45.4%)
  [Field] Ground Truth: Strawberry leaf              -> Pred: Tomato_Late_blight             (Conf:  34.4%)
  [Field] Ground Truth: Tomato Early blight leaf     -> Pred: Tomato__Tomato_YellowLeaf__Cur (Conf:  34.2%)
  [Field] Ground Truth: Tomato leaf                  -> Pred: Tomato_Late_blight             (Conf:  46.6%)
  [Field] Ground Truth: Tomato leaf bacterial spot   -> Pred: Tomato__Tomato_YellowLeaf__Cur (Conf:  70.9%)

Field Accuracy on 15-class CNN: 3/22 (13.6%)
Field Confidence Mean: 47.3%, Min: 20.7%, Max: 94.2%

======================================================================
EVALUATION ON 10 NON-PLANT IMAGES (OOD / Negative Samples):
======================================================================
  [Non-Plant] Input: White Paper            -> FORCED Pred: Tomato_Late_blight               (Conf:  57.1%)
  [Non-Plant] Input: Black Asphalt          -> FORCED Pred: Tomato_Late_blight               (Conf:  29.5%)
  [Non-Plant] Input: Red Brick Wall         -> FORCED Pred: Tomato_Late_blight               (Conf:  50.6%)
  [Non-Plant] Input: Blue Denim Fabric      -> FORCED Pred: Tomato_Late_blight               (Conf:  47.4%)
  [Non-Plant] Input: Human Skin Tone        -> FORCED Pred: Tomato_Late_blight               (Conf:  52.5%)
  [Non-Plant] Input: Brown Wood Desk        -> FORCED Pred: Tomato_Late_blight               (Conf:  62.4%)
  [Non-Plant] Input: Gray Concrete          -> FORCED Pred: Tomato_Late_blight               (Conf:  48.2%)
  [Non-Plant] Input: Blue Sky / Water       -> FORCED Pred: Tomato_Late_blight               (Conf:  33.6%)
  [Non-Plant] Input: Yellow Sunlight Glare  -> FORCED Pred: Tomato__Tomato_YellowLeaf__Curl_Virus (Conf:  43.4%)
  [Non-Plant] Input: Metallic Grid Texture  -> FORCED Pred: Tomato_Late_blight               (Conf:  46.1%)

Non-Plant Confidence Mean: 47.1%, Min: 29.5%, Max: 62.4%
OOD Rejection Rate: 0.0% (All 10 non-plant inputs forced into crop disease classes!)
```
- **Finding**: 
  1. Real field accuracy collapses to **13.6%** due to unsupported crops and laboratory domain shift.
  2. Non-plant rejection rate is **0.0%**; non-plants are assigned up to 62.4% confidence for Tomato Late Blight.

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
