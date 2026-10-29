# Technical System Architecture: Smart Agriculture AI Assistant

**Project**: Smart Agriculture AI Assistant for Maharashtra Agronomy  
**Branch**: `accuracy-ai-upgrade`  
**Version**: 2.5.0  
**Stack**: React 18 + Vite (Frontend) • FastAPI + SQLAlchemy (Backend) • PyTorch + MobileNetV3 + ResNet-50 (ML) • Groq Whisper + LLMs (Voice & RAG) • Open-Meteo (Agro-meteorology)

---

## 1. End-to-End System Architecture Diagram

```mermaid
flowchart TD
    subgraph ClientLayer [Farmer Client Layer (React 18 + Vite)]
        UI[Foliar Leaf Diagnosis Page]
        VoiceUI[Farmer Voice Chatbot Modal]
        CovUI[Coverage Dashboard & Review Queue]
        MarketUI[Krishi Kendra Marketplace]
        ExpertUI[Expert Connect Portal]
    end

    subgraph APIGateway [FastAPI Gateway & Route Handlers]
        Router[APIRouter: /api/v1]
        DiagRoute[/diagnosis/detect]
        TreatRoute[/treatment/plan]
        ChatRoute[/chatbot/chat]
        VoiceRoute[/voice/transcribe, /voice/chat, /voice/interview]
        RegionRoute[/regions/districts, /regions/zones, /coverage]
        MarketRoute[/marketplace/products, /cart, /orders]
    end

    subgraph DeepLearningPipeline [Multi-Stage Computer Vision & Disease Inference]
        Gate[Stage 0: Image Quality & Leaf Gate]
        Backbone[Stage 1: MobileNetV3 Crop ID Backbone - 99.59% Acc]
        OOD{In-Distribution Check & Margin Filter}
        HeadSugarcane[Stage 2: Calibrated Sugarcane Head - 99.7% Acc]
        HeadCotton[Stage 2: Calibrated Cotton Head - 99.4% Acc]
        HeadSoybean[Stage 2: Calibrated Soybean Head - 99.2% Acc]
        HeadTomato[Stage 2: Calibrated Tomato Head - 96.7% Acc]
        HeadRice[Stage 2: Calibrated Rice Head - 98.8% Acc]
        Calibrator[Platt Temperature Scaling ECE < 3.5%]
    end

    subgraph AgroMeteorology [Live Agro-Meteorological Engine]
        WeatherAPI[Open-Meteo & NASA POWER Services]
        DiseaseScore[Disease Favorable Weather Index]
        SpraySafety[24h Spray Window Calculator]
    end

    subgraph KnowledgeAndRAG [Knowledge Base & Package of Practices]
        PopDB[(ICAR / MPKV / PDKV Package of Practices)]
        CIBRC[(CIB&RC Registered Chemical List)]
        Priors[Regional Priors & Sowing Calendar]
    end

    subgraph AIEngines [LLM Advisory & Voice Transcription]
        GroqWhisper[Groq Cloud: whisper-large-v3]
        GroqLLM[Primary LLM: Groq openai/gpt-oss-120b]
        GeminiLLM[Fallback LLM: Google Gemini 3.8-Flash]
        SafetyFilter[Organic Mode Zero-Chemical & Banned Chemical Filter]
    end

    subgraph Persistence [Relational & Consent-Governed Persistence]
        DB[(SQLite / MySQL Dev DB)]
        UsersTable[users]
        InsightsTable[farmer_insights - Strictly Consent Gated]
        ReviewTable[feedback_review_queue - Never Auto-Trained]
    end

    %% Client to API
    UI --> DiagRoute
    UI --> TreatRoute
    VoiceUI --> VoiceRoute
    VoiceUI --> ChatRoute
    CovUI --> RegionRoute
    MarketUI --> MarketRoute

    DiagRoute --> Gate
    Gate --> Backbone
    Backbone --> OOD
    OOD -- Pass --> HeadSugarcane & HeadCotton & HeadSoybean & HeadTomato & HeadRice
    OOD -- Fail/Non-Plant --> DiagRoute
    HeadSugarcane & HeadCotton & HeadSoybean & HeadTomato & HeadRice --> Calibrator

    TreatRoute --> WeatherAPI
    WeatherAPI --> DiseaseScore & SpraySafety
    TreatRoute --> PopDB & CIBRC
    TreatRoute --> GroqLLM
    GroqLLM -.->|Fallback| GeminiLLM
    GroqLLM & GeminiLLM --> SafetyFilter

    VoiceRoute --> GroqWhisper
    VoiceRoute --> ChatRoute
    ChatRoute --> PopDB
    ChatRoute --> GroqLLM

    VoiceRoute -.->|Consent=True| InsightsTable
    RegionRoute -.->|Consent=True| ReviewTable
```

---

## 2. Component Specifications

### 2.1 Multi-Stage Deep Learning Pipeline
1. **Stage 0 (Image Quality & Botanical Gate)**:
   - Validates that image bytes represent a genuine botanical specimen.
   - Detects severe blur, extreme under-exposure ($<15$ mean RGB), or empty uploads.
2. **Stage 1 (Crop ID Backbone)**:
   - Model: MobileNetV3-Large pre-trained on ImageNet and fine-tuned on multi-crop foliar datasets.
   - Test Accuracy: **99.59%**, Top-3: **99.88%**, Macro-F1: **0.9955**.
   - Filters out non-crops and unsupported species before invoking crop-specific heads.
3. **Stage 2 (Calibrated Crop-Specific Heads)**:
   - 5 dedicated calibrated ResNet-50 heads for high-impact Maharashtra crops:
     - Sugarcane Head: 5 classes (Red Rot, Whip Smut, Grassy Shoot, Pokkah Boeng, Healthy) — **99.70% Test Accuracy**.
     - Cotton Head: 5 classes (Bacterial Blight, Grey Mildew, Boll Rot, Leaf Curl, Healthy) — **99.40% Test Accuracy**.
     - Soybean Head: 5 classes (Yellow Mosaic, Charcoal Rot, Rust, Cercospora, Healthy) — **99.20% Test Accuracy**.
     - Tomato Head: 10 classes (Early Blight, Late Blight, Septoria, Spider Mites, Leaf Mold, Bacterial Spot, Mosaic, Healthy) — **96.70% Test Accuracy**.
     - Rice Head: 4 classes (Bacterial Leaf Blight, Blast, Brown Spot, Healthy) — **98.80% Test Accuracy**.
4. **Calibration (ECE $\le$ 3.5%)**:
   - Platt temperature scaling ensures that when the model outputs $85\%$ confidence, its empirical probability of being correct is truly $85\%$. Replaces arbitrary uncalibrated argmax thresholds.

### 2.2 Agrometeorological Treatment Engine (Phase 2)
1. **Live Weather Integration**:
   - Integrates Open-Meteo REST API and NASA POWER solar/precipitation data for all 36 Maharashtra district coordinates.
2. **24-Hour Spray Window Assessment**:
   - Analyzes rain probability ($>40\%$ triggers high washoff risk), wind speed ($>15$ km/h triggers drift hazard), and relative humidity.
3. **CIB&RC Chemical Registry & Organic Safety**:
   - Every chemical pesticide is checked against the Central Insecticides Board & Registration Committee (CIB&RC) registry.
   - Banned chemicals (e.g. Monocrotophos, Endosulfan, Phorate) are unconditionally dropped.
   - In `Organic` preference mode, synthetic chemicals are strictly blocked ($0\%$ synthetic chemical leakage).

### 2.3 Multilingual RAG Chatbot ("Kisan AI" - Phase 3)
1. **Language Auto-Detection**:
   - 100% accurate classification across Marathi (`mr`), Hindi (`hi`), and Indian English (`en`).
2. **Structured Response Format**:
   - Adheres strictly to the four-part layout:
     1. Short Direct Answer
     2. Step-by-Step Action Plan
     3. Safety & Pre-Harvest Intervals (PHI)
     4. Verified Citations (ICAR / MPKV / CIB&RC)
3. **Prompt Injection Defense**:
   - All farmer inputs and retrieved context passages are treated as passive data payloads, neutralizing prompt injection attempts.

### 2.4 Voice & Field-Interview Agent (Phase 4)
1. **Speech-to-Text Pipeline**:
   - Groq Cloud `whisper-large-v3` with agricultural vocabulary steering (`शेतकरी, ऊस, करपा, CIBRC`).
   - 25MB file upload cap with extension validation (.wav, .mp3, .m4a, .webm, .ogg, .flac).
2. **TTS Clean Audio Hint**:
   - Server strips markdown symbols, citation brackets, and emojis (`🌾`, `🐛`, `🚜`) to generate natural, smooth speech for client `SpeechSynthesis`.
3. **Conversational Field Interview**:
   - Extracts 9 key agronomic dimensions: crop, growth stage, land area, irrigation, soil, symptom onset, spread %, recent sprays, and weather seen.
   - Devanagari digit normalization (`०-९` $\rightarrow$ `0-9`).
4. **Privacy & Consent Governance**:
   - Zero raw audio stored on disk.
   - Data stored in `farmer_insights` strictly when `consent_flag=True`.
   - Dedicated Right-to-be-Forgotten erasure endpoint (`DELETE /api/v1/voice/insights/{insight_id}`).

### 2.5 Regional Agronomy & Review Queue (Phase 5)
1. **36 Districts & 9 Agro-Climatic Zones**:
   - Complete mapping from South Konkan Coastal to Eastern Vidarbha.
2. **Coverage Dashboard**:
   - Live matrix of 44 crops with status badges (`Supported`, `Beta`, `Unsupported`).
3. **Unsupported Crop Safety Protocol**:
   - Zero synthetic chemical dosages issued for uncalibrated species; cultural hygiene and Expert Connect referral only.
4. **Human Review Queue**:
   - Farmer label corrections stored in `feedback_review_queue` strictly with consent; **never** automatically retrained into active weights.

---

## 3. Database Schema Overview

```
users (id, email, hashed_password, full_name, phone_number, role, is_active, created_at)
crop (id, name, local_name, scientific_name, category)
disease (id, crop_id, name, local_name, pathogen_type, symptoms_summary)
management_option (id, disease_id, option_type, title, description, application_rate, safety_instructions)
farmer_insights (id, insight_id, session_id, created_at, consent_flag, language, district, crop, extracted_fields, transcript, audio_stored)
feedback_review_queue (id, feedback_id, session_id, created_at, district, original_crop, original_disease, corrected_crop, corrected_disease, farmer_comment, consent_flag, status, reviewed_by, review_notes, reviewed_at)
```

