# Deployment Guide — Smart Agriculture AI Assistant

This repository is pre-configured for split cloud deployment:
- **Database:** Cloud PostgreSQL (**Neon** or **Supabase**)
- **Backend + ML API:** Docker container on **Hugging Face Spaces** (16 GB RAM free tier fits the ~1.58 GB PyTorch/YOLO models) or **Render** (`render.yaml`)
- **Frontend UI:** **Vercel** (`frontend/vercel.json`)

---

## 1. Create Cloud PostgreSQL (Neon)
1. Create a free project at [https://neon.tech](https://neon.tech).
2. In the Neon **SQL Editor**, enable fuzzy Mandi crop matching:
   ```sql
   CREATE EXTENSION IF NOT EXISTS pg_trgm;
   ```
3. Copy your Neon connection string (`postgresql://...` — `backend/app/core/config.py` automatically normalizes `postgres://` and `postgresql://` to `postgresql+psycopg2://`).
4. Seed the 21 tables and agricultural knowledge base from your local terminal:
   ```powershell
   $env:DATABASE_URL="<YOUR_NEON_CONNECTION_STRING>"
   python -c "import sys; sys.path.insert(0, 'backend'); from app.db.init_db import init_db; init_db()"
   python scripts/seed_sources.py
   python scripts/load_treatment_kb_data.py
   python scripts/migrate_sqlite_to_postgres.py
   python scripts/sync_mandi.py --state Maharashtra
   ```

---

## 2. Upload Model Weights to a Free Hugging Face Model Repo
Hugging Face **Spaces** enforce a **1 GB Git repository cap**, whereas the ML model weights (`backend/models/` + `models/`) total ~**1.58 GB**. Upload the weights once to a free **Model** repository (`https://huggingface.co/new`) and let `deploy/hf/app.py` download them onto the Space's 50 GB runtime disk at startup (`HF_MODEL_REPO_ID`):

1. Create a public (or private + `HF_TOKEN`) **Model** repository at [https://huggingface.co/new](https://huggingface.co/new), e.g. `<YOUR_HF_USERNAME>/smart-agriculture-models`.
2. Push **only** `backend/models/` and `models/` with Git LFS:
   ```powershell
   cd C:\Users\anisa\.gemini\antigravity-ide\scratch
   git clone https://huggingface.co/<YOUR_HF_USERNAME>/smart-agriculture-models hf-models
   cd hf-models
   git lfs install
   git lfs track "*.pt" "*.pth" "*.joblib" "*.onnx"
   New-Item -ItemType Directory -Force -Path backend\models, models | Out-Null
   robocopy ..\smart-agriculture\backend\models .\backend\models /E /XF *.pyc
   robocopy ..\smart-agriculture\models .\models /E /XF *.pyc
   git add -A
   git commit -m "upload: PyTorch, YOLO, XGBoost, and joblib model weights"
   git push
   ```

---

## 3. Deploy Backend Code (Hugging Face Gradio/ZeroGPU Space)
Because Hugging Face Spaces marks custom Docker as Paid on new free accounts, this repository includes [deploy/hf/](../deploy/hf/) (`app.py`, `packages.txt`, `requirements.txt`) to run the full FastAPI backend inside a free **Gradio** Space while keeping the Space repo well under 1 GB (code only):

1. Create a **Gradio** Space (`Blank` template) at [https://huggingface.co/new-space](https://huggingface.co/new-space).
2. Clone the Space into a sibling folder (`hf-smart-agriculture`), copy **only** runtime directories (`backend`, `data`, `config`, excluding heavy weight extensions so `backend\app\ml` and `backend\app\db\models` are preserved cleanly), add `deploy/hf/*`, and push:
   ```powershell
   cd C:\Users\anisa\.gemini\antigravity-ide\scratch
   git clone https://huggingface.co/spaces/<YOUR_HF_USERNAME>/<SPACE_NAME> hf-smart-agriculture
   cd hf-smart-agriculture
   robocopy ..\smart-agriculture\backend .\backend /E /XD __pycache__ tests .pytest_cache /XF .env *.env *.db *.sqlite* *.log *.pt *.pth *.joblib *.onnx *.pyc
   robocopy ..\smart-agriculture\data .\data /E /XD manuals splits tabular /XF *.pyc
   robocopy ..\smart-agriculture\config .\config /E /XF *.pyc
   Copy-Item ..\smart-agriculture\model_capabilities.yaml, ..\smart-agriculture\VERSION . -Force
   Copy-Item ..\smart-agriculture\deploy\hf\* . -Force
   git add -A
   git commit -m "deploy: upload FastAPI Gradio Space code"
   git push
   ```
3. Add these under **Space Settings -> Variables and secrets**:
   - **Secrets:** `DATABASE_URL`, `JWT_SECRET_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`, `DATA_GOV_IN_API_KEY`, `WEATHER_API_KEY`, `PLANT_ID_API_KEY`, `PLANTNET_API_KEY`, `PERENUAL_API_KEY`, `CROP_HEALTH_API_KEY` *(plus `HF_TOKEN` only if your Model repo is private)*
   - **Variables:** `ENVIRONMENT=production`, `DEBUG=false`, `HF_MODEL_REPO_ID=<YOUR_HF_USERNAME>/smart-agriculture-models`, `BACKEND_CORS_ORIGINS=["https://<YOUR_VERCEL_APP>.vercel.app","http://localhost:5173"]`

---

## 4. Deploy Frontend (Vercel)
1. Import `AnisAtar23/smart-agriculture-ai` at [https://vercel.com/new](https://vercel.com/new).
2. Configure:
   - **Framework Preset:** `Vite`
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. Add Environment Variable:
   - `VITE_API_URL` = `https://<YOUR_HF_USERNAME>-<SPACE_NAME>.hf.space/api/v1`
4. Deploy, copy your `.vercel.app` domain, and update `BACKEND_CORS_ORIGINS` in your Hugging Face Space variables (then restart the Space).
