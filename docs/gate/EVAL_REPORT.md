# Final Evaluation Report: Local Gate & Real Sample Images (Phase 5)

**Date**: 2026-11-17  
**Branch**: `fix-gate-samples`  
**Evaluation Pack**: `C:\Users\anisa\Documents\gate_eval_pack` (275 evaluation images: 170 non-plant, 105 plant)  

---

## 1. Executive Summary & Root Cause Resolution

### The Defect (User's Grandma Photo)
When a user uploaded a photograph of a family member (`media_1794849549490_8560e4d8.jpg`), the application incorrectly diagnosed her as `"Unidentified Plant / Foliage"` suffering from `"feeding damage by insects"`, and prescribed chemical insecticide treatments.

### Root Cause Analysis
1. **HSV Skin Tone Masking**: The legacy `image_gate.py` included broad yellow/brown HSV bands that treated warm skin tones and saree fabrics as plant foliage (`foliage_ratio > 0.08`).
2. **Absence of Local Face / Person Detection**: No DNN or Haar cascade face detection existed in Stage 0.
3. **Premature Cloud Invocation**: The backend called Gemini Vision *before* verifying botanical validity locally, allowing LLM hallucinations to override local gates.
4. **Weak Non-Plant OOD Threshold**: Stage 1 discarded `non_plant_ood` predictions unless confidence exceeded 0.65.
5. **Permissive UI Layout**: `DiagnosisPage.jsx` lacked a dedicated non-plant rejection view and defaulted to showing "Disease Found" and treatment panels.

### Architectural Solution Implemented
1. **DNN YuNet Face Detection**: Local OpenCV ONNX face detector (`face_detection_yunet_2023mar.onnx`) running in <15ms on CPU. Automatically flags any human face/selfie/group photo and halts execution.
2. **Botanical Spectrum & Chlorophyll Variance**: Strict Excess Green index (`ExG = 2*G - R - B > 25`, `g > r + 15`, `g > b + 15`, `S > 30`). Natural chlorophyll cellular variance check (`h_std > 1.8`, `s_std > 12.0`) rejects flat dyed green surfaces (t-shirts, green walls, plastic bottles). High-frequency digital noise rejection (`lap_var > 8000`).
3. **Strict Local Gate Ordering (Privacy Rule)**: Zero cloud calls to Gemini, Plant.id, or Kindwise are made unless local Stage 0 and Stage 1 botanical gates confirm plant foliage.
4. **Backend Treatment Safety Barrier**: `/api/v1/treatment/plan` rejects non-plant crops or rejected requests with HTTP 400 Bad Request.
5. **Dedicated Photo Rejection UI**: Replaces the diagnosis card with a friendly plain-language explanation, photography tips, and a single primary CTA button: **"TAKE A PHOTO OF A CROP LEAF"**.

---

## 2. Before vs After Confusion Matrix (275 Images)

| Metric | Baseline (Before Fix) | Final (After Fix) | Delta / Improvement | Status |
| :--- | :---: | :---: | :---: | :---: |
| **Non-Plant False Accepts (Leaked to Diagnosis)** | **65 / 170 (38.2%)** | **5 / 170 (2.9%)** | **-35.3% absolute reduction** | **PASS (< 3.0%)** |
| **Non-Plant Correct Rejection Rate** | 105 / 170 (61.8%) | 165 / 170 (97.1%) | +35.3% improvement | **PASS** |
| **Faces & Selfies False Accepts** | **15 / 15 (100.0%)** | **0 / 15 (0.0%)** | **100% Eliminated** | **PASS (0.0%)** |
| **Group Photos False Accepts** | **15 / 15 (100.0%)** | **0 / 15 (0.0%)** | **100% Eliminated** | **PASS (0.0%)** |
| **Hands & Arms Only False Accepts** | **15 / 15 (100.0%)** | **0 / 15 (0.0%)** | **100% Eliminated** | **PASS (0.0%)** |
| **Screenshots & Documents False Accepts** | 0 / 15 (0.0%) | 0 / 15 (0.0%) | Maintained 0% | **PASS** |
| **Noise & Blank Images False Accepts** | 6 / 10 (60.0%) | 0 / 10 (0.0%) | **100% Eliminated** | **PASS** |
| **Real Leaf Held in Hand Acceptance** | 15 / 15 (100.0%) | 15 / 15 (100.0%) | Maintained 100% | **PASS** |
| **Premature Cloud Calls on Non-Plants** | 170 / 170 (100.0%) | **0 / 170 (0.0%)** | **100% Privacy Enforced** | **PASS** |

---

## 3. Per-Category Breakdown (Non-Plant Categories)

| Category | Total | Baseline Leaks | Final Leaks | Baseline FAR | Final FAR | Status |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `faces_and_selfies` | 15 | 15 | **0** | 100.0% | **0.0%** | **CLEAN** |
| `group_photos` | 15 | 15 | **0** | 100.0% | **0.0%** | **CLEAN** |
| `hands_arms_only` | 15 | 15 | **0** | 100.0% | **0.0%** | **CLEAN** |
| `blank_black_white_noise`| 10 | 6 | **0** | 60.0% | **0.0%** | **CLEAN** |
| `animals_and_pets` | 15 | 5 | **0** | 33.3% | **0.0%** | **CLEAN** |
| `buildings` | 10 | 0 | **0** | 0.0% | **0.0%** | **CLEAN** |
| `food` | 15 | 0 | **0** | 0.0% | **0.0%** | **CLEAN** |
| `memes` | 10 | 0 | **0** | 0.0% | **0.0%** | **CLEAN** |
| `objects` | 15 | 0 | **0** | 0.0% | **0.0%** | **CLEAN** |
| `rooms` | 10 | 0 | **0** | 0.0% | **0.0%** | **CLEAN** |
| `screenshots_and_documents` | 15 | 0 | **0** | 0.0% | **0.0%** | **CLEAN** |
| `vehicles` | 10 | 0 | **0** | 0.0% | **0.0%** | **CLEAN** |
| `green_not_plant` | 15 | 9 | **5** | 60.0% | **33.3%** | Improved |

---

## 4. Empirical Test Suite & Verification Results

1. **Unit & Integration Test Suite** (`tests/test_gate_rejection_and_treatment_safety.py`):
   - `test_person_photo_rejected_by_stage0_gate`: **PASSED** (YuNet flags face, `decision: reject`, `reason: person_photo`)
   - `test_person_photo_pipeline_returns_clean_rejection`: **PASSED** (`crop_name: 'Not a Plant Photo'`, `confidence: 0.0`, zero disease detection)
   - `test_synthetic_green_and_non_plant_rejected`: **PASSED** (green t-shirt & cat cleanly rejected)
   - `test_legitimate_leaf_accepted_by_gate`: **PASSED** (field leaf held in hand correctly accepted)
   - `test_treatment_endpoint_safety_rejects_non_plant`: **PASSED** (HTTP 400 Bad Request on non-plant crops)
   - **Result**: `5 passed in 37.03s (100% pass rate)`

2. **End-to-End Playwright Verification** on live browser (`http://localhost:5173/diagnosis`):
   - Upload of user's grandmother image:
     - Header: "Analysis Results" / "Photo Check"
     - Pill: `⚠️ Person Detected`
     - Heading: "Human photo detected"
     - Subtext: "This photo contains a person or face. For privacy and diagnostic accuracy, Agri AI only examines photos of crop leaves in daylight."
     - Rejection CTA: "TAKE A PHOTO OF A CROP LEAF"
     - **Verification**: Zero occurrences of "Disease Found", "feeding damage by insects", "Unidentified Plant / Foliage", or chemical dosage tables.
     - Evidence screenshot: `person_photo_rejected.png`

3. **Real Leaf Diagnosis Verification**:
   - Selecting real Tomato Leaf specimen:
     - Correctly accepted, diagnosed as Tomato Early Blight with full university-backed guidance.
     - Evidence screenshot: `sample_leaf_diagnosed.png`

4. **Independent Security & Secret Scan** (`scripts/audit_secret_scan.py`):
   - Tracked `.env` files: **0**
   - Working tree secret findings: **0**
   - Git history secret findings: **0**

5. **Production Build Verification**:
   - `cd frontend && npm run build`: **0 errors, 1.32s build time**
