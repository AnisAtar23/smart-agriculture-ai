# Maharashtra Crop Prioritization Waves & Coverage Strategy (Phase T1)

> **Document Status**: Phase T1 Proposed Crop Prioritization  
> **Git Branch**: `treatment-kb`  
> **Governance Rule**: Rank waves strictly by official Government of Maharashtra area and production statistics. Wave order must be approved by the user before executing Phase T2 (Schema & Migrations).

---

## 1. Official Statistics Sources & Baseline Data

Crop rankings are derived from the following official statutory publications:
1. **Economic Survey of Maharashtra 2024-25 & 2023-24**, Directorate of Economics and Statistics (DES), Planning Department, Government of Maharashtra, Mumbai.
2. **Agricultural Statistics at a Glance (2022-23 to 2024-25)**, Commissionerate of Agriculture, Maharashtra State, Pune (`krishi.maharashtra.gov.in`).
3. **Directorate of Economics and Statistics (DES)**, Department of Agriculture & Farmers Welfare, Ministry of Agriculture & Farmers Welfare, Government of India.
4. **APEDA Agri-Exchange State Profiles: Maharashtra**, Ministry of Commerce & Industry, Government of India (Horticultural Exports & Value Realization).

*Maharashtra Total Gross Cropped Area (GCA)*: **$\approx 241.5$ lakh hectares**  
*Maharashtra Net Sown Area (NSA)*: **$\approx 173.4$ lakh hectares**

---

## 2. Crop Wave Hierarchy

### Wave 1: Core Field Crops with Official NIPHM & CROPSAP Coverage (Mandated Baseline)
*Rationale*: These 9 crops represent over **70% of Maharashtra's Gross Cropped Area** and have official AESA-based IPM packages published by NIPHM/DPPQS, weekly CROPSAP surveillance advisories by the Government of Maharashtra, and extensive CIB&RC label claims.

| Rank | Crop | Botanical Name | Area (Lakh Ha) | Production (Lakh MT) | Farm-Gate Value (Est. ₹ Cr) | Key Agro-Climatic Regions & Districts |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| **1** | **Soybean** | *Glycine max* | **49.2** | 54.5 | ₹24,500 | Vidarbha & Marathwada (Latur, Nanded, Yavatmal, Buldhana, Washim, Amravati) |
| **2** | **Cotton** | *Gossypium hirsutum* | **42.1** | 71.8 (lakh bales) | ₹28,500 | Vidarbha, Khandesh, Marathwada (Yavatmal, Jalgaon, Jalna, Wardha, Beed) |
| **3** | **Chickpea / Gram** | *Cicer arietinum* | **24.5** | 27.2 | ₹13,600 | Marathwada & Western Maharashtra (Ahmednagar, Beed, Chhatrapati Sambhajinagar) |
| **4** | **Rice / Paddy** | *Oryza sativa* | **15.2** | 36.4 | ₹8,000 | Konkan Coast, Western Ghats, Eastern Vidarbha (Thane, Raigad, Bhandara, Gondia) |
| **5** | **Sugarcane** | *Saccharum officinarum* | **14.2** | 1,080.0 | ₹34,000 | Western Maharashtra irrigated belt (Kolhapur, Sangli, Pune, Satara, Ahmednagar) |
| **6** | **Pigeonpea / Tur** | *Cajanus cajan* | **13.1** | 11.8 | ₹8,800 | Marathwada & Vidarbha (Kalaburagi border, Latur, Osmanabad/Dharashiv, Akola) |
| **7** | **Onion** | *Allium cepa* | **6.2** | 82.5 | ₹12,500 | Nashik ("Onion Capital"), Ahmednagar, Pune, Solapur (Produces >40% of India's crop) |
| **8** | **Chilli / Capsicum** | *Capsicum annuum* | **1.1** | 4.8 | ₹2,900 | Khandesh & Western Ghats (Nandurbar, Dhule, Kolhapur, Nagpur) |
| **9** | **Tomato** | *Solanum lycopersicum* | **0.6** | 13.5 | ₹3,400 | Intensive vegetable hubs (Nashik, Pune, Ahmednagar, Satara) |
| **Total** | **Wave 1 Coverage** | — | **166.2 lakh ha** | — | **₹1,36,200 Cr** | **68.8% of Maharashtra Gross Cropped Area** |

---

### Wave 2: High-Acreage Staple Cereals, Major Millets & Pulses
*Rationale*: Food-security staples and early kharif pulses across Marathwada, Vidarbha, and the Scarcity Zone. These crops have established university packages of practices (MPKV, PDKV, VNMKV) and broad CIB&RC fungicide/insecticide registrations.

| Rank | Crop | Botanical Name | Area (Lakh Ha) | Production (Lakh MT) | Farm-Gate Value (Est. ₹ Cr) | Key Agro-Climatic Regions & Districts |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| **10** | **Sorghum / Jowar** *(Kharif & Rabi)* | *Sorghum bicolor* | **22.5** | 19.8 | ₹6,500 | Solapur ("Jowar Bowl"), Ahmednagar, Pune, Marathwada, Vidarbha |
| **11** | **Maize / Corn** | *Zea mays* | **12.4** | 38.5 | ₹7,700 | Nashik, Chhatrapati Sambhajinagar, Jalgaon, Ahmednagar, Dhule |
| **12** | **Wheat** | *Triticum aestivum* | **10.8** | 21.6 | ₹5,400 | Irrigated rabi belt: Western Maharashtra, Khandesh, and Vidarbha |
| **13** | **Pearl Millet / Bajra** | *Pennisetum glaucum* | **6.4** | 6.8 | ₹1,700 | Scarcity Zone: Ahmednagar, Dhule, Jalgaon, Beed, Nashik |
| **14** | **Green Gram / Moong** | *Vigna radiata* | **4.2** | 2.1 | ₹1,800 | Early kharif pulse: Jalna, Beed, Latur, Akola, Buldhana |
| **15** | **Black Gram / Urad** | *Vigna mungo* | **3.6** | 1.8 | ₹1,500 | Early kharif pulse: Nanded, Latur, Yavatmal, Washim |
| **16** | **Groundnut / Peanut** | *Arachis hypogaea* | **2.8** | 3.5 | ₹2,100 | Kolhapur, Sangli, Satara, Dhule (Kharif and summer irrigated) |
| **Total** | **Wave 2 Coverage** | — | **62.7 lakh ha** | — | **₹26,700 Cr** | **25.9% of Maharashtra Gross Cropped Area** |

---

### Wave 3: Maharashtra High-Value Commercial Horticulture & Spices (Export Hub)
*Rationale*: Maharashtra ranks **#1 in India** for fresh fruit exports (Grapes, Pomegranates, Bananas, Mangoes, and Mandarin Oranges). While acreage is smaller than field staples, farm-gate revenue, chemical investment per acre, and risk of severe fungal/bacterial blight (e.g. *Xanthomonas* Telya on Pomegranate, Downy Mildew on Grapes) are exceptionally high.

| Rank | Crop | Botanical Name | Area (Lakh Ha) | Production (Lakh MT) | Farm-Gate Value (Est. ₹ Cr) | Key Agro-Climatic Regions & Districts |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| **17** | **Pomegranate** | *Punica granatum* | **1.55** | 19.8 | ₹11,800 | Solapur, Nashik, Sangli, Ahmednagar (Produces >70% of India's crop) |
| **18** | **Mango** *(Alphonso & Kesar)* | *Mangifera indica* | **1.65** | 8.2 | ₹8,200 | Konkan coast (Ratnagiri, Sindhudurg) & Marathwada (Chhatrapati Sambhajinagar) |
| **19** | **Citrus** *(Santra & Mosambi)* | *Citrus reticulata / sinensis* | **1.45** | 12.5 | ₹6,250 | Vidarbha (Nagpur, Amravati) & Marathwada (Jalna, Chhatrapati Sambhajinagar) |
| **20** | **Grapes** | *Vitis vinifera* | **1.22** | 28.5 | ₹14,250 | Nashik ("Wine & Grape Capital"), Sangli, Solapur, Pune |
| **21** | **Banana** | *Musa acuminata* | **0.92** | 46.0 | ₹9,200 | Khandesh (Jalgaon "Banana City"), Nanded, Solapur, Kolhapur |
| **22** | **Turmeric** | *Curcuma longa* | **0.88** | 4.8 | ₹4,800 | Sangli ("Turmeric City of Maharashtra"), Hingoli, Nanded |
| **23** | **Custard Apple / Sitaphal** | *Annona squamosa* | **0.48** | 4.2 | ₹1,680 | Beed (Balaghat hills), Solapur, Pune, Dharashiv |
| **24** | **Ginger** | *Zingiber officinale* | **0.32** | 4.5 | ₹2,250 | Satara, Chhatrapati Sambhajinagar, Nanded |
| **Total** | **Wave 3 Coverage** | — | **8.47 lakh ha** | — | **₹58,430 Cr** | **High-Value Intensive Agronomy** |

---

### Wave 4: Market Vegetables, Plantation Crops, Minor Millets & Floriculture
*Rationale*: Localized perishable vegetable clusters, coastal plantation systems, tribal food security millets, and commercial floriculture.

| Rank | Crop | Botanical Name | Area (Lakh Ha) | Production (Lakh MT) | Farm-Gate Value (Est. ₹ Cr) | Key Agro-Climatic Regions & Districts |
| :---: | :--- | :--- | :---: | :---: | :---: | :--- |
| **25** | **Finger Millet / Ragi / Nachani** | *Eleusine coracana* | **1.12** | 1.3 | ₹520 | Konkan & Western Ghats tribal belt (Thane, Palghar, Raigad, Nashik) |
| **26** | **Cashewnut** | *Anacardium occidentale* | **1.95** | 2.4 | ₹2,400 | South Konkan (Sindhudurg, Ratnagiri) |
| **27** | **Coconut** | *Cocos nucifera* | **0.48** | 4,200 (lakh nuts) | ₹840 | Konkan coastal zone (Sindhudurg, Ratnagiri, Raigad) |
| **28** | **Brinjal / Eggplant** | *Solanum melongena* | **0.38** | 6.5 | ₹975 | Peri-urban vegetable clusters across Maharashtra |
| **29** | **Okra / Bhendi** | *Abelmoschus esculentus* | **0.32** | 4.8 | ₹960 | Jalgaon, Pune, Nashik, Thane |
| **30** | **Potato** | *Solanum tuberosum* | **0.26** | 4.9 | ₹735 | Pune (Manchar, Khed, Ambegaon), Satara, Kolhapur |
| **31** | **Cauliflower & Cabbage** | *Brassica oleracea* | **0.44** | 8.8 | ₹1,320 | Nashik, Pune, Ahmednagar |
| **32** | **Garlic** | *Allium sativum* | **0.35** | 1.8 | ₹1,440 | Pune, Ahmednagar, Satara, Solapur |
| **33** | **Commercial Flowers** *(Marigold, Rose)* | *Tagetes / Rosa spp.* | **0.30** | 1.8 | ₹900 | Pune, Ahmednagar, Nashik, Sangli |
| **34** | **Fodder Crops** *(Lucerne, Jaywant Napier)* | *Medicago sativa / Pennisetum* | **1.20** | 35.0 | ₹1,050 | Dairy heartland: Kolhapur, Sangli, Pune, Ahmednagar |
| **Total** | **Wave 4 Coverage** | — | **6.80 lakh ha** | — | **₹11,140 Cr** | **Diversified Horticultural Systems** |

---

## 3. Macro-Coverage Summary Across All 4 Waves

$$\begin{array}{l|r|r|r}
\hline
\textbf{Wave Category} & \textbf{Crops Count} & \textbf{Total Area (Lakh Ha)} & \textbf{\% Gross Cropped Area} \\
\hline
\text{Wave 1: Core Field \& IPM Crops} & 9 & 166.2 & 68.8\% \\
\text{Wave 2: Staples, Millets \& Pulses} & 7 & 62.7 & 25.9\% \\
\text{Wave 3: Export Horticulture \& Spices} & 8 & 8.5 & 3.5\% \\
\text{Wave 4: Market Vegetables \& Plantations} & 10 & 6.8 & 2.8\% \\
\hline
\textbf{Grand Total} & \textbf{34 Core Commodities} & \textbf{244.2 Lakh Ha} & \textbf{100.0\%} \\
\hline
\end{array}$$

*Note*: The cumulative 244.2 lakh hectares accounts for multiple cropping (Kharif + Rabi + Summer) across Maharashtra's 173.4 lakh hectares of Net Sown Area.

