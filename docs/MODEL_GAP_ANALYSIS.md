# MODEL AND DATASET GAP ANALYSIS
**Project**: Smart Agriculture AI Assistant  
**Focus**: Maharashtra Agro-Climatic Zones & University Extension Coverage  

---

## 1. Executive Overview

This Gap Analysis provides a comprehensive audit of the computer vision models, training datasets, and inference pipelines. It identifies what works, what fails, what is missing, and what structural improvements are required to achieve full diagnostic reliability across Maharashtra's 44 cultivated crops.

---

## 2. Taxonomic Gaps in Stage 1 Crop Identification

The Stage 1 MobileNetV3 backbone was trained on an arbitrarily restricted set of 12 classes:
`['Tomato', 'Potato', 'Pepper', 'Rice', 'Banana', 'Corn', 'Grape', 'Mango', 'Orange', 'Apple', 'other_crop', 'non_plant_ood']`.

### Omission of Key Maharashtra Economic Drivers:
1. **Soybean (*Glycine max*)**: Maharashtra cultivates $>4.6$ million hectares (Marathwada & Vidarbha). Completely absent from Stage 1.
2. **Cotton (*Gossypium hirsutum*)**: Maharashtra cultivates $>4.2$ million hectares (Vidarbha & Khandesh). Absent from Stage 1 (only present in Stage 2).
3. **Sugarcane (*Saccharum officinarum*)**: Maharashtra's premier cash crop ($>1.4$ million hectares). Absent from Stage 1 (only present in Stage 2).
4. **Jowar / Sorghum (*Sorghum bicolor*)**: Key staple and fodder crop ($>1.8$ million hectares, especially Rabi Maldandi M 35-1). Absent from Stage 1.
5. **Pigeonpea / Tur (*Cajanus cajan*)**: Dominant pulse ($>1.3$ million hectares in Latur, Nanded, Akola). Absent from Stage 1.
6. **Gram / Chickpea (*Cicer arietinum*)**: Premier Rabi pulse. Absent from Stage 1.
7. **Onion (*Allium cepa*)**: Nashik/Pune/Solapur belt produces $>40\%$ of India's onions. Absent from Stage 1.
8. **Pomegranate (*Punica granatum*)**: Solapur/Sangli/Nashik export crop. Absent from Stage 1.

### Consequence of Omission:
When unguided field photographs of these major crops are submitted, the closed-set MobileNetV3 model forces them into morphological lookalikes (e.g., Sorghum -> Corn, Sugarcane -> Rice) or falls back to low-confidence `other_crop`.

---

## 3. Dataset Distribution & Field-Versus-Lab Domain Shift

| Crop | Available Dataset Source | Sample Count | Class Distribution | Major Limitation |
| :--- | :--- | :---: | :--- | :--- |
| **Tomato** | PlantVillage | 16,011 | 9 disease + 1 healthy | Studio lighting; leaves excised onto neutral gray/black paper. Fails on complex weed/soil backgrounds. |
| **Potato** | PlantVillage | 2,152 | Early blight, Late blight, Healthy | Studio cutout leaves. Zero pest damage classes (e.g. Potato tuber moth). |
| **Pepper** | PlantVillage | 2,475 | Bacterial spot, Healthy | Studio cutout leaves. Only 1 disease class. Fails to cover Chilli Anthracnose / Dieback or Thrips/Mites. |
| **Cotton** | Kaggle Cotton Challenge | 1,709 | Bacterial blight, Curl virus, Fusarium wilt, Healthy | Real field foliage, but class balance is limited; missing Pink Bollworm, Spodoptera litura, and Grey Mildew (*Ramularia areola*). |
| **Sugarcane** | Kaggle Sugarcane Dataset | 299 | Healthy (150), RedRot (74), RedRust (75) | Severely under-sampled. RedRot training samples were split cane stalks rather than foliar midrib lesions, causing a 72% false-negative rate on leaves. |
| **Rice** | IRRI Rice Leaf Dataset | 5,932 | Blast, Bacterial blight, Brown spot, Tungro | Lab and field mix; covers major foliar fungal/bacterial diseases, but missing Sheath Rot, False Smut, and Stem Borer "dead hearts". |
| **Soybean** | PlantVillage | 5,090 | **Healthy only (100%)** | PlantVillage has **zero diseased soybean classes**. Requires field collection of Frogeye, Rust, and Anthracnose. |

---

## 4. Architectural & Algorithmic Bottlenecks

### 1. Global Average Pooling Blindness to Localized Lesions
- Standard classification architectures (ResNet-50, MobileNetV3) apply Global Average Pooling (GAP) before the final classification head.
- When an infected leaf has a localized lesion occupying only $2\% - 5\%$ of the total blade area (such as the early midrib lesion of Sugarcane Red Rot), the remaining $95\%$ of healthy green tissue dominates the feature activations, causing false-negative predictions.
- **Remediation Implemented**: Multi-modal fusion with Kindwise Plant.id v3 and rule-based chromatic lesion detection.

### 2. Lack of Abiotic & Nutritional Deficiency Disambiguation
- Offline vision models are trained strictly as $N$-class disease classifiers without negative or abiotic classes.
- Marginal leaf scorching caused by potassium deficiency, heat stress, or moisture fluctuation on Tomato is forced into *Alternaria solani* (Early Blight).
- **Remediation Implemented**: Certainty gating below $65\%$ re-routes low-confidence foliar patterns to "Physiological Leaf Curl / Marginal Scorch" and safely withholds synthetic chemicals.

### 3. Plant Part Bias (Foliage vs. Fruit / Stem / Flower)
- The offline vision models were trained exclusively on leaf surfaces.
- Submissions of infected fruit (e.g. Tomato fruit with Blossom End Rot or Borer entry holes) or stems (Sugarcane stalk splitting) fall completely outside the training distribution.
- **Remediation**: The system now utilizes Kindwise Plant.id and Gemini Multimodal Vision API to assess non-foliar plant organs.

---

## 5. Prioritized Roadmap for Future Model Development

1. **Retain Stage 1 MobileNetV3 with 24 Canonical Maharashtra Classes**:
   Expand classes to include Soybean, Cotton, Sugarcane, Sorghum, Tur, Chana, Onion, and Pomegranate.
2. **Foliar Patch-Level Attention & YOLO Localization**:
   Train a fine-grained lesion detection model that crops symptomatic patches before feeding them to Stage 2 ResNet heads.
3. **Abiotic & Healthy Negative Augmentation**:
   Introduce dedicated classes for nutrient deficiencies (Fe chlorosis, Mg deficiency, N starvation) and physiological stress (sunscald, water stress).
4. **Direct University Research Farm Dataset Ingestion**:
   Partner with MPKV Rahuri, VNMKV Parbhani, PDKV Akola, and DBSKKV Dapoli to curate annotated field photography captured during Kharif and Rabi scouting rounds.

