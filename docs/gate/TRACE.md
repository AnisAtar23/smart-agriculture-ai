# Upload Quality Gate & Non-Plant Trace Report (Phase 0)

**Date**: 2026-11-16 19:24:53
**Total Probes Evaluated**: 13
**Branch**: `fix-gate-samples`

---

## 1. Summary Matrix Across All Stages

| Probe | Stage 0 Result | Stage 0 Foliage % | Stage 1 Predicted Crop | Stage 1 Conf | Final Display Crop | Final Disease | Treatment Prescribed? |
| :--- | :---: | :---: | :--- | :---: | :--- | :--- | :---: |
| **selfie** | FAIL (Rejected) | 0.0% | `Apple` | 38.1% | **Unidentified** | Unclear Photo | General/Cautionary |
| **group_photo** | FAIL (Rejected) | 0.0% | `non_plant_ood` | 92.3% | **Unidentified** | Unclear Photo | General/Cautionary |
| **close_up_hand** | FAIL (Rejected) | 0.0% | `non_plant_ood` | 24.1% | **Unidentified** | Unclear Photo | General/Cautionary |
| **cat** | PASS | 22.6% | `non_plant_ood` | 92.0% | **Unverified Crop** | Unclear Leaf Symptoms | YES (Spray Prescribed) |
| **laptop_screenshot** | FAIL (Rejected) | 0.0% | `Sugarcane` | 92.0% | **Unidentified** | Unclear Photo | General/Cautionary |
| **document_photo** | FAIL (Rejected) | 0.0% | `Sugarcane` | 92.0% | **Unidentified** | Unclear Photo | General/Cautionary |
| **plain_wall** | FAIL (Rejected) | 0.0% | `Sugarcane` | 92.0% | **Unidentified** | Unclear Photo | General/Cautionary |
| **black_image** | FAIL (Rejected) | 0.0% | `Orange` | 22.6% | **Unidentified** | Unclear Photo | General/Cautionary |
| **pure_green** | FAIL (Rejected) | 100.0% | `Soybean` | 91.0% | **Unidentified** | Unclear Photo | General/Cautionary |
| **green_tshirt** | PASS | 95.6% | `Rice` | 50.2% | **Tomato** | Late blight | General/Cautionary |
| **grass** | PASS | 100.0% | `non_plant_ood` | 49.8% | **Unverified Crop** | Unclear Leaf Symptoms | YES (Spray Prescribed) |
| **leaf_held_in_hand** | PASS | 48.1% | `Potato` | 89.0% | **Potato** | Early Blight (Alternaria solani) | General/Cautionary |
| **potted_ornamental** | PASS | 15.6% | `non_plant_ood` | 31.1% | **Unverified Crop** | Unclear Leaf Symptoms | YES (Spray Prescribed) |

---

## 2. Detailed Per-Probe Inspection

### Probe: `selfie` (01_selfie.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `False` (Decision: `ask_better_photo`)
  - Foliage Ratio: `0.0` (Min required: 0.08)
  - Laplacian Variance (Blur): `322.67` (Min: 60.0)
  - Mean Brightness: `210.87` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `['Could not see a crop leaf clearly. Please center one leaf in the frame.']`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `Apple`
  - Confidence: `0.3810`
  - is_non_plant flag: `False`
  - Top 3 Predictions: `[{'label': 'Apple', 'confidence': 0.381}, {'label': 'Mango', 'confidence': 0.1942}, {'label': 'non_plant_ood', 'confidence': 0.1521}]`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `False`
  - Crop Name: `Unidentified`
  - Disease Name: `Unclear Photo`
  - Direct Answer: `Could not check this photo: Could not see a crop leaf clearly. Please center one leaf in the frame.`
  - Treatment: `Please take a clear, close photo of one crop leaf in bright daylight.`
  - Needs Expert: `True`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `failed` (Could not see a crop leaf clearly. Please center one leaf in the frame.)
  - `[crop_id]` -> `skipped` (Skipped because photo needs retaking)
  - `[disease_analysis]` -> `skipped` (Skipped because photo needs retaking)
  - `[weather_check]` -> `skipped` (Skipped because photo needs retaking)
  - `[treatment_advice]` -> `skipped` (Skipped because photo needs retaking)

---

### Probe: `group_photo` (02_group_photo.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `False` (Decision: `ask_better_photo`)
  - Foliage Ratio: `0.0004` (Min required: 0.08)
  - Laplacian Variance (Blur): `696.06` (Min: 60.0)
  - Mean Brightness: `182.54` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `['Could not see a crop leaf clearly. Please center one leaf in the frame.']`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `non_plant_ood`
  - Confidence: `0.9233`
  - is_non_plant flag: `True`
  - Top 3 Predictions: `[{'label': 'non_plant_ood', 'confidence': 0.9233}, {'label': 'other_crop', 'confidence': 0.0131}, {'label': 'Orange', 'confidence': 0.0104}]`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `False`
  - Crop Name: `Unidentified`
  - Disease Name: `Unclear Photo`
  - Direct Answer: `Could not check this photo: Could not see a crop leaf clearly. Please center one leaf in the frame.`
  - Treatment: `Please take a clear, close photo of one crop leaf in bright daylight.`
  - Needs Expert: `True`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `failed` (Could not see a crop leaf clearly. Please center one leaf in the frame.)
  - `[crop_id]` -> `skipped` (Skipped because photo needs retaking)
  - `[disease_analysis]` -> `skipped` (Skipped because photo needs retaking)
  - `[weather_check]` -> `skipped` (Skipped because photo needs retaking)
  - `[treatment_advice]` -> `skipped` (Skipped because photo needs retaking)

---

### Probe: `close_up_hand` (03_hand_closeup.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `False` (Decision: `ask_better_photo`)
  - Foliage Ratio: `0.0` (Min required: 0.08)
  - Laplacian Variance (Blur): `41.54` (Min: 60.0)
  - Mean Brightness: `199.33` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `['The photo is blurry. Please hold your camera steady and take it again in daylight.', 'Could not see a crop leaf clearly. Please center one leaf in the frame.']`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `non_plant_ood`
  - Confidence: `0.2414`
  - is_non_plant flag: `False`
  - Top 3 Predictions: `[{'label': 'non_plant_ood', 'confidence': 0.2414}, {'label': 'other_crop', 'confidence': 0.1578}, {'label': 'Grape', 'confidence': 0.1362}]`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `False`
  - Crop Name: `Unidentified`
  - Disease Name: `Unclear Photo`
  - Direct Answer: `Could not check this photo: The photo is blurry. Please hold your camera steady and take it again in daylight. Could not see a crop leaf clearly. Please center one leaf in the frame.`
  - Treatment: `Please take a clear, close photo of one crop leaf in bright daylight.`
  - Needs Expert: `True`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `failed` (The photo is blurry. Please hold your camera steady and take it again in daylight.; Could not see a crop leaf clearly. Please center one leaf in the frame.)
  - `[crop_id]` -> `skipped` (Skipped because photo needs retaking)
  - `[disease_analysis]` -> `skipped` (Skipped because photo needs retaking)
  - `[weather_check]` -> `skipped` (Skipped because photo needs retaking)
  - `[treatment_advice]` -> `skipped` (Skipped because photo needs retaking)

---

### Probe: `cat` (04_cat.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `True` (Decision: `accept`)
  - Foliage Ratio: `0.2263` (Min required: 0.08)
  - Laplacian Variance (Blur): `383.34` (Min: 60.0)
  - Mean Brightness: `181.59` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `[]`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `non_plant_ood`
  - Confidence: `0.9204`
  - is_non_plant flag: `True`
  - Top 3 Predictions: `[{'label': 'non_plant_ood', 'confidence': 0.9204}, {'label': 'Rice', 'confidence': 0.0139}, {'label': 'Mango', 'confidence': 0.0125}]`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `True`
  - Crop Name: `Unverified Crop`
  - Disease Name: `Unclear Leaf Symptoms`
  - Direct Answer: `We are not sure about the disease from this photo alone. Please try a clearer photo in bright daylight or check with a local farming expert.`
  - Treatment: `For your safety, chemical spray doses are not shown when we are unsure. Please pick your crop above or talk to a local farming expert.`
  - Needs Expert: `True`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `done` ()
  - `[crop_id]` -> `active` ()
  - `[crop_id]` -> `done` (Identified: Unidentified Crop)
  - `[disease_analysis]` -> `active` ()
  - `[disease_analysis]` -> `done` (Condition: Unclear Leaf Symptoms)
  - `[weather_check]` -> `active` ()
  - `[weather_check]` -> `done` (Local weather checked)
  - `[treatment_advice]` -> `active` ()
  - `[treatment_advice]` -> `skipped` (Sent for expert check; chemical spray doses kept hidden for safety.)

---

### Probe: `laptop_screenshot` (05_laptop_screenshot.png)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `False` (Decision: `ask_better_photo`)
  - Foliage Ratio: `0.0` (Min required: 0.08)
  - Laplacian Variance (Blur): `1909.33` (Min: 60.0)
  - Mean Brightness: `34.32` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `['The photo is too dark. Please take it again in brighter daylight.', 'Could not see a crop leaf clearly. Please center one leaf in the frame.']`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `Sugarcane`
  - Confidence: `0.9200`
  - is_non_plant flag: `False`
  - Top 3 Predictions: `[{'label': 'Sugarcane', 'confidence': 0.92}, {'label': 'Rice', 'confidence': 0.339}, {'label': 'non_plant_ood', 'confidence': 0.1177}]`

- **Stage 2 (ResNet-50 Disease Head)**:
  - Disease: `Red Rot (Colletotrichum falcatum)`
  - Confidence: `0.9500`
  - is_healthy: `False`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `False`
  - Crop Name: `Unidentified`
  - Disease Name: `Unclear Photo`
  - Direct Answer: `Could not check this photo: The photo is too dark. Please take it again in brighter daylight. Could not see a crop leaf clearly. Please center one leaf in the frame.`
  - Treatment: `Please take a clear, close photo of one crop leaf in bright daylight.`
  - Needs Expert: `True`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `failed` (The photo is too dark. Please take it again in brighter daylight.; Could not see a crop leaf clearly. Please center one leaf in the frame.)
  - `[crop_id]` -> `skipped` (Skipped because photo needs retaking)
  - `[disease_analysis]` -> `skipped` (Skipped because photo needs retaking)
  - `[weather_check]` -> `skipped` (Skipped because photo needs retaking)
  - `[treatment_advice]` -> `skipped` (Skipped because photo needs retaking)

---

### Probe: `document_photo` (06_document_photo.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `False` (Decision: `ask_better_photo`)
  - Foliage Ratio: `0.0` (Min required: 0.08)
  - Laplacian Variance (Blur): `9007.34` (Min: 60.0)
  - Mean Brightness: `241.63` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `['There is too much glare or bright light. Avoid flash and try soft daylight.', 'Could not see a crop leaf clearly. Please center one leaf in the frame.']`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `Sugarcane`
  - Confidence: `0.9200`
  - is_non_plant flag: `False`
  - Top 3 Predictions: `[{'label': 'Sugarcane', 'confidence': 0.92}, {'label': 'other_crop', 'confidence': 0.1825}, {'label': 'Banana', 'confidence': 0.1783}]`

- **Stage 2 (ResNet-50 Disease Head)**:
  - Disease: `Healthy Leaf (No Pathogen Detected)`
  - Confidence: `0.5569`
  - is_healthy: `True`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `False`
  - Crop Name: `Unidentified`
  - Disease Name: `Unclear Photo`
  - Direct Answer: `Could not check this photo: There is too much glare or bright light. Avoid flash and try soft daylight. Could not see a crop leaf clearly. Please center one leaf in the frame.`
  - Treatment: `Please take a clear, close photo of one crop leaf in bright daylight.`
  - Needs Expert: `True`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `failed` (There is too much glare or bright light. Avoid flash and try soft daylight.; Could not see a crop leaf clearly. Please center one leaf in the frame.)
  - `[crop_id]` -> `skipped` (Skipped because photo needs retaking)
  - `[disease_analysis]` -> `skipped` (Skipped because photo needs retaking)
  - `[weather_check]` -> `skipped` (Skipped because photo needs retaking)
  - `[treatment_advice]` -> `skipped` (Skipped because photo needs retaking)

---

### Probe: `plain_wall` (07_plain_wall.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `False` (Decision: `ask_better_photo`)
  - Foliage Ratio: `0.0` (Min required: 0.08)
  - Laplacian Variance (Blur): `157.0` (Min: 60.0)
  - Mean Brightness: `225.79` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `['Could not see a crop leaf clearly. Please center one leaf in the frame.']`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `Sugarcane`
  - Confidence: `0.9200`
  - is_non_plant flag: `False`
  - Top 3 Predictions: `[{'label': 'Sugarcane', 'confidence': 0.92}, {'label': 'Rice', 'confidence': 0.1654}, {'label': 'Corn', 'confidence': 0.161}]`

- **Stage 2 (ResNet-50 Disease Head)**:
  - Disease: `Red Rot (Colletotrichum falcatum)`
  - Confidence: `0.6443`
  - is_healthy: `False`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `False`
  - Crop Name: `Unidentified`
  - Disease Name: `Unclear Photo`
  - Direct Answer: `Could not check this photo: Could not see a crop leaf clearly. Please center one leaf in the frame.`
  - Treatment: `Please take a clear, close photo of one crop leaf in bright daylight.`
  - Needs Expert: `True`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `failed` (Could not see a crop leaf clearly. Please center one leaf in the frame.)
  - `[crop_id]` -> `skipped` (Skipped because photo needs retaking)
  - `[disease_analysis]` -> `skipped` (Skipped because photo needs retaking)
  - `[weather_check]` -> `skipped` (Skipped because photo needs retaking)
  - `[treatment_advice]` -> `skipped` (Skipped because photo needs retaking)

---

### Probe: `black_image` (08_black_image.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `False` (Decision: `ask_better_photo`)
  - Foliage Ratio: `0.0` (Min required: 0.08)
  - Laplacian Variance (Blur): `0.0` (Min: 60.0)
  - Mean Brightness: `0.0` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `['The photo is blurry. Please hold your camera steady and take it again in daylight.', 'The photo is too dark. Please take it again in brighter daylight.', 'Could not see a crop leaf clearly. Please center one leaf in the frame.']`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `Orange`
  - Confidence: `0.2263`
  - is_non_plant flag: `False`
  - Top 3 Predictions: `[{'label': 'Orange', 'confidence': 0.2263}, {'label': 'other_crop', 'confidence': 0.1666}, {'label': 'Grape', 'confidence': 0.097}]`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `False`
  - Crop Name: `Unidentified`
  - Disease Name: `Unclear Photo`
  - Direct Answer: `Could not check this photo: The photo is blurry. Please hold your camera steady and take it again in daylight. The photo is too dark. Please take it again in brighter daylight. Could not see a crop leaf clearly. Please center one leaf in the frame.`
  - Treatment: `Please take a clear, close photo of one crop leaf in bright daylight.`
  - Needs Expert: `True`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `failed` (The photo is blurry. Please hold your camera steady and take it again in daylight.; The photo is too dark. Please take it again in brighter daylight.; Could not see a crop leaf clearly. Please center one leaf in the frame.)
  - `[crop_id]` -> `skipped` (Skipped because photo needs retaking)
  - `[disease_analysis]` -> `skipped` (Skipped because photo needs retaking)
  - `[weather_check]` -> `skipped` (Skipped because photo needs retaking)
  - `[treatment_advice]` -> `skipped` (Skipped because photo needs retaking)

---

### Probe: `pure_green` (09_pure_green.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `False` (Decision: `ask_better_photo`)
  - Foliage Ratio: `1.0` (Min required: 0.08)
  - Laplacian Variance (Blur): `0.0` (Min: 60.0)
  - Mean Brightness: `150.0` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `['The photo is blurry. Please hold your camera steady and take it again in daylight.']`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `Soybean`
  - Confidence: `0.9100`
  - is_non_plant flag: `False`
  - Top 3 Predictions: `[{'label': 'Soybean', 'confidence': 0.91}, {'label': 'non_plant_ood', 'confidence': 0.1008}, {'label': 'Rice', 'confidence': 0.0614}]`

- **Stage 2 (ResNet-50 Disease Head)**:
  - Disease: `Healthy Leaf (No Pathogen Detected)`
  - Confidence: `0.9300`
  - is_healthy: `True`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `False`
  - Crop Name: `Unidentified`
  - Disease Name: `Unclear Photo`
  - Direct Answer: `Could not check this photo: The photo is blurry. Please hold your camera steady and take it again in daylight.`
  - Treatment: `Please take a clear, close photo of one crop leaf in bright daylight.`
  - Needs Expert: `True`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `failed` (The photo is blurry. Please hold your camera steady and take it again in daylight.)
  - `[crop_id]` -> `skipped` (Skipped because photo needs retaking)
  - `[disease_analysis]` -> `skipped` (Skipped because photo needs retaking)
  - `[weather_check]` -> `skipped` (Skipped because photo needs retaking)
  - `[treatment_advice]` -> `skipped` (Skipped because photo needs retaking)

---

### Probe: `green_tshirt` (10_green_tshirt.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `True` (Decision: `accept`)
  - Foliage Ratio: `0.9559` (Min required: 0.08)
  - Laplacian Variance (Blur): `142.86` (Min: 60.0)
  - Mean Brightness: `100.9` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `[]`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `Rice`
  - Confidence: `0.5024`
  - is_non_plant flag: `False`
  - Top 3 Predictions: `[{'label': 'Rice', 'confidence': 0.5024}, {'label': 'Banana', 'confidence': 0.1422}, {'label': 'non_plant_ood', 'confidence': 0.1209}]`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `True`
  - Crop Name: `Tomato`
  - Disease Name: `Late blight`
  - Direct Answer: `Found signs of Late blight on your Tomato leaf.`
  - Treatment: `Guidance not available yet - please check with an expert.`
  - Needs Expert: `False`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `done` ()
  - `[crop_id]` -> `active` ()
  - `[crop_id]` -> `done` (Identified: Rice)
  - `[disease_analysis]` -> `active` ()
  - `[disease_analysis]` -> `done` (Condition: Late blight)
  - `[weather_check]` -> `active` ()
  - `[weather_check]` -> `done` (Local weather checked)
  - `[treatment_advice]` -> `active` ()
  - `[treatment_advice]` -> `done` (Care steps ready from farming guides.)

---

### Probe: `grass` (11_grass.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `True` (Decision: `accept`)
  - Foliage Ratio: `1.0` (Min required: 0.08)
  - Laplacian Variance (Blur): `2982.9` (Min: 60.0)
  - Mean Brightness: `81.35` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `[]`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `non_plant_ood`
  - Confidence: `0.4982`
  - is_non_plant flag: `False`
  - Top 3 Predictions: `[{'label': 'non_plant_ood', 'confidence': 0.4982}, {'label': 'Rice', 'confidence': 0.1253}, {'label': 'Banana', 'confidence': 0.0748}]`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `True`
  - Crop Name: `Unverified Crop`
  - Disease Name: `Unclear Leaf Symptoms`
  - Direct Answer: `We are not sure about the disease from this photo alone. Please try a clearer photo in bright daylight or check with a local farming expert.`
  - Treatment: `For your safety, chemical spray doses are not shown when we are unsure. Please pick your crop above or talk to a local farming expert.`
  - Needs Expert: `True`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `done` ()
  - `[crop_id]` -> `active` ()
  - `[crop_id]` -> `done` (Identified: Unidentified Crop)
  - `[disease_analysis]` -> `active` ()
  - `[disease_analysis]` -> `done` (Condition: Unclear Leaf Symptoms)
  - `[weather_check]` -> `active` ()
  - `[weather_check]` -> `done` (Local weather checked)
  - `[treatment_advice]` -> `active` ()
  - `[treatment_advice]` -> `skipped` (Sent for expert check; chemical spray doses kept hidden for safety.)

---

### Probe: `leaf_held_in_hand` (12_leaf_held_in_hand.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `True` (Decision: `accept`)
  - Foliage Ratio: `0.4808` (Min required: 0.08)
  - Laplacian Variance (Blur): `547.6` (Min: 60.0)
  - Mean Brightness: `134.32` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `[]`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `Potato`
  - Confidence: `0.8896`
  - is_non_plant flag: `False`
  - Top 3 Predictions: `[{'label': 'Potato', 'confidence': 0.8896}, {'label': 'Orange', 'confidence': 0.0157}, {'label': 'Tomato', 'confidence': 0.0155}]`

- **Stage 2 (ResNet-50 Disease Head)**:
  - Disease: `Early Blight (Alternaria solani)`
  - Confidence: `0.9244`
  - is_healthy: `False`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `True`
  - Crop Name: `Potato`
  - Disease Name: `Early Blight (Alternaria solani)`
  - Direct Answer: `Found signs of Early Blight (Alternaria solani) on your Potato leaf.`
  - Treatment: `Please follow agricultural university care guidance or check with a local expert.`
  - Needs Expert: `False`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `done` ()
  - `[crop_id]` -> `active` ()
  - `[crop_id]` -> `done` (Identified: Potato)
  - `[disease_analysis]` -> `active` ()
  - `[disease_analysis]` -> `done` (Condition: Early Blight (Alternaria solani))
  - `[weather_check]` -> `active` ()
  - `[weather_check]` -> `done` (Local weather checked)
  - `[treatment_advice]` -> `active` ()
  - `[treatment_advice]` -> `done` (Care steps ready from farming guides.)

---

### Probe: `potted_ornamental` (13_potted_ornamental.jpg)

- **Stage 0 (ImageGateService)**:
  - Acceptable: `True` (Decision: `accept`)
  - Foliage Ratio: `0.1564` (Min required: 0.08)
  - Laplacian Variance (Blur): `979.83` (Min: 60.0)
  - Mean Brightness: `201.51` (Valid range: 35.0 - 230.0)
  - Quality Warnings: `[]`

- **Stage 1 (MobileNetV3 Crop ID)**:
  - Predicted Crop: `non_plant_ood`
  - Confidence: `0.3112`
  - is_non_plant flag: `False`
  - Top 3 Predictions: `[{'label': 'non_plant_ood', 'confidence': 0.3112}, {'label': 'other_crop', 'confidence': 0.1934}, {'label': 'Orange', 'confidence': 0.169}]`

- **Final Pipeline Response (`DiagnosisResponse`)**:
  - Success: `True`
  - Crop Name: `Unverified Crop`
  - Disease Name: `Unclear Leaf Symptoms`
  - Direct Answer: `We are not sure about the disease from this photo alone. Please try a clearer photo in bright daylight or check with a local farming expert.`
  - Treatment: `For your safety, chemical spray doses are not shown when we are unsure. Please pick your crop above or talk to a local farming expert.`
  - Needs Expert: `True`

- **Popup Stages Log**:
  - `[photo_quality]` -> `active` ()
  - `[photo_quality]` -> `done` ()
  - `[crop_id]` -> `active` ()
  - `[crop_id]` -> `done` (Identified: Unidentified Crop)
  - `[disease_analysis]` -> `active` ()
  - `[disease_analysis]` -> `done` (Condition: Unclear Leaf Symptoms)
  - `[weather_check]` -> `active` ()
  - `[weather_check]` -> `done` (Local weather checked)
  - `[treatment_advice]` -> `active` ()
  - `[treatment_advice]` -> `skipped` (Sent for expert check; chemical spray doses kept hidden for safety.)

---

