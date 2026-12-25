Smart Agriculture AI Assistant

An end-to-end, multilingual (English, Marathi / मराठी, Hindi / हिंदी) precision agriculture web platform built with React + Vite, FastAPI, PostgreSQL (Neon + pg_trgm), and PyTorch / YOLOv8 / XGBoost / Scikit-learn.

WEBSITE: https://smart-agriculture-ai-yx9h.vercel.app/diagnosis

Live Architecture
text
[Vercel (React 19 + Vite UI)]
          │  HTTPS REST calls (VITE_API_URL + CORS)
          ▼
[Hugging Face Space (FastAPI + Gradio/ZeroGPU)] ◄── downloads ~1.66 GB weights on boot ── [Hugging Face Model Repo (Git LFS)]
          │
          │  SQLAlchemy 2.0 + psycopg2 (SSL)
          ▼
[Neon PostgreSQL (21 ORM Tables + pg_trgm)]
Frontend Hosting: Vercel (frontend/, SPA routing via frontend/vercel.json) — https://<YOUR_VERCEL_APP>.vercel.app
Backend API: Hugging Face Spaces (Anisatar23/smart-agriculture-api) — Health: /healthz | Docs: /docs
Model Weights Registry: Hugging Face Models (Anisatar23/smart-agriculture-models)
Cloud Database: Neon PostgreSQL (pg_trgm enabled for fuzzy commodity search)
Key Features
Crop Leaf Diagnosis & Severity Estimation (/api/v1/diagnosis/*)
Multi-stage vision pipeline combining ResNet-50 (backend/models/cnn/best_model.pt), MobileNetV3 crop identification gate (stage1_crop_id), crop-specific disease heads (stage2_disease: cotton, pepper, potato, sugarcane, tomato), and YOLOv8 severity localization (models/yolo/yolo_severity_detector.pt, validated on Banana, Cauliflower, Chilli, Groundnut, and Radish).
Optional external botanical verification via Plant.id, CropHealth, PlantNet, and Perenual APIs.
Evidence-Based Treatment & CIB&RC Governance (/api/v1/recommendations/*, /api/v1/treatment/*, /api/v1/treatment-review/*)
Grounded in CIB&RC pesticide guidelines and Maharashtra agricultural university extension packages (MPKV Rahuri, PDKV Akola, VNMKV Parbhani, BSKKV Dapoli) across 36 districts and 9 agro-climatic zones (backend/data/taxonomy/maharashtra_crops.yaml).
Structured Organic, Biological, Chemical, and IPM treatment views with agronomist review queue and CSV export.
Live Mandi Market Prices (/api/v1/mandi/*)
Synced from Agmarknet / data.gov.in (NDSAP) with cascading filters (State -> District -> Market -> Commodity -> Variety), pg_trgm fuzzy crop search, historical trend lookup, freshness indicators, and per-kg / per-quintal unit toggles.
Agro-Weather & Spray Window Advisor (/api/v1/weather/*)
Real-time 7-day and hourly weather forecasts via Open-Meteo (free, keyless) with NASA POWER agro-climatology fallback.
Deterministic spray suitability scoring, disease-favorable weather alerts, irrigation guidance, and transparent "Why this advice" metrics.
Kisan AI Multilingual Chat & Voice Assistant (/api/v1/chatbot/*, /api/v1/voice/*)
Farmer-friendly plain-language assistant in English, Marathi, and Hindi powered by Groq (whisper-large-v3 STT & LLM inference) and Google Gemini, aligned with data/agronomic_glossary.json.
Climate Risk, Soil Recommendation, Marketplace & Expert Connect
XGBoost climate risk scoring (models/risk/xgboost_risk_model.json), Scikit-learn crop/fertilizer models (models/tabular/), input marketplace & order tracking (/api/v1/marketplace/*), and expert consultation routing (/api/v1/experts/*).
Tech Stack
Frontend: React 19, Vite 8, Framer Motion, Axios, Lucide Icons, @fontsource/inter, @fontsource/anton
Backend: Python 3.11+, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy 2.0, Alembic
Database: PostgreSQL (psycopg2-binary, pg_trgm), automatic local SQLite fallback (smart_agriculture_dev.db) for local development
ML / Vision: PyTorch, Torchvision, Ultralytics YOLOv8, OpenCV Headless, XGBoost, Scikit-learn, Pandas, Joblib
Project Structure
text
smart-agriculture/
├── backend/
│   ├── alembic/                  # Database migrations
│   ├── app/
│   │   ├── api/routes/           # 13 REST API routers (/api/v1/*)
│   │   ├── core/                 # Settings, security, configuration
│   │   ├── db/models/            # 21 SQLAlchemy ORM models
│   │   ├── ml/                   # CNN, Multi-head, YOLO, Risk inference wrappers
│   │   ├── schemas/              # Pydantic request/response schemas
│   │   └── services/             # Weather, Mandi sync, Diagnosis, RAG, Voice, Chat
│   ├── data/                     # Taxonomy YAML, POP & CIB&RC knowledge JSONs, metrics
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── api/                  # Axios client (VITE_API_URL)
│   │   ├── components/           # Navbar, Footer, CartDrawer, AuthModal, VoiceChatbot
│   │   ├── pages/                # Home, Diagnosis, Mandi, Weather, Risk, Marketplace, etc.
│   │   └── utils/                # Commodity mapping, technical helpers
│   ├── package.json
│   └── vercel.json               # SPA fallback rewrite rules
├── config/                       # UI terminology & banned-terms config
├── data/                         # Agronomic glossary & extracted knowledge files
├── deploy/hf/                    # Hugging Face Gradio + ZeroGPU entrypoint & deps
├── docs/DEPLOY.md                # Detailed Neon + HF Spaces + Vercel deploy guide
├── models/                       # YOLO, XGBoost & tabular joblib model artifacts
├── scripts/                      # DB seeding, Mandi sync, evaluation & audit scripts
├── Dockerfile
├── LICENSES_AND_ATTRIBUTION.md
└── VERSION                       # 1.6.0
Local Development Setup
1. Clone the Repository
bash
git clone https://github.com/AnisAtar23/smart-agriculture-ai.git
cd smart-agriculture-ai
2. Backend Setup (Python 3.11+)
powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r backend/requirements.txt

Create backend/.env (never commit .env files to Git):

env
ENVIRONMENT=development
DEBUG=true
DATABASE_URL=postgresql://USER:PASSWORD@HOST/neondb?sslmode=require
JWT_SECRET_KEY=replace-with-random-secret
DATA_GOV_IN_API_KEY=your-data-gov-in-key
GEMINI_API_KEY=your-gemini-key
GROQ_API_KEY=your-groq-key
# Optional botanical API fallbacks:
PLANT_ID_API_KEY=
CROP_HEALTH_API_KEY=
PLANTNET_API_KEY=
PERENUAL_API_KEY=

(If DATABASE_URL is omitted locally, the backend falls back to local SQLite smart_agriculture_dev.db. Note that Open-Meteo and NASA POWER weather APIs require no API key.)

Initialize the database and seed initial data:

powershell
python -c "import sys; sys.path.insert(0, 'backend'); from app.db.init_db import init_db; init_db()"
python scripts/seed_sources.py
python scripts/load_treatment_kb_data.py
python scripts/sync_mandi.py --state Maharashtra

Start the FastAPI server:

powershell
uvicorn app.main:app --app-dir backend --reload --host 0.0.0.0 --port 8000

API docs will be available at http://localhost:8000/docs.

3. Frontend Setup (Node.js 18+)
powershell
cd frontend
npm install
npm run dev

Open http://localhost:5173. Set VITE_API_URL=http://localhost:8000/api/v1 (or point it to your deployed API).


Cloud Deployment Summary

Full step-by-step instructions are maintained in docs/DEPLOY.md:

Neon PostgreSQL: Create a project, run CREATE EXTENSION IF NOT EXISTS pg_trgm;, and initialize tables/Mandi data.
Hugging Face Model Repo: Store .pt, .pth, .joblib, and .onnx model artifacts (~1.66 GB) using Git LFS to stay below Hugging Face's 1 GB Space Git limit.
Hugging Face Space (deploy/hf/app.py): Push backend/data/config code without binary weights; set HF_MODEL_REPO_ID, DATABASE_URL, JWT_SECRET_KEY, BACKEND_CORS_ORIGINS, and API secrets so weights download automatically onto the runtime disk at boot.
Vercel: Import AnisAtar23/smart-agriculture-ai with Root Directory frontend and set VITE_API_URL to <your-hf-space-url>/api/v1.
Data Sources, Licenses & Attribution

All datasets, external APIs, agronomic university packages, and open-source frameworks are documented with license terms in LICENSES_AND_ATTRIBUTION.md, including PlantVillage (CC-BY 4.0), PlantDoc (CC-BY 4.0, benchmark only), Multi-Crop Detection (CC-BY), IRRI Rice Leaf Diseases (CC0 / ODC-By), FVD (CC0), Open-Meteo (CC-BY 4.0), NASA POWER (Public Domain), and Agmarknet / data.gov.in (GoI NDSAP Open Data).
