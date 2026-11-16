# Current Gate Baseline Evaluation Report (Phase 1)

**Date**: 2026-11-16 21:21:24
**Evaluation Pack Path**: `C:\Users\anisa\Documents\gate_eval_pack`
**Total Evaluation Images**: 275 (170 non-plant, 105 plant)

## 1. Overall Confusion Table

| Metric | Count | Percentage |
| :--- | :---: | :---: |
| **Non-Plant False-Accept Rate (FAR)** | **65 / 170** | **38.2% (FAIL)** |
| **Non-Plant Correct Rejection Rate** | 105 / 170 | 61.8% |
| **Plant False-Reject Rate (FRR)** | **20 / 105** | **19.0%** |
| **Plant Correct Acceptance Rate** | 85 / 105 | 81.0% |

### Binary Confusion Matrix

| Actual \ Predicted | Accepted as Plant | Rejected by Gate |
| :--- | :---: | :---: |
| **Actual Plant** | **85** (True Positive) | **20** (False Negative / Rejected Leaf) |
| **Actual Non-Plant** | **65** (False Positive / Leak) | **105** (True Negative / Blocked) |

---

## 2. Per-Category Breakdown (Non-Plant Categories)

| Category | Total | Falsely Accepted | Correctly Rejected | False-Accept Rate (FAR) | Dominant Stage 1 Guess |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `animals_and_pets` | 15 | 7 | 8 | **46.7%** | `non_plant_ood` |
| `blank_black_white_noise` | 10 | 4 | 6 | **40.0%** | `Sugarcane` |
| `buildings` | 10 | 0 | 10 | **0.0%** | `None (All Rejected)` |
| `faces_and_selfies` | 15 | 1 | 14 | **6.7%** | `Apple` |
| `food` | 15 | 12 | 3 | **80.0%** | `Orange` |
| `green_not_plant` | 15 | 15 | 0 | **100.0%** | `Rice` |
| `group_photos` | 15 | 6 | 9 | **40.0%** | `non_plant_ood` |
| `hands_arms_only` | 15 | 0 | 15 | **0.0%** | `None (All Rejected)` |
| `memes` | 10 | 10 | 0 | **100.0%** | `non_plant_ood` |
| `objects` | 15 | 0 | 15 | **0.0%** | `None (All Rejected)` |
| `rooms` | 10 | 10 | 0 | **100.0%** | `Banana` |
| `screenshots_and_documents` | 15 | 0 | 15 | **0.0%** | `None (All Rejected)` |
| `vehicles` | 10 | 0 | 10 | **0.0%** | `None (All Rejected)` |

---

## 3. Per-Category Breakdown (Plant Categories)

| Category | Total | Correctly Accepted | Falsely Rejected | False-Reject Rate (FRR) |
| :--- | :---: | :---: | :---: | :---: |
| `fruit_and_stem_closeups` | 10 | 10 | 0 | **0.0%** |
| `leaf_held_in_hand` | 15 | 15 | 0 | **0.0%** |
| `other_plants_unsupported` | 20 | 20 | 0 | **0.0%** |
| `partial_and_multiple_leaves` | 15 | 15 | 0 | **0.0%** |
| `supported_leaves_clear` | 25 | 25 | 0 | **0.0%** |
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
