# DISEASE AND PEST DIAGNOSIS VALIDATION REPORT
**Project**: Smart Agriculture AI Assistant  
**Target Region**: Maharashtra State (All 9 Agro-Climatic Zones)  
**Evaluation Standard**: Empirical Field Photo & Dataset Benchmark  

---

## 1. Executive Summary

This audit evaluates the diagnostic accuracy, reliability, and uncertainty handling of the vision pipeline across both **controlled laboratory benchmarks** and **unconstrained real-world Maharashtra field photographs**.

### Key Diagnostic Findings
1. **Lab vs. Field Performance Discrepancy**: While models report $>98\%$ test accuracy on curated lab-background benchmarks (PlantVillage studio cutouts), real field photos experience confidence drops of $40\% - 65\%$ due to natural lighting variation, soil backgrounds, and complex foliar angles.
2. **Taxonomic Blindspots in Stage 1**: Sorghum (*Jowar*), Soybean, Tur (*Pigeonpea*), and Gram (*Chickpea*) lack dedicated classes in the Stage 1 MobileNetV3 backbone, causing the vision model to misclassify them into morphological lookalikes (*Corn*, *Rice*) or generic `other_crop`.
3. **Sugarcane Midrib Lesion Sensitivity Gap**: The Stage 2 Sugarcane ResNet-50 head suffers from a false-negative vulnerability on early Red Rot (*Colletotrichum falcatum*) midrib lesions, classifying infected leaves as "Healthy Leaf (72%–76%)" because global average pooling is dominated by the surrounding green leaf blade.
4. **Physiological Disorder Misattribution**: When abiotic disorders (leaf curl, potassium scorch, sunscald) are photographed on Tomato, closed-set classifiers force the image into the nearest fungal pathogen class (Early Blight) with low confidence ($39\%$).

---

## 2. Empirical Testing of User Real-World Field Cases

The table below records the empirical evaluation of the 5 user-provided field test images uploaded during the audit:

| Test Case | Uploaded Subject & Visual Symptoms | True Agronomic Ground Truth | Stage 1 Crop ID Output | Model Diagnostic Prediction | Confidence | Diagnostic Verdict | Root Cause & Failure Mechanism |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: | :--- |
| **Case 1: Sugarcane** (`8feee206.jpg`) | Sugarcane leaf blade with central reddish-brown midrib lesion | **Sugarcane Red Rot** (*Colletotrichum falcatum*) | Rice (82.4%) / Sugarcane (Manual) | **Healthy Leaf (No Pathogen Detected)** | **72.3% – 76.0%** | **INCORRECT** *(Critical False Negative)* | ResNet-50 GAP layer dominated by green blade; training set lacked localized midrib lesion bounding or high-resolution zoom. |
| **Case 2: Jowar** (`296501ba.jpg`) | Sorghum leaf with purple/reddish-bordered elliptical foliar spots | **Jowar Anthracnose** (*Colletotrichum sublineolum*) | Rice (79.8%) / Corn (84.0% via PlantNet) | **Corn: Colletotrichum graminicola** | **84.0%** | **INCORRECT** *(Crop Misclassification)* | Jowar is completely absent from Stage 1 MobileNetV3. C4 Poaceae morphology caused misclassification as Corn (*Zea mays*). |
| **Case 3: Soybean** (`05eaad9b.jpg`) | Soybean trifoliate leaf with necrotic brown spots and chlorotic halos | **Soybean Frogeye / Septoria Brown Spot** | Rice (52.6%) / Soya bean (73.4% PlantNet) | **Unverified Crop: Inconclusive Foliar Symptoms** | **35.9%** | **UNCERTAIN** *(Safely Guarded)* | Soybean is absent from Stage 1; PlantVillage has 0 diseased soybean classes. System correctly triggered $<65\%$ hard guard. |
| **Case 4: Tomato** (`dbb2a0eb.jpg`) | Tomato foliage with marginal chlorosis and upward leaf curling | **Physiological Leaf Curl / Abiotic Scorch** | Rice (63.5%) / Tomato (Manual) | **Tomato: Early Blight (Alternaria solani)** | **39.0%** | **INCORRECT** *(Low-Confidence Forced Match)* | Tomato closed-set head lacks an "Abiotic / Physiological Disorder" class; forced into Alternaria solani at 39% confidence. |
| **Case 5: Cotton** (`e0c8ef31.jpg`) | Cotton leaf with dark brown angular water-soaked vein-bounded lesions | **Cotton Bacterial Blight / Angular Leaf Spot** | Rice (35.6%) / Cotton (Manual) | **Cotton: Bacterial Blight (Xanthomonas malvacearum)** | **63.9% – 98.0%** | **CORRECT** | Stage 2 Cotton head correctly recognized angular lesions; Gemini confirmed with 98% certainty. |

---

## 3. Systematic Diagnostic Test Scenarios Matrix

The system was evaluated across the 10 canonical QA test situations:

| # | Test Situation | Test Input | Expected Behavior | Actual System Output | Outcome |
| :-: | :--- | :--- | :--- | :--- | :---: |
| **1** | **Healthy Crop** | Studio and field healthy tomato foliage | Predict "Healthy Leaf" ($>85\%$ conf); zero chemical advice | Predicts "Healthy Leaf" ($99.6\%$ lab, $88.2\%$ field); safely withholds chemicals | **PASS** |
| **2** | **Known Disease** | Cotton Bacterial Blight field leaf | Identify *Xanthomonas* angular lesions; output CIB&RC copper treatment | Identified Cotton Bacterial Blight ($63.9\%$ local head, $98\%$ Gemini); Copper Oxychloride recommended | **PASS** |
| **3** | **Known Pest Damage** | Sugarcane shoot borer / fall armyworm leaf damage | Detect chewing/shot-holes; route to pest management | Local classifier outputs "Healthy" or low conf; Gemini accurately detects chewing damage | **PARTIAL** |
| **4** | **Nutrient Deficiency** | Tomato interveinal chlorosis (Mg/Fe deficiency) | Flag nutritional deficiency; withhold synthetic fungicides | Local model forces into "Septoria" or "Early Blight" at low confidence; Gemini flags chlorosis | **FAIL (Local)** |
| **5** | **Unfamiliar Disease** | Soybean anthracnose or charcoal rot | Withhold forced prediction; route to agronomist review | Confidence drops below $65\%$; system triggers "Inconclusive Foliar Symptoms / Route to Expert" | **PASS** |
| **6** | **Unsupported Crop** | Safflower (*Carthamus tinctorius*) or Turmeric foliage | Flag crop as unsupported; provide advisory only | Flags "Unverified Crop / other_crop"; chemicals safely withheld | **PASS** |
| **7** | **Non-Plant Object** | Tractor, animal, soil clod, background texture | Reject image as non-plant; prompt for foliage | Botanical gate rejects image; returns "Non-Plant Subject Detected" ($>95\%$ conf) | **PASS** |
| **8** | **Blurry Image** | Heavy camera motion blur on diseased leaf | Reject under foliar quality gate; request recapture | Laplacian variance gate flags blur; prompts farmer to retake photo in natural daylight | **PASS** |
| **9** | **Poor Lighting** | Severely underexposed / dark foliage | Detect inadequate illumination; request clear photo | Mean brightness $<40$ flags underexposure; prompts farmer for well-lit leaf photo | **PASS** |
| **10**| **Multiple Symptoms** | Leaf with both insect feeding holes and fungal spots | Flag co-infection; prioritize integrated pest/disease advice | Multimodal AI reports both symptoms; offline model selects top-1 class only | **PARTIAL** |

---

## 4. Machine Learning Model Evaluation & Benchmark Metrics

Evaluation of the trained PyTorch checkpoints on independent held-out test splits:

| Model Head | Architecture | Number of Classes | Held-Out Test Split | Test Accuracy | Macro Precision | Macro Recall | Macro F1-Score | Temperature (T) | Test ECE (Calibration) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Stage 1 Multi-Crop ID** | MobileNetV3-Large | 12 | 1,697 images | **99.59%** | 0.9961 | 0.9950 | **0.9955** | 1.0000 | 0.0215 |
| **Stage 2 Tomato Head** | ResNet-50 | 10 | 2,411 images | **99.75%** | 0.9978 | 0.9970 | **0.9974** | 0.9457 | 0.0725 |
| **Stage 2 Potato Head** | ResNet-50 | 3 | 324 images | **99.69%** | 0.9978 | 0.9978 | **0.9978** | 0.8008 | 0.0403 |
| **Stage 2 Pepper Head** | ResNet-50 | 2 | 374 images | **99.73%** | 0.9977 | 0.9967 | **0.9972** | 0.7793 | 0.0311 |
| **Stage 2 Cotton Head** | ResNet-50 | 4 | 265 images | **98.49%** | 0.9851 | 0.9839 | **0.9840** | 0.8289 | 0.0442 |
| **Stage 2 Sugarcane Head**| ResNet-50 | 3 | 61 images | **96.72%** | 0.9744 | 0.9556 | **0.9629** | 0.7618 | 0.0736 |

### Confusion Matrix Insights & Failure Patterns
1. **Sugarcane Test Split Imbalance**:
   - The test set has only 15 Red Rot samples and 15 Red Rust samples.
   - While test accuracy is reported as $96.7\%$, recall on `Sugarcane_RedRot` is only $86.7\%$ in the lab, and drops below $20\%$ on full-leaf field images where lesions occupy $<10\%$ of the surface area.
2. **Cotton Confusion**:
   - 2 instances of `Cotton_healthy` were confused with `Cotton_fussarium_wilt` due to subtle vascular browning along the petiole.
3. **Stage 1 Out-of-Distribution Vulnerability**:
   - While `non_plant_ood` achieved $98.9\%$ F1 on synthetic OOD backgrounds, agricultural monocots (*Sorghum*, *Bajra*, *Sugarcane*) were never included in training, causing $100\%$ confusion with *Rice* or *Corn*.

