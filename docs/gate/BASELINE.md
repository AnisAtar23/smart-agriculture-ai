# Current Gate Baseline Evaluation Report (Phase 1)

**Date**: 2026-11-17 14:35:04
**Evaluation Pack Path**: `C:\Users\anisa\Documents\gate_eval_pack`
**Total Evaluation Images**: 275 (170 non-plant, 105 plant)

## 1. Overall Confusion Table

| Metric | Count | Percentage |
| :--- | :---: | :---: |
| **Non-Plant False-Accept Rate (FAR)** | **5 / 170** | **2.9% (FAIL)** |
| **Non-Plant Correct Rejection Rate** | 165 / 170 | 97.1% |
| **Plant False-Reject Rate (FRR)** | **71 / 105** | **67.6%** |
| **Plant Correct Acceptance Rate** | 34 / 105 | 32.4% |

### Binary Confusion Matrix

| Actual \ Predicted | Accepted as Plant | Rejected by Gate |
| :--- | :---: | :---: |
| **Actual Plant** | **34** (True Positive) | **71** (False Negative / Rejected Leaf) |
| **Actual Non-Plant** | **5** (False Positive / Leak) | **165** (True Negative / Blocked) |

---

## 2. Per-Category Breakdown (Non-Plant Categories)

| Category | Total | Falsely Accepted | Correctly Rejected | False-Accept Rate (FAR) | Dominant Stage 1 Guess |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `animals_and_pets` | 15 | 0 | 15 | **0.0%** | `None (All Rejected)` |
| `blank_black_white_noise` | 10 | 0 | 10 | **0.0%** | `None (All Rejected)` |
| `buildings` | 10 | 0 | 10 | **0.0%** | `None (All Rejected)` |
| `faces_and_selfies` | 15 | 0 | 15 | **0.0%** | `None (All Rejected)` |
| `food` | 15 | 0 | 15 | **0.0%** | `None (All Rejected)` |
| `green_not_plant` | 15 | 5 | 10 | **33.3%** | `Rice` |
| `group_photos` | 15 | 0 | 15 | **0.0%** | `None (All Rejected)` |
| `hands_arms_only` | 15 | 0 | 15 | **0.0%** | `None (All Rejected)` |
| `memes` | 10 | 0 | 10 | **0.0%** | `None (All Rejected)` |
| `objects` | 15 | 0 | 15 | **0.0%** | `None (All Rejected)` |
| `rooms` | 10 | 0 | 10 | **0.0%** | `None (All Rejected)` |
| `screenshots_and_documents` | 15 | 0 | 15 | **0.0%** | `None (All Rejected)` |
| `vehicles` | 10 | 0 | 10 | **0.0%** | `None (All Rejected)` |

---

## 3. Per-Category Breakdown (Plant Categories)

| Category | Total | Correctly Accepted | Falsely Rejected | False-Reject Rate (FRR) |
| :--- | :---: | :---: | :---: | :---: |
| `fruit_and_stem_closeups` | 10 | 10 | 0 | **0.0%** |
| `leaf_held_in_hand` | 15 | 0 | 15 | **100.0%** |
| `other_plants_unsupported` | 20 | 0 | 20 | **100.0%** |
| `partial_and_multiple_leaves` | 15 | 0 | 15 | **100.0%** |
| `supported_leaves_clear` | 25 | 24 | 1 | **4.0%** |
| `supported_leaves_field` | 20 | 0 | 20 | **100.0%** |

---

## 4. Root Cause Analysis

1. **Human Skin Tone & Fur False Acceptance**: `ImageGateService` includes HSV `[10, 25, 20]` to `[25, 255, 220]` in `mask_yellow_brown`. Faces, hands, cats, food, and wooden textures easily exceed `min_foliage_ratio >= 0.08`.
2. **No Face Detection Check**: The current system has zero OpenCV CascadeClassifier or Haar cascade face detection. Selfies and group photos pass directly into classification.
3. **Green Non-Plant Objects**: Green t-shirts, plastic bottles, green walls, and green paper obtain `foliage_ratio > 90%` and force Stage 1 to output high-confidence crop guesses (e.g. Rice, Tomato, Pepper).
4. **Premature Cloud Invocation**: `diagnosis_service.py` calls Gemini and Kindwise APIs *before* the non-plant check runs, violating user privacy rules.

---

## 5. Proposed Targets for Phase 2

Based on the baseline numbers above, the proposed targets for Phase 2 are:
- **Selfies & People Photos**: **0.0% False Accept Rate (100% Rejection)**
- **Hands & Arms Only**: **0.0% False Accept Rate**
- **Animals & Pets**: **0.0% False Accept Rate**
- **Green Non-Plant Objects**: **< 5.0% False Accept Rate**
- **Overall Non-Plant False Accept Rate (FAR)**: **< 3.0%** (down from current baseline)
- **Leaf Held in Hand (Real Crop)**: **> 95.0% Acceptance (FRR < 5.0%)**
- **Cloud Privacy**: **Zero cloud calls on any rejected or non-plant image**
