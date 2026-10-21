# Smart Agriculture AI Assistant - project rules (always apply)

## Mission and priorities
Trustworthy crop-health assistant for crops grown in Maharashtra, every region.
Priority order: 1) recognition accuracy (crop ID + disease) 2) AI treatment engine
(RAG + Groq/Gemini + weather + farmer preference: organic/biological/chemical/IPM)
3) chatbot 4) voice agent 5) regional coverage 6) docs.
Do not start a later priority before the earlier one is measured and reported.
Phase details: docs/PHASES.md.

## Honesty
- Never say done/works/fixed/accurate unless you ran the test and show real output.
- 100% accuracy is not a goal; near-100% means suspect data leakage. Report accuracy
  on held-out FIELD images, supported crops separate from unsupported ones.
- Never invent agronomy (doses, products, PHI, schedules, disease facts). Use retrieved
  sources only (ICAR, MPKV/VNMKV/PDKV/BSKKV, CIB&RC, Maharashtra Agriculture Dept).
  No source -> "not available - consult an expert". Chemical advice: follow the label.
- Anything not from a trained model (YOLO severity, risk score) is flagged Simulated in
  API and UI. YOLO boxes only for crops it was trained on.
- Show sources only if they were actually retrieved.

## Secrets
- Never read, print, echo, log or commit .env, ml/.env or any key value. Never run
  commands that print environment variables. Report keys only as PRESENT/MISSING
  (scripts/check_keys.py).
- Runtime keys: backend/.env. Dev-only keys: ml/.env. Never expose keys to the frontend.
  Run a secret scan before every commit.

## Data and files
- Datasets live OUTSIDE the repo (C:\Users\anisa\Documents\Plant Dataset\). Never move,
  modify or delete datasets, the training scripts folder or checkpoints without asking.
  Never delete model files; compare SHA-256 hashes first.
- Never augment before splitting. Split by group (near-duplicate cluster, source, plant),
  never per image. Keep a held-out field test set never used for tuning.
- Work on branch accuracy-ai-upgrade. One commit per task, clear message.

## Environment
Windows, NVIDIA RTX 2050 (~4 GB VRAM): mixed precision, small batches. Heavy training goes
to Colab/Kaggle with exact commands. Anything needing me goes in MANUAL_STEPS.md.

## Known state (Phase 0 findings)
Deployed CNN: 15 classes, 3 crops (Tomato, Potato, Pepper), no crop gate, 0/10 non-plant
images rejected, 99.93% validation accuracy but low field accuracy (leakage). Bugs:
[1,2,3] option fallback, YOLO trained on other crops, weather unused in treatment,
hardcoded chatbot sources, voice uses browser API only.

## Workflow
Stop and ask before: deleting or moving files, rewriting git history, long training runs,
schema changes, anything touching keys.
End every task with: what changed, real test output, remaining issues, what I must do.
