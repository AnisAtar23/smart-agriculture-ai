# Manual Steps & Operational Runbook

**Project**: Smart Agriculture AI Assistant (Maharashtra Agronomy)  
**Branch**: `accuracy-ai-upgrade`  

---

## 1. Environment Setup

Create or update `.env` in the root workspace directory and in `backend/.env`:

```env
# Database Configuration (Falls back to SQLite smart_agriculture_dev.db automatically if MySQL is offline)
DATABASE_URL=sqlite:///./smart_agriculture_dev.db

# Live AI & Cloud API Keys
GROQ_API_KEY=gsk_...
GEMINI_API_KEY=AQ...
WEATHERAPI_KEY=f7e7a30008e542e1ac1115409262810

# Model Configurations
GROQ_CHAT_MODEL=openai/gpt-oss-120b
GROQ_WHISPER_MODEL=whisper-large-v3
USE_MOCK_MODELS=false
```

---

## 2. Dependency Installation

### 2.1 Backend Virtual Environment
```powershell
# Activate existing virtual environment
.\.venv\Scripts\Activate.ps1

# Verify installed packages
pip list | findstr "fastapi torch torchvision requests sqlalchemy"
```

### 2.2 Frontend Node Modules
```powershell
cd frontend
npm install
npm run build
cd ..
```

---

## 3. Launching the Services

### 3.1 Start FastAPI Backend Server
```powershell
# In project root
$env:PYTHONPATH="backend"
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```
API Documentation will be available at: `http://127.0.0.1:8000/docs`

### 3.2 Start Vite Frontend Server
```powershell
cd frontend
npm run dev
```
Client application will open at: `http://localhost:5173`

---

## 4. Running Verification & Evaluation Suites

Each phase includes an automated evaluation benchmark that produces a machine-readable JSON log in `backend/data/`:

```powershell
# Phase 1: Recognition Accuracy & ECE Calibration
.\.venv\Scripts\python.exe ml/scripts/evaluate_phase1.py

# Phase 2: Agrometeorological Treatment Engine & CIB&RC Safety (35 Golden Cases)
.\.venv\Scripts\python.exe ml/scripts/evaluate_phase2_golden_set.py

# Phase 3: Multilingual Kisan AI Chatbot & RAG Security (50 Golden Cases)
.\.venv\Scripts\python.exe ml/scripts/evaluate_phase3_chatbot.py

# Phase 4: Voice Pipeline, Whisper STT, Field Interview & Privacy (29 Cases)
.\.venv\Scripts\python.exe ml/scripts/evaluate_phase4_voice.py

# Phase 5: 36-District Agro-Climatic Coverage & Review Queue (13 Cases)
.\.venv\Scripts\python.exe ml/scripts/evaluate_phase5_regions.py

# Pre-Commit Secret Scanner
.\.venv\Scripts\python.exe scripts/secret_scan.py
```

---

## 5. Model Retraining Protocol

To retrain the multihead disease models on newly curated datasets:
```powershell
# Retrain MobileNetV3 Crop ID Backbone
.\.venv\Scripts\python.exe train.py --config ml/configs/stage1_crop_id.yaml

# Retrain Calibrated ResNet-50 Disease Heads
.\.venv\Scripts\python.exe ml/scripts/train_multihead_heads.py --crop Sugarcane
.\.venv\Scripts\python.exe ml/scripts/train_multihead_heads.py --crop Cotton
.\.venv\Scripts\python.exe ml/scripts/train_multihead_heads.py --crop Soybean
```
Model weights, class indices, and metrics will be saved in `backend/models/<stage>/<crop>/<version>/`.

