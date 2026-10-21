# Phase 0 Root Cause Summary: Diagnostic & Architectural Audit

**Project**: Smart Agriculture AI Assistant  
**Branch**: `accuracy-ai-upgrade`  
**Date**: October 21, 2026  

---

### 1. Deployed CNN Scope & Unseen Crop Failure (Item 2.a)
- **Deployed Scope**: `backend/models/cnn/class_to_idx.json` contains only **15 classes** across **3 crops** (Tomato, Potato, Bell Pepper).
- **Behavior on Unseen Crops**: Closed-set Softmax has no rejection class. When tested on an untrained crop (e.g., Rice / Sugarcane leaf), the model forced a prediction of `Tomato_Late_blight` with **62.1% confidence**.

### 2. Complete Absence of Crop Identification (Item 2.b)
- **Architecture Flaw**: In `cnn_classifier.py`, crop names are derived by string-splitting the predicted disease label (`full_label.split("___")[0]`).
- **Impact**: The model assumes every uploaded photo is Tomato, Potato, or Pepper. It cannot recognize Cotton, Soybean, Sugarcane, Onion, or Wheat.

### 3. Field Photo Degradation & Zero Non-Plant Rejection (Item 2.c)
- **Field Benchmark (22 In-The-Wild Classes from PlantDoc)**: Model accuracy dropped to **13.6%** (3/22 correct). Mean confidence was only 47.3%.
- **Negative Sample Test (10 Non-Plant Images: Brick, Denim, Paper, Skin, Wood, Metal)**: OOD rejection rate was **0.0%**. Every non-plant input was forced into `Tomato_Late_blight` with up to **62.4% confidence**.

### 4. Severe Data Leakage in Dataset Splits (Item 2.d)
- **Laboratory Split Flaw**: `split_dataset.py` used per-image `random.shuffle()`. Multiple photos of the same physical leaf blade were partitioned across both `train/` and `val/`.
- **Pre-Augmentation on Disk**: `train_step2_augmented.py` consumed pre-augmented datasets (`New Plant Diseases Dataset(Augmented)`) where flipped and rotated copies existed in both training and validation sets, creating an artificial "99.93%" score that collapses in the field.

### 5. Hardcoded Management Option IDs Bug (Item 2.e)
- **Mechanism**: In `diagnosis_service.py`, `option_ids` defaults to `[1, 2, 3]`. Because the database was seeded with only Tomato Early Blight, database lookups for any other crop returned `None`.
- **Result**: Every diagnosis across the entire platform returned identical management option IDs (`1, 2, 3`).

### 6. YOLO Severity Detector Mismatch & Heuristics (Item 2.f)
- **Crop Disconnect**: The deployed YOLO detector (`models/yolo/yolo_severity_detector.pt`) was trained on **Banana, Cauliflower, Chilli, Groundnut, and Radish**—crops not supported by the CNN. Tomato and Potato are absent from YOLO.
- **Uncalibrated Severity**: Severity percentage was estimated by summing rectangular bounding box areas and multiplying by an arbitrary factor of `2.5`, enclosing healthy leaf tissue and overestimating severity.

### 7. Weather Disconnection from Agronomy (Item 2.g)
- **Flaw**: `RecommendationService.get_recommendations()` accepts zero weather parameters.
- **Impact**: Satellite and forecast weather was displayed on a standalone risk gauge but never influenced treatment urgency, rain wash-off risk, or spray feasibility windows.

### 8. Chatbot Retrieval & Shallow Answers (Item 2.h)
- **Flaw**: `gemini_service.py` hardcoded a static list of 3 PDF names without vector embedding search, semantic chunking, or page citations.
- **Impact**: The LLM had no access to regional university packages of practices (MPKV, VNMKV, PDKV) or CIB&RC label databases, producing generic textbook answers.

### 9. Audio & Voice Agent Failure Modes (Item 2.i)
- **Browser & Protocol Barrier**: Relied on `window.SpeechRecognition`, which is unsupported on Firefox/Safari and blocked by Chrome on non-HTTPS origins.
- **Missing Marathi TTS**: Windows OS lacks native `mr-IN` speech synthesis voices, causing silence or phonetic corruption.
- **Bypassed Backend STT**: The frontend never streamed recorded audio blobs to Groq Whisper (`whisper-large-v3`).

---

### Required Approval
Per instructions, **Phase 0 is complete**. Please review and provide approval to proceed to **Phase 1 (Recognition Accuracy: Taxonomy, Multi-Stage Pipeline, and Dataset Registry)**.
