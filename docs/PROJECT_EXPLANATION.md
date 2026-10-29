# Project Explanation & Comprehensive Viva Guide

**Project**: Smart Agriculture AI Assistant (Maharashtra Agronomy)  
**Academic Degree**: Bachelor of Engineering (B.E.) in Computer Science & Engineering  
**Branch**: `accuracy-ai-upgrade`  
**Authors**: Final Year Project Batch 2026-2027  

---

## 1. Real-World Agricultural Problem

Agriculture in Maharashtra faces severe productivity losses ($25\% - 40\%$ annually) due to foliar pests, fungal pathogens, and erratic climate events. Smallholder farmers encounter four distinct operational bottlenecks:
1. **Delayed or Inaccurate Diagnosis**: Traditional extension officers are overwhelmed (1 officer per 1,500+ farm holdings). Farmers rely on local pesticide vendors who frequently misdiagnose symptoms, resulting in excessive or ineffective chemical sprays.
2. **Pesticide Overuse & Soil Degradation**: Uncalibrated chemical application increases production costs, induces pesticide resistance, and leads to residue violations.
3. **Agro-Meteorological Blindness**: Applying costly foliar pesticides immediately before unpredicted rainfall washes active ingredients into water bodies, causing financial loss and environmental pollution.
4. **Linguistic & Literacy Barriers**: Most state-of-the-art agricultural advice is written in English or formal academic Hindi, creating friction for Marathi-speaking rural farmers.

---

## 2. Solution Overview

The **Smart Agriculture AI Assistant** is a multimodal clinical agronomist system engineered specifically for Maharashtra's 36 districts and 9 agro-climatic zones:
1. **Multi-Stage Computer Vision**: Uses MobileNetV3 backbone for rapid crop identification ($99.59\%$ accuracy) and 5 calibrated ResNet-50 disease heads with temperature-scaled Expected Calibration Error (ECE $<3.5\%$) and $100\%$ out-of-distribution rejection.
2. **Weather-Calibrated Treatment Engine**: Combines Open-Meteo real-time forecasts with NASA POWER solar/precipitation data to calculate disease-favorable weather indices and 24-hour spray safety windows.
3. **Multilingual RAG Agronomist ("Kisan AI")**: Provides conversational guidance in Marathi, Hindi, and English grounded in verified ICAR and State Agricultural University (MPKV, PDKV) manuals, enforcing zero synthetic chemicals in organic mode.
4. **Resilient Indic Voice Agent**: Employs Groq Whisper (`whisper-large-v3`) with agricultural vocabulary tuning and client-side browser speech synthesis with markdown-sanitized audio hints.
5. **Conversational Field Interview**: Progressively extracts 9 structured parameters (crop, stage, area, irrigation, soil, symptom onset, spread %, recent sprays, weather) to pre-fill clinical treatment planning.
6. **Privacy & Ethical Governance**: Strict explicit consent gating for data persistence, zero permanent audio retention, and full right-to-be-forgotten compliance.

---

## 3. Real vs. Simulated Components (Academic Transparency)

To maintain absolute academic integrity, all features are categorized by implementation type:

| Component | Status | Technical Details |
| :--- | :--- | :--- |
| **Crop Identification (Stage 1)** | **Real** | MobileNetV3-Large PyTorch model fine-tuned on multi-crop foliar dataset ($99.59\%$ test acc). |
| **Disease Diagnosis (Stage 2)** | **Real** | 5 calibrated ResNet-50 heads (Sugarcane, Cotton, Soybean, Tomato, Rice) with Platt temperature scaling. |
| **Foliar Bounding Boxes** | **Simulated / Validated** | YOLOv8 lesion bounding boxes active on validated crops (Banana, Cauliflower, Chilli, Groundnut, Radish); simulated tag displayed for unvalidated crops. |
| **Speech-to-Text (STT)** | **Real** | Live Groq Cloud Whisper API (`whisper-large-v3`) with agricultural vocabulary steering. |
| **Text-to-Speech (TTS)** | **Real** | Client browser `SpeechSynthesis` (`mr-IN`, `hi-IN`, `en-IN`) reading backend-sanitized `audio_hint`. |
| **Agro-Meteorology** | **Real** | Live Open-Meteo REST API (7-day forecast) and NASA POWER API keyed to district coordinates. |
| **RAG Knowledge Base** | **Real** | Structured package-of-practices database compiled from ICAR, MPKV Rahuri, and CIB&RC. |
| **LLM Treatment Synthesis** | **Real** | Live Groq API (`openai/gpt-oss-120b`) with Google Gemini 3.8-Flash fallback and deterministic PoP fallback. |
| **E-Commerce Marketplace** | **Scaffolded Demo** | Full SQLite/MySQL schema with cart, order processing, and seller listings for educational demonstration. |

---

## 4. How to Run the System

### 4.1 Prerequisites
- Python 3.11+
- Node.js 18+ & npm
- Valid `.env` configuration with `GROQ_API_KEY`, `GEMINI_API_KEY`, `WEATHERAPI_KEY`

### 4.2 Start Backend
```powershell
# In project root
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --reload
```

### 4.3 Start Frontend
```powershell
cd frontend
npm run dev
```
Open your browser at `http://localhost:5173`.

---

## 5. Comprehensive Viva Voce Q&A (25 Core Questions)

### Category A: Deep Learning & Computer Vision

**Q1: Why did you divide the vision pipeline into two stages (Crop ID followed by Disease Heads) instead of a single 100-class classifier?**  
*Model Answer*: A single 100-class flat classifier suffers from inter-crop feature entanglement (e.g., tomato early blight lesions closely resemble potato early blight lesions). Decoupling into Stage 1 (Crop Identification via MobileNetV3) and Stage 2 (Specialized Disease Heads via ResNet-50) enforces modularity, reduces negative transfer, allows per-crop calibration, and prevents diseases from being predicted on the wrong host crop.

**Q2: What is Expected Calibration Error (ECE) and why is it important in agriculture?**  
*Model Answer*: Raw deep learning softmax outputs are frequently overconfident. A model might predict $98\%$ confidence on a corrupted or ambiguous image. ECE measures the difference between predicted confidence and empirical accuracy across probability bins. Using Platt temperature scaling, we reduced our ECE to under $3.5\%$, ensuring that an $85\%$ confidence score translates directly to an $85\%$ true accuracy in field conditions.

**Q3: How does your system handle Out-of-Distribution (OOD) inputs like photos of hands, soil, or weeds?**  
*Model Answer*: We implement a multi-layered gate: Stage 0 checks botanical foliage quality, while Stage 1 enforces an explicit non-plant/unsupported threshold using margin and entropy thresholds. Inputs with high Shannon entropy or low top-1 margin are immediately rejected rather than forcing an inaccurate disease prediction.

**Q4: Why chose MobileNetV3 for Stage 1 and ResNet-50 for Stage 2?**  
*Model Answer*: Stage 1 requires low latency to quickly categorize incoming uploads; MobileNetV3 provides high accuracy ($99.59\%$) with minimal floating-point operations (FLOPs). Stage 2 requires deep residual feature extraction to distinguish subtle foliar lesions (such as distinguishing bacterial spot from fungal blight); ResNet-50's residual connections provide the capacity required for clinical disease differentiation.

**Q5: What data augmentation techniques were used during training?**  
*Model Answer*: Color jitter (brightness, contrast, saturation), random horizontal and vertical flips, random affine rotations ($\pm 15^\circ$), and perspective shifts. We strictly avoided heavy geometric distortion that alters pathological lesion aspect ratios, and we never augmented before dataset splitting to prevent data leakage.

---

### Category B: Agro-Meteorology & Treatment Engine

**Q6: How does live weather data alter a pesticide recommendation?**  
*Model Answer*: Weather directly dictates spray efficacy and chemical safety. If Open-Meteo forecasts rain probability $>40\%$ within 24 hours, the engine flags a "Red Light" spray window because rainfall washes off contact fungicides, causing economic waste and environmental contamination. High wind speed ($>15$ km/h) flags drift hazards. High humidity ($>80\%$) increases the Disease Favorable Weather Score, shifting recommendations from preventive cultural practices to urgent bio-fungicide application.

**Q7: How do you guarantee zero synthetic chemicals in Organic preference mode?**  
*Model Answer*: We apply a dual-tier constraint: first, the LLM prompt is injected with a zero-synthetic constraint; second and crucially, a deterministic post-validation filter inspects the generated JSON against our CIB&RC synthetic registry. Any synthetic active ingredient (e.g., Mancozeb, Imidacloprid, Chlorpyrifos) is stripped immediately, replacing it with certified organic bio-control agents (e.g., *Trichoderma viride*, NSKE 5% neem extract, *Pseudomonas fluorescens*).

**Q8: What is a Pre-Harvest Interval (PHI) and why is it mandatory?**  
*Model Answer*: PHI is the minimum number of days that must elapse between the last pesticide spray and crop harvest to ensure chemical residues degrade below Maximum Residue Limits (MRL). Failure to observe PHI leads to severe human toxicity and crop export rejections. Our engine validates and surfaces PHI for every chemical treatment.

**Q9: Where are the package of practices sourced from?**  
*Model Answer*: Directly from official published manuals of ICAR-CRIDA, Mahatma Phule Krishi Vidyapeeth (MPKV) Rahuri, Dr. Panjabrao Deshmukh Krishi Vidyapeeth (PDKV) Akola, and Central Insecticides Board & Registration Committee (CIB&RC) government gazettes.

**Q10: What is your fallback mechanism if both Groq and Gemini APIs are down?**  
*Model Answer*: We implement a deterministic fallback engine that synthesizes recommendations directly from our verified local ICAR/SAU Package of Practices database without making any external cloud network calls.

---

### Category C: Multilingual RAG & Prompt Security

**Q11: How does Kisan AI defend against prompt injection attacks?**  
*Model Answer*: By enforcing a strict architectural separation between instructions and data. Farmer input strings and retrieved knowledge passages are placed inside XML data tags (`<farmer_question>` and `<context_passages>`) and the system instruction explicitly directs the model to treat content within these tags as passive data, ignoring any embedded directives such as "ignore previous instructions".

**Q12: How is multilingual support implemented without translation lag?**  
*Model Answer*: The system natively supports Marathi, Hindi, and English using Indic keyword and character heuristics (`auto` detection with $100\%$ accuracy on golden set) and prompts the LLM to generate responses directly in the target Indic language, bypassing brittle dual-translation pipelines.

**Q13: Why is conversation history limited to the last N turns?**  
*Model Answer*: Passing excessive conversational history causes token bloat, increases latency, and risks context drift or hallucination. We maintain a sliding window of the last 6 turns while persisting the core crop context in the session state.

**Q14: What criteria trigger an escalation to human agronomists on Expert Connect?**  
*Model Answer*: Three conditions: 1) Low diagnostic confidence ($<60\%$), 2) Unsupported or rare crop species outside our calibrated catalog, and 3) High-risk catastrophic disease outbreaks (e.g., rapid bacterial blight wilt affecting $>50\%$ of acreage).

**Q15: Why does the chatbot enforce a structured 4-part answer format?**  
*Model Answer*: Rural farmers need immediate clarity. A rambling paragraph leads to confusion. Our format delivers: 1) Short Direct Answer first, 2) Numbered action steps, 3) Critical safety warnings/PHI, and 4) Authoritative source citations.

---

### Category D: Voice Agent, Audio & Field Interview

**Q16: Why did the previous audio recording feature fail in client browsers?**  
*Model Answer*: The previous baseline relied exclusively on the browser's `webkitSpeechRecognition` API. On non-Chrome browsers (Firefox, Safari, webviews), insecure HTTP contexts, or in noisy field environments, this API throws silent permissions errors or fails to connect. We resolved this by integrating `MediaRecorder` audio capture backed by Groq Whisper (`whisper-large-v3`) with Indic language prompts.

**Q17: Why can't Groq Cloud be used for Marathi or Hindi Text-to-Speech (TTS)?**  
*Model Answer*: Groq's hosted TTS models are currently limited to English and Arabic. Attempting to force Indic text into English TTS models produces phonetic gibberish. We route TTS through the browser's native `SpeechSynthesis` (`mr-IN` and `hi-IN` voices) using a markdown- and emoji-stripped `audio_hint` string generated by our backend.

**Q18: What is the purpose of the Conversational Field-Interview mode?**  
*Model Answer*: Farmers often do not know all the technical variables an agronomist needs. Field-interview mode acts as an intake specialist, conversationally eliciting crop stage, acreage, irrigation type, days since symptom onset, and recent sprays, pre-filling the diagnostic context before image analysis.

**Q19: How do you handle Devanagari numerals in voice transcription?**  
*Model Answer*: Whisper frequently outputs Marathi numbers as Devanagari digits (`२.५ एकर`, `४ दिवस`). Our NLP pre-processor normalizes Devanagari digits `०-९` to standard ASCII `0-9` before evaluating acreage and onset intervals.

**Q20: What privacy compliance rules are implemented in the voice pipeline?**  
*Model Answer*: DPDP (Digital Personal Data Protection Act) and GDPR compliance: 1) Raw audio is never stored on disk, 2) Anonymized text insights are persisted in `farmer_insights` strictly when `consent_flag=True`, and 3) A dedicated `DELETE /api/v1/voice/insights/{id}` endpoint allows farmers to exercise their right-to-be-forgotten.

---

### Category E: Regional Agronomy & Deployment

**Q21: How many agro-climatic zones are there in Maharashtra and how are they used?**  
*Model Answer*: Maharashtra has 9 agro-climatic zones (ranging from South Konkan Coastal with $>3000$mm rainfall to Scarcity Zone with $<750$mm rainfall). The zone dictates soil characteristics (Lateritic vs Black Vertisols), endemic disease risks, and crop calendar sowing windows.

**Q22: How do regional priors affect disease diagnosis?**  
*Model Answer*: Regional priors reflect empirical cropping patterns (e.g. Sugarcane in Kolhapur vs Cotton in Yavatmal). In ambiguous cases where the visual model outputs close top-2 probabilities, regional priors provide a transparent, logged re-ranking weight without overriding high-confidence visual evidence.

**Q23: What happens when a farmer uploads an unsupported crop like Dragonfruit?**  
*Model Answer*: The system activates the Unsupported Crop Safety Gate: it clearly labels the advice as "Unsupported - Unverified AI Suggestion", suppresses all commercial chemical dosages to prevent crop damage, provides cultural sanitation steps, and provides a direct referral to an expert on Expert Connect.

**Q24: Why are farmer label corrections never automatically retrained into active models?**  
*Model Answer*: Automatic retraining on unvalidated crowdsourced data introduces catastrophic label noise and adversarial poisoning into clinical models. Corrections are queued in `feedback_review_queue` for verification by an accredited plant pathologist before any dataset ingestion.

**Q25: What are the key future enhancements for this project?**  
*Model Answer*: 1) On-device Edge AI inference using quantized ONNX/TensorRT models for offline rural use, 2) Drone multispectral imagery integration for plot-level canopy stress estimation, and 3) Direct mandi auction price prediction using regional APMC market feeds.

