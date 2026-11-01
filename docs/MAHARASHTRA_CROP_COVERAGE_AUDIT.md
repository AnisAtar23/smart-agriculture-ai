# MAHARASHTRA CROP COVERAGE AUDIT
**Project**: Smart Agriculture AI Assistant  
**Authoritative Sources**:
1. ICAR-CRIDA District Agriculture Contingency Plans (Maharashtra State 36 Districts)
2. Mahatma Phule Krishi Vidyapeeth (MPKV), Rahuri - *Krishi Dinadarshika & Package of Practices*
3. Vasantrao Naik Marathwada Krishi Vidyapeeth (VNMKV), Parbhani - *Package of Practices*
4. Dr. Panjabrao Deshmukh Krishi Vidyapeeth (PDKV), Akola - *Package of Practices*
5. Dr. Balasaheb Sawant Konkan Krishi Vidyapeeth (DBSKKV), Dapoli - *Package of Practices*
6. Central Insecticides Board & Registration Committee (CIB&RC), Government of India - *Major Uses of Pesticides* (Registered rows as of 2026)

---

## 1. Executive Summary & Diagnostic Classification

The audit evaluates the AI assistant across the **44 prominent agricultural and horticultural crops** cultivated across Maharashtra's 9 Agro-Climatic Zones and 36 Districts.

### Diagnostic Status Definitions
- **FULLY SUPPORTED (5 Crops)**: Dedicated local offline deep learning model (Stage 1 Crop ID MobileNetV3 + Stage 2 ResNet-50 Disease Head) running locally with calibrated temperature scaling and verified offline inference.
- **FALLBACK SUPPORTED (7 Crops)**: Relying on secondary trained models (Rice Leaf ResNet-50, Fruit & Vegetable Rotten/Healthy CNN, PlantVillage 38-class ResNet) or external vision APIs (Gemini Multimodal Vision, PlantNet, Plant.id) when network is active.
- **ADVISORY ONLY (14 Crops)**: Complete agronomic knowledge base, CIB&RC chemical validation, and university treatment packages exist in database/RAG, but reliable offline computer vision models are pending or partial.
- **NOT SUPPORTED (18 Crops)**: Minor, plantation, or niche horticultural crops without dedicated vision models or complete digital treatment datasets.

---

## 2. Crop Capability Distribution

| Diagnostic Status | Crop Count | Percentage | Representative Crops |
| :--- | :---: | :---: | :--- |
| **FULLY SUPPORTED** | 5 | 11.4% | Tomato, Potato, Pepper/Chilli, Cotton, Sugarcane |
| **FALLBACK SUPPORTED** | 7 | 15.9% | Rice, Maize/Corn, Grape, Apple, Citrus (Orange/Mosambi), Banana, Mango |
| **ADVISORY ONLY** | 14 | 31.8% | Soybean, Jowar/Sorghum, Bajra, Wheat, Pigeonpea (Tur), Chickpea (Chana), Onion, Garlic, Brinjal, Okra, Groundnut, Pomegranate, Turmeric, Ginger |
| **NOT SUPPORTED** | 18 | 40.9% | Moong, Urad, Safflower, Sunflower, Sesame, Ragi, Cauliflower, Radish, Custard Apple, Coriander, Coconut, Cashew, Arecanut, Betelvine, Marigold, Rose, Chrysanthemum, Fodder (Lucerne/Napier) |
| **TOTAL** | **44** | **100.0%** | Comprehensive Maharashtra Crop Taxonomy |

---

## 3. Comprehensive Maharashtra Crop Capability Matrix

### Category A: Cereals & Millets

| Crop (English / Marathi) | Botanical Name | Growing Zones & Major Districts | Sowing Season | Diagnostic Status | Vision Model Architecture | Treatment KB Availability |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| **Rice / Paddy (भात / धान)** | *Oryza sativa* | Zones 1, 2, 3, 4, 9 (Konkan, Kolhapur, Bhandara, Gondia, Gadchiroli) | Kharif, Summer | **FALLBACK SUPPORTED** | ResNet-50 Rice Leaf Model (4 classes: Blast, Bacterial Blight, Brown Spot, Tungro) + Stage 1 | Verified (BSKKV, PDKV, CIB&RC) |
| **Sorghum / Jowar (ज्वारी)** | *Sorghum bicolor* | Zones 5, 6, 7, 8 (Solapur, Ahmednagar, Pune, Beed, Latur, Jalna, Parbhani, Dharashiv) | Kharif, Rabi (Maldandi M 35-1) | **ADVISORY ONLY** | None offline (Morphologically confused with Corn); Botanical fallback | Verified (MPKV Rahuri, VNMKV Parbhani) |
| **Pearl Millet / Bajra (बाजरी)** | *Pennisetum glaucum* | Zones 5, 6, 7 (Dhule, Jalgaon, Nashik, Ahmednagar, Beed, Aurangabad) | Kharif, Summer | **ADVISORY ONLY** | None offline; Botanical fallback | Verified (MPKV Dhule Bajra Station) |
| **Wheat (गहू)** | *Triticum aestivum* | Zones 4, 5, 6, 7, 8 (Pune, Satara, Nashik, Ahmednagar, Vidarbha) | Rabi | **ADVISORY ONLY** | PlantDoc Wheat Rust (Wild images) | Verified (MPKV, CIB&RC) |
| **Maize / Corn (मका)** | *Zea mays* | Zones 5, 6, 7 (Nashik, Jalgaon, Dhule, Aurangabad) | Kharif, Rabi | **FALLBACK SUPPORTED** | Stage 1 MobileNetV3 + PlantVillage ResNet (Common Rust, Gray Leaf Spot, Northern Blight) | Verified (MPKV, CIB&RC) |
| **Finger Millet / Ragi / Nachani (नाचणी)** | *Eleusine coracana* | Zones 1, 2, 3 (Thane, Palghar, Raigad, Ratnagiri, Western Ghats) | Kharif | **NOT SUPPORTED** | None | Partial |

### Category B: Pulses

| Crop (English / Marathi) | Botanical Name | Growing Zones & Major Districts | Sowing Season | Diagnostic Status | Vision Model Architecture | Treatment KB Availability |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| **Pigeonpea / Tur / Arhar (तूर)** | *Cajanus cajan* | Zones 7, 8, 9 (Latur, Nanded, Parbhani, Yavatmal, Amravati, Akola, Wardha) | Kharif | **ADVISORY ONLY** | None offline; Botanical fallback | Verified (PDKV, VNMKV, CIB&RC) |
| **Chickpea / Gram / Harbhara (हरभरा)** | *Cicer arietinum* | Zones 5, 6, 7, 8 (Pune, Ahmednagar, Solapur, Marathwada, Vidarbha) | Rabi | **ADVISORY ONLY** | None offline; NIPHM AESA diagnostic guide | Verified (MPKV, VNMKV, NIPHM) |
| **Green Gram / Moong (मूग)** | *Vigna radiata* | Zones 6, 7, 8 (Jalgaon, Dhule, Marathwada, Vidarbha) | Kharif, Summer | **NOT SUPPORTED** | None | Partial |
| **Black Gram / Urad (उडीद)** | *Vigna mungo* | Zones 7, 8, 9 (Nanded, Latur, Yavatmal, Buldhana) | Kharif | **NOT SUPPORTED** | None | Partial |

### Category C: Oilseeds

| Crop (English / Marathi) | Botanical Name | Growing Zones & Major Districts | Sowing Season | Diagnostic Status | Vision Model Architecture | Treatment KB Availability |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| **Soybean (सोयाबीन)** | *Glycine max* | Zones 7, 8, 9 (Kolhapur, Sangli, Latur, Nanded, Amravati, Yavatmal, Nagpur, Buldhana) | Kharif | **ADVISORY ONLY** | PlantDoc 'Soyabean leaf' (binary leaf detector only); PlantNet API | Verified (ICAR-IISR, PDKV, MPKV, CIB&RC) |
| **Groundnut / Peanut (भुईमूग)** | *Arachis hypogaea* | Zones 1, 4, 5, 6 (Kolhapur, Sangli, Satara, Dhule, Scarcity Zone) | Kharif, Summer | **ADVISORY ONLY** | YOLO localization validated; Dedicated classifier pending | Verified (MPKV, DBSKKV) |
| **Sunflower (सूर्यफूल)** | *Helianthus annuus* | Zones 6, 7 (Beed, Latur, Dharashiv, Solapur) | Kharif, Rabi | **NOT SUPPORTED** | None | Partial |
| **Safflower / Kardi (करडई)** | *Carthamus tinctorius* | Zones 6, 7 (Solapur, Marathwada Scarcity Zone) | Rabi | **NOT SUPPORTED** | None | Partial |
| **Sesame / Til (तीळ)** | *Sesamum indicum* | Zones 8, 9 (Vidarbha, Jalgaon) | Kharif, Summer | **NOT SUPPORTED** | None | Partial |

### Category D: Commercial & Cash Crops

| Crop (English / Marathi) | Botanical Name | Growing Zones & Major Districts | Sowing Season | Diagnostic Status | Vision Model Architecture | Treatment KB Availability |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| **Cotton (कापूस)** | *Gossypium hirsutum / G. arboreum* | Zones 6, 7, 8, 9 (Jalgaon, Dhule, Aurangabad, Jalna, Parbhani, Yavatmal, Wardha, Akola) | Kharif | **FULLY SUPPORTED** | Dedicated ResNet-50 Head (Bacterial blight, Curl virus, Fusarium wilt, Healthy) | Verified (CICR Nagpur, PDKV Akola, CIB&RC) |
| **Sugarcane (ऊस)** | *Saccharum officinarum* | Zones 4, 5, 6 (Kolhapur, Sangli, Satara, Pune, Ahmednagar, Solapur) | Adsali, Pre-seasonal, Suru | **FULLY SUPPORTED** *(with lesion safety guard)* | Dedicated ResNet-50 Head (Healthy, Red Rot, Red Rust) + Lesion override gate | Verified (MPKV Rahuri, VSI Pune, CIB&RC) |

### Category E: Fruits

| Crop (English / Marathi) | Botanical Name | Growing Zones & Major Districts | Sowing Season | Diagnostic Status | Vision Model Architecture | Treatment KB Availability |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| **Grapes (द्राक्ष)** | *Vitis vinifera* | Zones 5, 6 (Nashik, Sangli, Solapur, Pune) | Perennial (Pruning Oct/Apr) | **FALLBACK SUPPORTED** | Stage 1 + PlantVillage ResNet (Black Rot, Esca, Leaf Blight, Healthy) | Verified (NRC Grapes Pune, MPKV, CIB&RC) |
| **Pomegranate (डाळिंब)** | *Punica granatum* | Zones 5, 6, 7 (Solapur, Nashik, Ahmednagar, Sangli, Beed) | Bahar treatment (Mrug, Hasta, Ambe) | **ADVISORY ONLY** | NRC Pomegranate advisory; Vision model pending field set | Verified (NRC Pomegranate Solapur, MPKV) |
| **Banana (केळी)** | *Musa acuminata* | Zones 5, 6, 7, 8 (Jalgaon, Nanded, Parbhani, Pune, Solapur) | Perennial | **FALLBACK SUPPORTED** | Stage 1 + FVD Rotten/Healthy + YOLO Lesion localization | Verified (NRC Banana, MPKV Jalgaon Station) |
| **Mango (आंबा)** | *Mangifera indica* | Zones 1, 2, 4 (Ratnagiri, Sindhudurg, Raigad, Western Maharashtra) | Perennial | **FALLBACK SUPPORTED** | Stage 1 + FVD Rotten/Healthy | Verified (BSKKV Dapoli Alphonso PoP) |
| **Citrus / Santra & Mosambi (संत्रा / मोसंबी)** | *Citrus sinensis / C. reticulata* | Zones 7, 8 (Nagpur, Amravati, Wardha, Chhatrapati Sambhajinagar, Jalna) | Bahar treatment | **FALLBACK SUPPORTED** | Stage 1 + PlantVillage Citrus Greening (Haunglongbing) | Verified (CCRI Nagpur, PDKV, VNMKV) |
| **Custard Apple / Sitaphal (सीताफळ)** | *Annona squamosa* | Zones 6, 7 (Beed, Dharashiv, Solapur, Pune) | Kharif-Winter | **NOT SUPPORTED** | None | Partial |

### Category F: Vegetables

| Crop (English / Marathi) | Botanical Name | Growing Zones & Major Districts | Sowing Season | Diagnostic Status | Vision Model Architecture | Treatment KB Availability |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| **Tomato (टोमॅटो)** | *Solanum lycopersicum* | Zones 4, 5, 6 (Nashik, Pune, Ahmednagar, Satara, Solapur) | Kharif, Rabi, Summer | **FULLY SUPPORTED** | Dedicated ResNet-50 10-Class Head (Early Blight, Late Blight, Bacterial Spot, Septoria, TYLCV, etc.) | Verified (MPKV Rahuri, IIVR, CIB&RC) |
| **Potato (बटाटा)** | *Solanum tuberosum* | Zones 4, 5 (Pune - Khed/Manchar, Satara) | Rabi, Kharif | **FULLY SUPPORTED** | Dedicated ResNet-50 3-Class Head (Early Blight, Late Blight, Healthy) | Verified (CPRI, MPKV, CIB&RC) |
| **Chilli / Pepper (मिरची)** | *Capsicum annuum* | Zones 5, 6, 7, 8 (Nandurbar, Kolhapur, Nagpur, Solapur) | Kharif, Summer | **FULLY SUPPORTED** | Dedicated ResNet-50 2-Class Head (Bacterial Spot, Healthy) + YOLO | Verified (MPKV Rahuri, CIB&RC) |
| **Onion (कांदा)** | *Allium cepa* | Zones 5, 6 (Nashik, Ahmednagar, Pune, Solapur, Dhule) | Kharif, Rangada, Rabi | **ADVISORY ONLY** | DOGR Rajgurunagar advisory; Vision model pending field set | Verified (ICAR-DOGR Pune, MPKV) |
| **Garlic (लसूण)** | *Allium sativum* | Zones 5, 6 (Pune, Ahmednagar, Nashik) | Rabi | **ADVISORY ONLY** | Treatment KB verified; Vision pending | Verified (MPKV, CIB&RC) |
| **Brinjal / Eggplant (वांगी)** | *Solanum melongena* | Zones 4, 5, 6, 7 (Kolhapur, Pune, Ahmednagar, Jalgaon) | Annual | **ADVISORY ONLY** | Treatment KB verified; Vision pending | Verified (MPKV, CIB&RC) |
| **Okra / Bhendi (भेंडी)** | *Abelmoschus esculentus* | All Zones (Statewide peri-urban) | Kharif, Summer | **ADVISORY ONLY** | Treatment KB verified; Vision pending | Verified (MPKV, CIB&RC) |
| **Cauliflower (फ्लॉवर)** | *Brassica oleracea* | Zones 4, 5 (Pune, Nashik) | Kharif, Rabi | **NOT SUPPORTED** | YOLO localization only; Disease head absent | Partial |
| **Radish (मुळा)** | *Raphanus sativus* | Statewide | Year-round | **NOT SUPPORTED** | YOLO localization only; Disease head absent | Partial |

### Category G: Spices, Plantation, Flowers & Fodder

| Crop (English / Marathi) | Botanical Name | Growing Zones & Major Districts | Sowing Season | Diagnostic Status | Vision Model Architecture | Treatment KB Availability |
| :--- | :--- | :--- | :--- | :---: | :--- | :---: |
| **Turmeric (हळद)** | *Curcuma longa* | Zones 4, 5, 7, 8 (Sangli, Kolhapur, Nanded, Hingoli, Satara) | Kharif (May-June sowing) | **ADVISORY ONLY** | Treatment KB verified; Vision model pending field set | Verified (VNMKV, MPKV, IISR) |
| **Ginger (आले / अद्रक)** | *Zingiber officinale* | Zones 4, 5, 7 (Satara, Pune, Chhatrapati Sambhajinagar) | Kharif | **ADVISORY ONLY** | Treatment KB verified; Vision model pending field set | Verified (MPKV, IISR, CIB&RC) |
| **Coriander (कोथिंबीर)** | *Coriandrum sativum* | Statewide | Year-round | **NOT SUPPORTED** | None | Partial |
| **Coconut (नारळ)** | *Cocos nucifera* | Zones 1, 2 (Ratnagiri, Sindhudurg, Raigad, Thane) | Perennial | **NOT SUPPORTED** | None | Partial (BSKKV) |
| **Cashewnut (काजू)** | *Anacardium occidentale* | Zones 1, 2 (Sindhudurg, Ratnagiri) | Perennial | **NOT SUPPORTED** | None | Partial (BSKKV Vengurla) |
| **Arecanut (सुपारी)** | *Areca catechu* | Zones 1, 2 (Konkan coastal belt) | Perennial | **NOT SUPPORTED** | None | Partial (BSKKV) |
| **Betelvine (नागवेल / पान)** | *Piper betle* | Zones 4, 5 (Sangli - Miraj, Pune) | Perennial | **NOT SUPPORTED** | None | Partial |
| **Marigold (झेंडू)** | *Tagetes erecta* | Pune, Nashik, Ahmednagar, Satara | Kharif, Festival | **NOT SUPPORTED** | None | Partial |
| **Rose (गुलाब)** | *Rosa spp.* | Pune (Talegaon), Nashik | Polyhouse / Field | **NOT SUPPORTED** | None | Partial |
| **Chrysanthemum (शेवंती)** | *Chrysanthemum indicum* | Ahmednagar, Pune, Solapur | Kharif-Rabi | **NOT SUPPORTED** | None | Partial |
| **Lucerne / Alfalfa (लसूण घास)** | *Medicago sativa* | Western Maharashtra Dairy Belt | Rabi / Multi-cut | **NOT SUPPORTED** | None | Partial (MPKV Rahuri) |
| **Hybrid Napier / Jaywant (नेपिअर)**| *Pennisetum purpureum x P. glaucum*| Statewide dairy clusters | Perennial multi-cut | **NOT SUPPORTED** | None | Partial (MPKV Rahuri) |

---

## 4. Key Architectural Bottlenecks Discovered

1. **Stage 1 Crop Identification Class Imbalance & Omission**:
   - The Stage 1 MobileNetV3 backbone was trained on only 12 classes: `Tomato, Potato, Pepper, Rice, Banana, Corn, Grape, Mango, Orange, Apple, other_crop, non_plant_ood`.
   - **Major Maharashtra economic drivers—Soybean (4.6M ha), Cotton (4.2M ha), Sugarcane (1.4M ha), Jowar (1.8M ha), Tur (1.3M ha), and Onion (0.6M ha)—are completely absent from Stage 1!**
   - As a consequence, unguided uploads of Sorghum are forced into Corn (*Poaceae* lookalike) or Rice, Soybean is forced into `other_crop` or low confidence, and Cotton/Sugarcane fail Stage 1 unless the user explicitly selects the crop.

2. **Dataset Domain Shift & Lab-Versus-Wild Gap**:
   - The Stage 2 Tomato, Potato, and Pepper models were trained predominantly on PlantVillage cut leaves photographed on gray/black studio backgrounds.
   - When real-field photographs with soil, fingers, natural sunlight, or multiple leaves are uploaded (such as the user's Tomato curling image), softmax confidence degrades from $>95\%$ in studio images down to $30\% - 45\%$.

3. **Sugarcane Red Rot False-Negative Failure**:
   - The Sugarcane Stage 2 model (`stage2_disease/sugarcane/v1/best_model.pt`) was trained on a small dataset (427 Healthy vs 437 Unhealthy).
   - In field photos where 90% of the blade is green vegetative tissue and only the midrib displays the characteristic red rot lesion, the global average pooling layer in ResNet-50 is dominated by the green tissue background, resulting in a dangerous **72%–76% "Healthy Leaf" false negative**.

4. **External API Latency & Network Vulnerability**:
   - Google Gemini Multimodal Vision API calls frequently exceed the 6-second timeout when network latency spikes, throwing `Read timed out`.
   - PlantNet API returns HTTP 404 on close-up macro foliar disease lesions.
   - Consequently, the system frequently falls back to local models where crop coverage is restricted.

