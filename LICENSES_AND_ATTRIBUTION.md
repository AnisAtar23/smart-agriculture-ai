# Licenses and Attribution Register: Smart Agriculture AI Assistant

This document provides complete, transparent licensing, copyright, and attribution records for all datasets, APIs, algorithms, and models utilized across the **Smart Agriculture AI Assistant** platform.

---

## 1. Agricultural Vision & Disease Datasets

### 1.1 PlantVillage Dataset
- **Authors**: David P. Hughes, Marcel Salathé (Penn State University & EPFL)
- **Publication**: *"An open access repository of images on plant health to enable the development of mobile disease diagnostics"*, arXiv:1511.08060 (2015).
- **License**: **Creative Commons Attribution 4.0 International (CC-BY 4.0)**
- **Permitted Use**: Commercial and non-commercial reproduction, distribution, and adaptation with appropriate attribution.
- **Repository Usage**: Unaugmented raw images utilized for baseline laboratory training on Tomato, Potato, and Pepper. Disk-augmented duplicate copies are explicitly excluded. All splits are grouped by perceptual hash clustering.

### 1.2 PlantDoc Dataset
- **Authors**: Davinder Singh, Naman Jain, Pranjali Jain, Pratik Kayal, Sudhakar Kumawat, Nipun Batra (IIT Ropar)
- **Publication**: *"PlantDoc: A Dataset for Visual Plant Disease Detection in the Wild"*, ACM CoNEXT (2019).
- **License**: **Creative Commons Attribution 4.0 International (CC-BY 4.0)**
- **Permitted Use**: Academic research and software development with attribution.
- **Repository Usage**: Strictly designated as **TEST-ONLY Benchmark**. Evaluates real-world in-the-wild field generalization with natural sunlight, hands holding leaves, soil background clutter, and multi-leaf occlusion. Never mixed into training splits.

### 1.3 Multi-Crop Disease Object Detection Dataset
- **Provider**: Roboflow Community / MultiCrop Workflow
- **Source**: Roboflow Universe (`multicrop-disease/custom-workflow-object-detection-2nqxa`)
- **License**: **Roboflow Open / CC-BY Attribution**
- **Validated Crops**: **Banana, Cauliflower, Chilli, Groundnut, Radish** (30 annotation classes).
- **Repository Usage**: Utilized strictly for lesion bounding box localization and surface area coverage estimation on the 5 validated crops. For uncalibrated crops (Tomato, Potato, Sugarcane, Cotton), bounding boxes are suppressed and severity is marked "Simulated".

### 1.4 Rice Leaf Disease Images Dataset
- **Provider**: International Rice Research Institute (IRRI) & Kaggle Community Contributors
- **License**: **CC0: Public Domain / Open Database License (ODC-By)**
- **Classes**: Bacterial Leaf Blight, Rice Blast, Brown Spot, Tungro Virus.
- **Repository Usage**: Used for Stage 2 Rice Disease Head.

### 1.5 Fruit and Vegetable Diseases Dataset (FVD)
- **Provider**: Kaggle Community (`archive 8`)
- **License**: **CC0: Public Domain**
- **Classes**: 28 classes covering harvested produce (Apple, Banana, Bellpepper, Carrot, Cucumber, Grape, Guava, Jujube, Mango, Orange, Pomegranate, Potato, Strawberry, Tomato - Healthy and Rotten).
- **Repository Usage**: Used to train the Stage 0/1 gate to distinguish vegetative foliar leaf pathology from harvested edible produce.

---

## 2. External Web Services & APIs

| Service | Provider | License / Terms of Service | Role in Platform |
| :--- | :--- | :--- | :--- |
| **NASA POWER** | NASA Langley Research Center | **Public Domain (US Government Work)** | Free, keyless 40-year agro-climatology & satellite solar radiation, relative humidity, and precipitation. |
| **Open-Meteo** | Open-Meteo GmbH | **Creative Commons Attribution 4.0 International (CC-BY 4.0)** | Free, keyless hourly meteorological forecast (temperature, dew point, wind gusts, precipitation probability) for 48-hour spray feasibility calculation. |
| **Pl@ntNet API** | Cirad / Inria / IRD / INRAE | **CC-BY-SA 4.0 / API Free Tier** | Botanical taxonomy verification for common crop species identification. |
| **Perenual API** | Perenual.com | **Commercial Developer API Terms** | Secondary etiology and pathogen catalog. Strictly prohibited as direct chemical recommendation source. |
| **Data.gov.in (Agmarknet)** | Ministry of Agriculture & Farmers Welfare, GoI | **National Data Sharing and Accessibility Policy (NDSAP) - Open Data** | Mandi commodity prices, arrival volumes, and minimum support prices across APMCs. |
| **Google Gemini API** | Google LLC | **Google AI Studio Developer Terms** | Multimodal reasoning for clinical agronomy explanations and expert routing. |
| **Groq Cloud** | Groq Inc. | **Groq Cloud Terms of Service** | Ultra-low latency open-weights LLM inference (`openai/gpt-oss-20b`) and Whisper STT (`whisper-large-v3`). |

---

## 3. Agronomic Knowledge & Extension Packages

All chemical and biological recommendations, dosages, active ingredient names, and spray withholding periods adhere to:
1. **Central Insecticides Board & Registration Committee (CIB&RC)**, Ministry of Agriculture & Farmers Welfare, Government of India: Approved pesticides, registered crops, and waiting periods under the Insecticides Act, 1968.
2. **Mahatma Phule Krishi Vidyapeeth (MPKV), Rahuri**: University Package of Practices for Western Maharashtra.
3. **Dr. Panjabrao Deshmukh Krishi Vidyapeeth (PDKV), Akola**: University Package of Practices for Vidarbha Region.
4. **Vasantrao Naik Marathwada Krishi Vidyapeeth (VNMKV), Parbhani**: University Package of Practices for Marathwada Region.
5. **Dr. Balasaheb Sawant Konkan Krishi Vidyapeeth (BSKKV), Dapoli**: University Package of Practices for Konkan Coastal Region.

---

## 4. Open-Source Libraries

- **PyTorch & Torchvision**: BSD 3-Clause License
- **Ultralytics YOLOv8**: AGPL-3.0 / Enterprise Commercial
- **FastAPI**: MIT License
- **React & Vite**: MIT License
- **SQLAlchemy & Alembic**: MIT License
- **Scikit-learn**: BSD 3-Clause License
