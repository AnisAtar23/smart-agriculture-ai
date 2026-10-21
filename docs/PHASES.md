# Project Phases: Smart Agriculture AI Assistant

## Master Roadmap & Phase Specifications

PHASE 1 - RECOGNITION ACCURACY (highest priority)

1.1 Taxonomy: create data/taxonomy/maharashtra_crops.yaml listing the crops grown in Maharashtra (cereals, millets, pulses, oilseeds, cash crops, fruits, vegetables, spices, flowers, plantation, fodder) with English/Marathi/Hindi names, season, agro-climatic zones, common diseases/pests/deficiencies with a source for each, and dataset_status (none/partial/good). Build it from sources such as ICAR-CRIDA district agriculture contingency plans and the Maharashtra Agriculture Department. Mark unknown entries "to verify". Do not guess.

1.2 Recognition design (multi-stage) behind the existing /api/v1/diagnosis:

   A Image gate: is it a plant; quality (blur, dark, tiny, several plants); plant part (leaf, fruit, stem, whole plant).

   B Crop identification: my own classifier over supported crops with explicit "unknown crop" and "not a plant" classes. Optional second opinion from Pl@ntNet (if key present) and Gemini vision as a VERIFIER only, never the sole decider. Show the detected crop to the farmer for confirmation or correction and log corrections.

   C Crop-specific disease/pest/deficiency classification (per crop or crop-group heads), including healthy and "other/unknown".

   D Decision: calibrated confidence (temperature scaling), top-3, margin and entropy; outcome is accept, ask for a better photo, or route to expert. Replace the single softmax > 0.70 rule.

   Keep existing response fields; add crop_name, crop_confidence, supported (bool), quality_warnings, decision.

1.3 Data: create data/registry.yaml (source, URL, license, crop, classes, image count, lab vs field, region). Candidate sources to verify and use where licenses allow: PlantVillage, PlantDoc, Plant Pathology 2020, Maharashtra-collected sugarcane datasets and a Kolhapur soybean dataset on Mendeley Data, a cotton disease dataset on IEEE DataPort, plus per-crop searches (grape, pomegranate, onion, banana, mango, turmeric, chilli, tomato, groundnut, jowar, bajra, tur, gram, wheat, rice, orange, ...) on Kaggle, Mendeley, Roboflow and Hugging Face. For crops with no dataset, write a photo-collection protocol (how many photos, angles, conditions, labels verified by an agronomist). Write download and prepare scripts; list anything needing my login in MANUAL_STEPS.md.

   Quality rules: dedupe across sources (perceptual hash); split by source/field/plant (group split); never augment before splitting; hold out a FIELD-condition test set never used for tuning; audit label noise and list suspected mislabels for my review; keep a negative set (non-plants, unsupported crops, hands, soil, insects).

1.4 Training (in /ml, reproducible): YAML configs, fixed seeds, mixed precision, early stopping on macro-F1. Compare ResNet50, EfficientNet (B0 or B3) and ConvNeXt-Tiny (or the current equivalent) on identical splits and keep the best per crop group. Add test-time augmentation and calibration. Version every model under backend/models/<stage>/<name>/<version>/ with metrics.json, class map, config, dataset hash and git commit.

1.5 Evaluation: per-crop and per-class precision/recall/F1, confusion matrices, top-3, calibration error, cross-dataset test, field-photo test, and an OOD test (non-plants and unsupported crops must be rejected). Write MODEL_CARD.md per model and a machine-readable model_metrics.json that the app reads. Error analysis: the 10 worst classes with example images and the likely cause. Do not set accuracy targets before the baseline exists; then propose realistic ones.

STOP after Phase 1 with the report and wait.



PHASE 2 - AI TREATMENT ENGINE (Groq + Gemini + RAG + weather + farmer preference)

2.1 Knowledge base: tables for crop, problem (disease/pest/deficiency), symptoms and management options typed cultural | biological | organic | chemical, each with source, evidence level and region applicability. Dose, timing, PHI and safety ONLY when sourced. Chemicals are checked against a registry (CIB&RC registered list; flag banned or restricted). Ingest official documents (package-of-practices PDFs, CIB&RC data) into a vector index with metadata (crop, problem, region, source, page). Choose the embedding model (Gemini embeddings or local sentence-transformers) and justify it.

2.2 Inputs to every plan: confirmed crop, disease and confidence, severity (flag if simulated), farmer context (crop stage, area, irrigation, last sprays, district/zone, language) and FARMER PREFERENCE: Organic | Biological | Chemical | IPM (mixed) | Show all. Preference is stored in the profile, changeable on the results page, and filters both the plan and the marketplace products. Organic mode must never output a synthetic chemical.

2.3 Weather: NASA POWER for recent history and Open-Meteo (free, no key, non-commercial) for the 7 to 16 day forecast. Compute recent humidity, rain and temperature; a disease-favorable-weather score per disease (rules from the knowledge base, labeled rule-based); and spray-window advice (rain probability, wind, temperature) with thresholds in config and cited where possible. Weather must change the plan (timing, urgency, prevention) and the response must say how.

2.4 LLM step: Groq (fast, primary) and Gemini (fallback) receive the diagnosis, farmer context, weather summary and ONLY the retrieved passages. Output strict JSON validated against a schema: summary, confidence_note, immediate_actions[], treatment_options[{type, name, how_to_apply, dose (only if sourced), timing_with_weather, safety, phi, source_ids}], prevention[], weather_advice, when_to_call_expert, disclaimers. Post-validate in code: every product and dose has a source_id; the product exists in the registry; the preference is respected; banned items are blocked. Otherwise drop the item or fall back to the plain KB text. If both LLMs fail, show the KB entry directly. Low temperature, cache by input hash, log prompt, sources and result for audit.

2.5 Fix the existing bug where the same management_option_ids come back for every diagnosis. Options must derive from crop + problem.

2.6 Evaluate: build a golden set (30+ cases per major crop group) and automatically check citation presence, registry compliance, preference compliance and weather use. Report the hallucination rate. Ask me to have an agronomist review a sample.

STOP after Phase 2 and wait.



PHASE 3 - CHATBOT (detailed and correct answers)

RAG over the same knowledge base. Use the farmer profile, last diagnosis, district, season and weather as context. Keep conversation memory. Auto-detect English, Marathi or Hindi and reply in that language. Ask clarifying questions (crop stage, symptoms, spread, recent sprays) before advising when information is missing. Answer format: short answer first, then steps, then cautions, then Sources. Refuse out-of-scope or unsafe requests. Hand off to Expert Connect for low-confidence or high-risk cases. Stream replies. Store thumbs up/down feedback. Defend against prompt injection (user text and retrieved text are data, not instructions). Evaluate on the golden set plus 50 realistic farmer questions in Marathi, Hindi and English.



PHASE 4 - VOICE AGENT

Pipeline: mic capture (push-to-talk and hands-free) -> Groq Whisper speech-to-text (language hint mr/hi/en; check current model IDs, file-size limits and Marathi quality) -> the same chatbot/agent -> text-to-speech. Groq's TTS models are English and Arabic only, so for Marathi and Hindi use Gemini TTS if it supports them (verify in current docs) or browser speechSynthesis voices as fallback. Test and report honestly which languages sound acceptable. Always show the transcript and let the farmer edit it before sending. Provide a stop button, clear errors for permission, noise and offline, and a typing fallback.

Field-interview mode: the agent asks short questions (crop, stage, area, irrigation, soil, when symptoms started, how they spread, recent sprays, weather seen), extracts structured fields (JSON, validated), and pre-fills the diagnosis and treatment context. ONLY with explicit consent, store anonymized insights (consent flag, language, district, crop, extracted fields, transcript) in a farmer_insights table with a delete option. Do not store audio by default.

Diagnose and fix why the current audio feature fails (Phase 0 finding) before building anything new.



PHASE 5 - MAHARASHTRA COVERAGE BY REGION

Region model: 36 districts -> agro-climatic zones (derive and verify from ICAR-CRIDA district plans), season (Kharif/Rabi/Summer), crop calendar and sowing windows, district crop list, regional pest and disease notes. The farmer picks district/taluka (GPS optional); this drives weather location, crop suggestions, calendar, advice and marketplace filters. Regional priors may only re-rank candidates, must be logged, and must be shown to help in evaluation before they stay on.

Coverage dashboard (/coverage) generated from the registry and model_metrics.json: crop x classes x images x measured accuracy x status (Supported / Beta / Unsupported). Unsupported-crop flow: say so, give a clearly labeled "unverified AI suggestion" from Gemini vision with no doses, and offer Expert Connect. Adding a crop follows one checklist: dataset entry, training, evaluation, KB entries, sign-off.

Feedback loop: with consent, store corrected crop/disease labels and photos in a review queue (never auto-trained).



PHASE 6 - FRONTEND INTEGRATION

Keep the existing design system and pages. Add: crop confirmation step, supported/unsupported messaging, photo-quality warnings, treatment preference selector (Organic / Biological / Chemical / IPM / Show all), weather card with spray-window advice, sources list, chatbot panel with citations, mic button with editable transcript, language switcher (English, Marathi, Hindi) with i18n files, coverage page and consent screens. Every data view needs loading, empty and error states. Simulated badges stay.



PHASE 7 - DOCUMENTATION (at the end)

ARCHITECTURE.md with a Mermaid diagram and a PNG export covering: React -> FastAPI -> image gate -> crop ID -> disease models -> calibration/decision -> weather (NASA POWER, Open-Meteo) -> RAG knowledge base (MySQL + vector index) -> Groq/Gemini treatment engine -> validators -> response, plus chatbot, voice, marketplace, Expert Connect and the region service. PROJECT_EXPLANATION.md in plain language: problem, solution, each module, data sources, what is real vs simulated, limits, how to run, how to retrain, and viva Q&A. Also model cards, API list, DB schema, folder structure, MANUAL_STEPS.md, LICENSES_AND_ATTRIBUTION.md and a test report.



PHASE 8 - QA

Unit tests; integration tests with mocked Groq/Gemini/weather; Playwright e2e (upload -> crop confirm -> diagnosis -> weather-aware treatment with preference -> product -> expert; chat; voice with a recorded sample); latency measurements; secret scan; final audit. Show real outputs.



TARGET STRUCTURE (adjust after Phase 0)

backend/app/{api,core,db,schemas,services/{diagnosis,treatment,weather,chat,voice,regions},ml,rag}; backend/data/{kb,taxonomy,registry}; backend/models/<stage>/<name>/<version>; ml/{configs,scripts,reports} (training, outside runtime); frontend/src/...; docs/; scripts/. Datasets stay outside the repo.
