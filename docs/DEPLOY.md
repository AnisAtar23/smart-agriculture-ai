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

## 2. Deploy Backend + Models (Hugging Face Spaces — Recommended Free Tier)
1. Create a new **Docker** Space at [https://huggingface.co/new-space](https://huggingface.co/new-space) with **CPU basic (2 vCPU · 16 GB RAM · Free)**.
2. Track large model files via Git LFS and push to your Space (requires a Hugging Face Write token):
   ```powershell
   git lfs install
   git lfs track "*.pt" "*.joblib" "*.onnx"
   git remote add hf https://huggingface.co/spaces/<YOUR_HF_USERNAME>/<SPACE_NAME>
   ```
3. Add these under **Space Settings -> Variables and secrets**:
   - **Secrets:** `DATABASE_URL`, `JWT_SECRET_KEY`, `GEMINI_API_KEY`, `GROQ_API_KEY`, `DATA_GOV_IN_API_KEY`, `WEATHER_API_KEY`, `PLANT_ID_API_KEY`, `PLANTNET_API_KEY`, `PERENUAL_API_KEY`, `CROP_HEALTH_API_KEY`
   - **Variables:** `ENVIRONMENT=production`, `DEBUG=false`, `DEVICE=cpu`, `USE_MOCK_MODELS=false`, `BACKEND_CORS_ORIGINS=["https://<YOUR_VERCEL_APP>.vercel.app","http://localhost:5173"]`

---

## 3. Deploy Frontend (Vercel)
1. Import `AnisAtar23/smart-agriculture-ai` at [https://vercel.com/new](https://vercel.com/new).
2. Configure:
   - **Framework Preset:** `Vite`
   - **Root Directory:** `frontend`
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`
3. Add Environment Variable:
   - `VITE_API_URL` = `https://<YOUR_HF_USERNAME>-<SPACE_NAME>.hf.space/api/v1`
4. Deploy, copy your `.vercel.app` domain, and update `BACKEND_CORS_ORIGINS` in your Hugging Face Space variables (then restart the Space).
