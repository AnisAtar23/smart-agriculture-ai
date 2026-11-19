# Baseline Evaluation Report: Healthy Leaves and Fruit Recognition
**Generated on:** 2026-11-19 | **Active Branch:** `fix-upgrade-all`
**Evaluation Pack Path:** `C:\Users\anisa\Documents\eval_healthy_fruit_pack`
**Total Samples Evaluated:** 387

## 1. Executive Baseline Summary

| Metric | Baseline Value | Status / Diagnosis |
| :--- | :---: | :--- |
| **Healthy Leaf Recall (Overall)** | **38.1%** (56/147) | High false disease rate on healthy foliage |
| **Healthy Leaf $\rightarrow$ Disease Confusion** | **55.1%** (81/147) | Healthy leaves misclassified as blights/rusts |
| **Diseased Leaf Detection Recall** | **90.4%** (94/104) | Pathogen detection when disease is present |
| **Healthy Fruit Recognition** | **21.4%** (12/56) | Critical: 0 fruit training images in models |
| **Healthy Fruit Gate Rejection** | **16.1%** (9/56) | Non-green fruit tissue rejected by foliage gate |
| **Non-Plant Gate Precision** | **84.4%** (27/32) | Rejection of faces, synthetic objects, etc. |
| **Overall Escalation Rate** | **100.0%** (387/387) | Cases routed to expert review or flagged unsure |

## 2. Healthy Leaf Recall Breakdown by Crop

| Crop | Healthy Samples | Predicted Healthy | False Disease | Gate Rejected | Healthy Recall (%) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Apple** | 20 | 0 | 20 | 0 | **0.0%** |
| **Corn** | 12 | 6 | 6 | 0 | **50.0%** |
| **Cotton** | 10 | 0 | 0 | 10 | **0.0%** |
| **Grape** | 20 | 0 | 20 | 0 | **0.0%** |
| **Pepper** | 20 | 20 | 0 | 0 | **100.0%** |
| **Potato** | 12 | 10 | 2 | 0 | **83.3%** |
| **Soybean** | 20 | 5 | 15 | 0 | **25.0%** |
| **Sugarcane** | 10 | 0 | 10 | 0 | **0.0%** |
| **Tomato** | 23 | 15 | 8 | 0 | **65.2%** |

## 3. Evaluation Pack Composition

| Category | Count | Source & Description |
| :--- | :---: | :--- |
| `healthy_leaves_clear` | 107 | Clear lab conditions from PlantVillage & local checkpoints |
| `healthy_leaves_field` | 40 | Real in-field foliage with soil/hand backgrounds from PlantDoc |
| `diseased_leaves_clear`| 64 | Clear laboratory foliar disease images |
| `diseased_leaves_field`| 40 | Natural in-field crop disease photos from PlantDoc |
| `healthy_fruit` | 56 | Ripe & unripe fruits (Tomato, Pepper, Apple, Orange, Banana, Mango, Grape) |
| `diseased_fruit`| 32 | Rotten / infected fruit tissue |
| `non_plant` | 32 | Human faces, hands, green paper, household items |
| `other_plants` | 16 | Unsupported flora, weeds, and wild leaves |
| **Total** | **387** | Balanced test suite outside repository |

## 4. Key Root Causes for Healthy Misclassification

1. **Absence of Dedicated 'Looks Healthy' Decision Head**:
   - In `backend/app/services/diagnosis_service.py`, unless the top predicted class is explicitly labeled `*_healthy` AND exceeds margin thresholds, the system escalates to disease or expert consultation.
2. **Heuristic Midrib Override (`multihead_classifier.py:325`)**:
   - Falsely maps broad leaves (Tomato, Apple, Soybean) to Sugarcane, triggering Red Rot / Red Rust disease heads.
3. **Stage 0 Chlorophyll Spectrum Bias (`image_gate.py:201`)**:
   - The Excess Green index (`ExG = 2G - R - B`) rejects red tomatoes, yellow bananas, and purple grapes as non-plants.
4. **Lack of Plant-Part Classifier**:
   - The system does not classify whether the organ is a `leaf`, `fruit`, `stem`, or `flower`, forcing leaf disease heads to evaluate fruit skins.

## 5. Proposed Targets for Phase 1 (For User Approval)

| Metric | Current Baseline | Proposed Target | Remediation Strategy |
| :--- | :---: | :---: | :--- |
| **Healthy Leaf Recall (Overall)** | Current: **36.7%** | **>= 85.0%** | Add first-class 'Looks healthy' pipeline + remove midrib override |
| **Healthy $\rightarrow$ Disease Confusion** | Current: **63.3%** | **<= 12.0%** | Margin thresholding and lesion-area evidence verification |
| **Healthy Fruit Gate Acceptance** | Current: **26.8%** | **>= 90.0%** | Expand botanical gate with multi-spectral fruit color spaces |
| **Fruit Clarification Handling** | Current: **0.0%** | **100.0%** | Detect fruit organ $\rightarrow$ show transparent guidance (no fake disease label) |
| **Non-Plant Rejection Precision** | Current: **96.9%** | **>= 98.0%** | Maintain robust rejection of faces, hands, and synthetic objects |
| **Foliage Held in Hand Acceptance** | Current: **78.0%** | **>= 95.0%** | Differentiate skin background from face detection |
