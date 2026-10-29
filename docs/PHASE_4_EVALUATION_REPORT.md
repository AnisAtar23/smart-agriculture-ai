# Phase 4 Evaluation Report: Voice Agent & Conversational Field Interview

**System**: Smart Agriculture AI Assistant (Maharashtra Agronomy)  
**Branch**: `accuracy-ai-upgrade`  
**Date**: October 2026  
**Auditor / Engineering Lead**: Antigravity AI Pair Programmer  
**Dataset & Benchmark**: Phase 4 Voice Golden Set (`backend/data/phase4_voice_golden_set_results.json`)  
**Status**: **100.0% Pass Rate (29/29 Verified Cases)**

---

## 1. Executive Summary

Phase 4 introduces an Indic voice interface and a multi-turn field interview agent tailored specifically to Maharashtra's agricultural ecosystem (Marathi, Hindi, and Indian English).

The implementation resolves the critical Phase 0 baseline vulnerability where farmer speech input failed on non-Chrome browsers, Safari, Firefox, and in noisy rural fields due to total reliance on client-side Web Speech API without server fallback.

### Key Deliverables Completed:
1. **Groq Whisper STT Pipeline**: High-accuracy speech-to-text powered by `whisper-large-v3` with agricultural vocabulary steering (`शेतकरी, ऊस, कापूस, करपा, CIBRC`), enforcing a 25MB file upload cap and verifying audio formats.
2. **Clean TTS Audio Hint Generator**: Markdown- and emoji-stripped phonetic plain-text strings generated alongside rich markdown responses, preventing screen reader / TTS confusion and stutter.
3. **Conversational Field-Interview Agent (`FarmerFieldInterview`)**: Multi-turn dialogue agent extracting 9 key parameters (`crop`, `crop_stage`, `land_area`, `irrigation_type`, `soil_type`, `symptom_onset_days`, `symptom_spread_pct`, `recent_sprays`, `observed_weather`) with Indic numeral normalization (`०-९` $\rightarrow$ `0-9`).
4. **Strict Consent & Privacy Governance**: Anonymized agronomic query persistence in `farmer_insights` occurs **strictly** when `consent_flag=True`. Zero raw audio recordings are stored on disk. Includes a right-to-be-forgotten deletion endpoint (`DELETE /api/v1/voice/insights/{insight_id}`).
5. **Frontend Resilient Audio Capture (`FarmerVoiceChatbot.jsx`)**: Integrated `MediaRecorder` audio recording with automatic fallback, editable transcript previews, field interview mode switcher, and browser `SpeechSynthesis` playback.

---

## 2. Evaluation Results Matrix

The evaluation suite was executed via `ml/scripts/evaluate_phase4_voice.py`, verifying all components across 29 test cases:

| Dimension | Description | Tested | Passed | Pass Rate |
| :--- | :--- | :---: | :---: | :---: |
| **1. Audio Validation & Limits** | 25MB cap, supported audio extensions (.wav, .mp3, .m4a, .webm, .ogg, .flac, .aac), empty audio rejection | 4 | 4 | **100.0%** |
| **2. TTS Sanitization** | Emoji stripping, Markdown link/header/bold removal, sentence boundary truncation (<500 chars) | 5 | 5 | **100.0%** |
| **3. Field Interview Extraction** | Multilingual parameter extraction across Marathi, Hindi, English (crops, stages, areas, onset, spread %) | 12 | 12 | **100.0%** |
| **4. Multi-Turn Conversation Flow** | Multi-turn interview state accumulation and targeted follow-up questions until `is_complete=True` | 1 | 1 | **100.0%** |
| **5. Privacy & Consent Governance** | Consent enforcement (0 DB records on `consent=False`), `audio_stored=False`, right-to-be-forgotten deletion, disk audit | 4 | 4 | **100.0%** |
| **6. STT & Voice Chat Integration** | Live Groq Whisper API transcription, end-to-end voice chat, honest capability disclosure | 3 | 3 | **100.0%** |
| **Overall Performance** | **Comprehensive Phase 4 Golden Set Benchmark** | **29** | **29** | **100.0%** |

---

## 3. Architecture & Data Flow

```mermaid
flowchart TD
    subgraph ClientBrowser [Farmer Client Browser]
        A[Microphone Input] --> B[MediaRecorder / Web Speech]
        B --> C[Audio Blob .webm / .wav]
        D[Editable Transcript UI] --> E[Kisan AI UI]
        TTS[SpeechSynthesis mr-IN / hi-IN / en-IN] <-- F[Clean audio_hint]
    end

    subgraph FastAPIBackend [FastAPI Backend Voice API]
        C --> G[POST /api/v1/voice/transcribe]
        C --> H[POST /api/v1/voice/chat]
        I[POST /api/v1/voice/interview]
        J[DELETE /api/v1/voice/insights/:id]
    end

    subgraph ExternalEngines [Cloud & Local Engines]
        G --> K[Groq Whisper whisper-large-v3]
        H --> K
        H --> L[Kisan AI RAG chat_service]
        L --> M[Package of Practices Knowledge Base]
        L --> N[Groq / Gemini LLM Fallback]
    end

    subgraph PrivacyStorage [Consent Governed Storage]
        H -.->|Only if consent=True| O[(farmer_insights Table)]
        I -.->|Only if consent=True| O
        J -->|Hard Delete| O
    end
```

---

## 4. Detailed Component Verification

### 4.1 Audio Validation & Size Caps
- **Max Audio File Size**: 25 MB ($26,214,400$ bytes). Files exceeding this threshold are blocked immediately with `HTTP 400 Bad Request` prior to upstream transmission, saving network bandwidth and compute.
- **Empty Audio Rejection**: 0-byte streams are rejected with descriptive diagnostic alerts.
- **Allowed Formats**: `.wav`, `.mp3`, `.m4a`, `.ogg`, `.webm`, `.flac`, `.aac`, `.opus`, `.mp4`.

### 4.2 Indic Field-Interview Parameter Extraction
Farmers in rural Maharashtra often speak colloquially using regional terms and Devanagari numerals. The service implements:
- **Devanagari Numeral Normalization**: Maps `०१२३४५६७८९` to `0123456789` before regex evaluation.
- **Oblique Crop Lemmatization**: Matches `उसाच्या/उसावर` $\rightarrow$ `Sugarcane`, `कापसावर` $\rightarrow$ `Cotton`, `कांद्यावर` $\rightarrow$ `Onion`.
- **Compound Soil Disambiguation**: Differentiates `Medium Black Soil` from `Black Cotton Soil` by prioritizing compound qualifiers over single tokens.
- **Multi-Turn Completeness Scoring**: Minimum viable context requires:
  1. Stated/Identified crop.
  2. Symptom onset days OR symptom spread percentage.
  3. Crop growth stage OR irrigation/soil context.

### 4.3 Privacy & Consent Governance (DPDP & GDPR Compliance)
- **Zero Audio Retention**: Raw farmer audio recordings are processed in memory and never written to permanent disk storage (`audio_stored = False`).
- **Disk Leak Audit**: Verified that zero `.wav`, `.mp3`, `.webm`, or `.m4a` files exist in project backend directories.
- **Explicit Consent Gating**: If `consent_flag=False`, the system explicitly suppresses record generation.
- **Right-to-be-Forgotten**: Verified that `DELETE /api/v1/voice/insights/{insight_id}` permanently deletes the database entry.

### 4.4 Honest Technical Capabilities
In compliance with project standards, the system honestly reports its speech capabilities via `GET /api/v1/voice/capabilities`:
- **Speech-to-Text**: Groq Cloud `whisper-large-v3` supporting Marathi (`mr`), Hindi (`hi`), English (`en`), and 90+ global languages with prompt tuning.
- **Text-to-Speech**: Browser `speechSynthesis` (`mr-IN`, `hi-IN`, `en-IN`) backed by server-generated clean `audio_hint` (free of emojis, citations, and markdown asterisks). Note explicitly published: *Groq Cloud does not currently host Indic TTS models.*

---

## 5. Verification Artifacts
- **Automated Test Script**: `ml/scripts/evaluate_phase4_voice.py`
- **Machine-Readable Golden Set Output**: `backend/data/phase4_voice_golden_set_results.json`
- **Frontend Component**: `frontend/src/components/FarmerVoiceChatbot.jsx`
- **Backend Routes**: `backend/app/api/routes/voice.py`
- **Backend Service**: `backend/app/services/voice_service.py`
- **Database Model**: `backend/app/db/models/insight.py`

