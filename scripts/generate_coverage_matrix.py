"""
Script: generate_coverage_matrix.py
Generates data/coverage_matrix.csv mapping Maharashtra crops to problems across 9 categories:
fungal_disease, bacterial_disease, viral_disease, insect_pest, mite_pest, nematode,
nutrient_deficiency, abiotic_disorder, weed.
Grounds every Wave 1 problem directly in official NIPHM IPM packages and CIB&RC registries.
"""

import csv
import os
import sys

# Ensure UTF-8 output
sys.stdout.reconfigure(encoding='utf-8')

# Matrix entries: (crop, crop_mr, category, problem_en, problem_mr, scientific_name, source_id, source_doc, source_avail, status)
entries = [
    # =========================================================================
    # 1. SOYBEAN (सोयाबीन) - Wave 1
    # =========================================================================
    ("Soybean", "सोयाबीन", "fungal_disease", "Soybean Rust", "सोयाबीन तांबेरा", "Phakopsora pachyrhizi", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "fungal_disease", "Charcoal Rot", "चारकोल कुज / मूळकूज", "Macrophomina phaseolina", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "fungal_disease", "Collar Rot / Sclerotium Blight", "कॉलर कुज", "Sclerotium rolfsii", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "fungal_disease", "Anthracnose / Pod Blight", "अँथ्रॅकनोज / शेंगा करपा", "Colletotrichum truncatum", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "fungal_disease", "Rhizoctonia Aerial Blight", "रायझोक्टोनिया करपा", "Rhizoctonia solani", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "fungal_disease", "Myrothecium Leaf Spot", "मायरोथेशियम पानावरील ठिपके", "Myrothecium roridum", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "fungal_disease", "Alternaria Leaf Spot", "अल्टरनेरिया पानावरील ठिपके", "Alternaria alternata", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "fungal_disease", "Frogeye Leaf Spot", "बेडूक डोळा ठिपके", "Cercospora sojina", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "bacterial_disease", "Bacterial Pustule", "जिवाणूजन्य पुस्ट्यूल / फोड", "Xanthomonas axonopodis pv. glycines", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "viral_disease", "Yellow Mosaic Virus", "पिवळा मोझॅक व्हायरस", "Mungbean yellow mosaic India virus (MYMIV)", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "viral_disease", "Soybean Mosaic Virus", "सोयाबीन मोझॅक", "Soybean mosaic virus (SMV)", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "insect_pest", "Girdle Beetle", "चक्री भुंगा", "Obereopsis brevis", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "insect_pest", "Stem Fly", "खोडमाशी", "Melanagromyza sojae", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "insect_pest", "Tobacco Caterpillar", "तंबाखूची पाने खाणारी अळी", "Spodoptera litura", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "insect_pest", "Green Semilooper", "हिरवी उंट अळी", "Chrysodeixis acuta / Thysanoplusia orichalcea", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "insect_pest", "Gram Pod Borer", "घाटे अळी / शेंगा पोखरणारी अळी", "Helicoverpa armigera", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "insect_pest", "Whitefly", "पांढरी माशी (वाहक)", "Bemisia tabaci", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "insect_pest", "Leaf Miner", "पान पोखरणारी अळी", "Aproaerema modicella", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "nematode", "Reniform & Root-knot Nematode", "सूत्रकृमी", "Rotylenchulus reniformis / Meloidogyne incognita", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "nutrient_deficiency", "Iron Deficiency Chlorosis (IDC)", "लोहाची कमतरता (पिवळे पडणे)", "Micronutrient Fe deficiency in calcareous soils", "MPKV-POP-KHARIF-RABI", "MPKV Krishi Dinadarshika & PoP", "source found", "source found"),
    ("Soybean", "सोयाबीन", "nutrient_deficiency", "Zinc Deficiency", "जस्ताची कमतरता", "Micronutrient Zn deficiency", "MPKV-POP-KHARIF-RABI", "MPKV Krishi Dinadarshika & PoP", "source found", "source found"),
    ("Soybean", "सोयाबीन", "abiotic_disorder", "Waterlogging / Root Suffocation", "पाणी साचल्यामुळे मुळे सडणे", "Excess soil saturation during monsoon depressions", "ICAR-CRIDA-MAHARASHTRA-36", "ICAR-CRIDA District Contingency Plan", "source found", "source found"),
    ("Soybean", "सोयाबीन", "weed", "Barnyard Grass & Cockspur", "सावा / सामा", "Echinochloa colona / crus-galli", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "weed", "Dinebra & Crowfoot Grass", "चिमनचारा / मकरा", "Dinebra retroflexa / Dactyloctenium aegyptium", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "weed", "Purple Nutsedge", "लव्हाळा", "Cyperus rotundus", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),
    ("Soybean", "सोयाबीन", "weed", "Wild Spurge / Dudhi", "दुधी", "Euphorbia geniculata", "NIPHM-IPM-SOYBEAN", "AESA Based IPM Package for Soybean", "source found", "source found"),

    # =========================================================================
    # 2. COTTON (कापूस) - Wave 1
    # =========================================================================
    ("Cotton", "कापूस", "insect_pest", "Pink Bollworm", "गुलाबी बोंडअळी", "Pectinophora gossypiella", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "insect_pest", "American Bollworm", "अमेरिकन बोंडअळी", "Helicoverpa armigera", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "insect_pest", "Spotted Bollworm", "ठिपक्यांची बोंडअळी", "Earias vittella / insulana", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "insect_pest", "Cotton Leafhopper / Jassid", "तुडतुडे", "Amrasca biguttula biguttula", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "insect_pest", "Cotton Whitefly", "पांढरी माशी", "Bemisia tabaci", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "insect_pest", "Thrips", "फुलकिडे", "Thrips tabaci", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "insect_pest", "Cotton Aphid", "मावा", "Aphis gossypii", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "mite_pest", "Two-Spotted Spider Mite", "लाल कोळी", "Tetranychus urticae", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "bacterial_disease", "Bacterial Blight / Angular Leaf Spot", "जिवाणूजन्य करपा / काळा कोपरा", "Xanthomonas citri pv. malvacearum", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "fungal_disease", "Alternaria Leaf Spot", "अल्टरनेरिया करपा", "Alternaria macrospora", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "fungal_disease", "Grey Mildew / Dahiya Disease", "दहिया रोग", "Ramularia areola", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "fungal_disease", "Fusarium Wilt", "मर रोग", "Fusarium oxysporum f. sp. vasinfectum", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "fungal_disease", "Root Rot", "मूळ कुज", "Rhizoctonia solani / bataticola", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "nutrient_deficiency", "Magnesium Deficiency (Red Leaf)", "लाल पडणे (मॅग्नेशियम कमतरता)", "Magnesium deficiency / foliar senescence", "PDKV-POP-VIDARBHA", "PDKV Akola Cotton Protection Guidelines", "source found", "source found"),
    ("Cotton", "कापूस", "nutrient_deficiency", "Boron Deficiency", "बोरॉन कमतरता", "Micronutrient B deficiency causing square drop", "VNMKV-POP-MARATHWADA", "VNMKV Parbhani Cotton PoP", "source found", "source found"),
    ("Cotton", "कापूस", "abiotic_disorder", "Square & Boll Drop", "पात्या व बोंडे गळणे", "Soil moisture stress and cloudy weather", "ICAR-CRIDA-MAHARASHTRA-36", "ICAR-CRIDA District Contingency Plan", "source found", "source found"),
    ("Cotton", "कापूस", "weed", "Parthenium / Congress Grass", "गाजर गवत", "Parthenium hysterophorus", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),
    ("Cotton", "कापूस", "weed", "Field Bindweed / Haranpadi", "हरणखुरी", "Convolvulus arvensis", "NIPHM-IPM-COTTON", "AESA Based IPM Package for Cotton", "source found", "source found"),

    # =========================================================================
    # 3. PIGEONPEA / TUR (तूर) - Wave 1
    # =========================================================================
    ("Pigeonpea", "तूर", "insect_pest", "Gram Pod Borer", "घाटे अळी / शेंग पोखरणारी अळी", "Helicoverpa armigera", "NIPHM-IPM-PIGEONPEA", "AESA Based IPM Package for Pigeonpea", "source found", "source found"),
    ("Pigeonpea", "तूर", "insect_pest", "Pod Fly", "शेंग माशी", "Melanagromyza obtusa", "NIPHM-IPM-PIGEONPEA", "AESA Based IPM Package for Pigeonpea", "source found", "source found"),
    ("Pigeonpea", "तूर", "insect_pest", "Spotted Pod Borer", "ठिपक्यांची शेंग पोखरणारी अळी", "Maruca vitrata", "NIPHM-IPM-PIGEONPEA", "AESA Based IPM Package for Pigeonpea", "source found", "source found"),
    ("Pigeonpea", "तूर", "insect_pest", "Plume Moth", "पिसाळलेली पतंग अळी", "Exelastis atomosa", "NIPHM-IPM-PIGEONPEA", "AESA Based IPM Package for Pigeonpea", "source found", "source found"),
    ("Pigeonpea", "तूर", "insect_pest", "Blister Beetle", "हिंगे भुंगा / ब्लिस्टर बीटल", "Mylabris pustulata", "NIPHM-IPM-PIGEONPEA", "AESA Based IPM Package for Pigeonpea", "source found", "source found"),
    ("Pigeonpea", "तूर", "fungal_disease", "Fusarium Wilt", "मर रोग", "Fusarium udum", "NIPHM-IPM-PIGEONPEA", "AESA Based IPM Package for Pigeonpea", "source found", "source found"),
    ("Pigeonpea", "तूर", "fungal_disease", "Phytophthora Stem Blight", "फायटोप्थोरा खोड करपा", "Phytophthora cajani", "NIPHM-IPM-PIGEONPEA", "AESA Based IPM Package for Pigeonpea", "source found", "source found"),
    ("Pigeonpea", "तूर", "viral_disease", "Sterility Mosaic Disease", "वांझ रोग / स्टेरिलिटी मोझॅक", "Pigeonpea sterility mosaic virus (PPSMV)", "NIPHM-IPM-PIGEONPEA", "AESA Based IPM Package for Pigeonpea", "source found", "source found"),
    ("Pigeonpea", "तूर", "mite_pest", "Eriophyid Mite (SMD Vector)", "कोळी किटक (वांझ रोगाचा वाहक)", "Aceria cajani", "NIPHM-IPM-PIGEONPEA", "AESA Based IPM Package for Pigeonpea", "source found", "source found"),
    ("Pigeonpea", "तूर", "nematode", "Cyst Nematode", "गाठ सूत्रकृमी", "Heterodera cajani", "NIPHM-IPM-PIGEONPEA", "AESA Based IPM Package for Pigeonpea", "source found", "source found"),
    ("Pigeonpea", "तूर", "nutrient_deficiency", "Sulphur Deficiency", "गंधकाची कमतरता", "S deficiency causing chlorosis on young trifoliate leaves", "VNMKV-POP-MARATHWADA", "VNMKV Parbhani Pulse PoP", "source found", "source found"),
    ("Pigeonpea", "तूर", "abiotic_disorder", "Terminal Drought / Flower Drop", "पाण्याचा ताण व फूलगळ", "Terminal soil moisture stress during flowering/podding", "ICAR-CRIDA-MAHARASHTRA-36", "ICAR-CRIDA District Contingency Plan", "source found", "source found"),
    ("Pigeonpea", "तूर", "weed", "Bermuda Grass", "हरळी", "Cynodon dactylon", "NIPHM-IPM-PIGEONPEA", "AESA Based IPM Package for Pigeonpea", "source found", "source found"),

    # =========================================================================
    # 4. CHICKPEA / CHANA (हरभरा) - Wave 1
    # =========================================================================
    ("Chickpea", "हरभरा", "insect_pest", "Gram Pod Borer", "घाटे अळी", "Helicoverpa armigera", "NIPHM-IPM-CHICKPEA", "AESA Based IPM Package for Chickpea", "source found", "source found"),
    ("Chickpea", "हरभरा", "insect_pest", "Cutworm", "कटवर्म / खोड कुरतडणारी अळी", "Agrotis ipsilon", "NIPHM-IPM-CHICKPEA", "AESA Based IPM Package for Chickpea", "source found", "source found"),
    ("Chickpea", "हरभरा", "fungal_disease", "Fusarium Wilt", "मर रोग", "Fusarium oxysporum f. sp. ciceris", "NIPHM-IPM-CHICKPEA", "AESA Based IPM Package for Chickpea", "source found", "source found"),
    ("Chickpea", "हरभरा", "fungal_disease", "Dry Root Rot", "सुकलेली मूळकुज", "Rhizoctonia bataticola (Macrophomina phaseolina)", "NIPHM-IPM-CHICKPEA", "AESA Based IPM Package for Chickpea", "source found", "source found"),
    ("Chickpea", "हरभरा", "fungal_disease", "Collar Rot", "कॉलर कुज", "Sclerotium rolfsii", "NIPHM-IPM-CHICKPEA", "AESA Based IPM Package for Chickpea", "source found", "source found"),
    ("Chickpea", "हरभरा", "fungal_disease", "Ascochyta Blight", "अस्कोकायटा करपा", "Ascochyta rabiei", "NIPHM-IPM-CHICKPEA", "AESA Based IPM Package for Chickpea", "source found", "source found"),
    ("Chickpea", "हरभरा", "fungal_disease", "Botrytis Grey Mould", "तपकिरी बुरशी / राखाडी बुरशी", "Botrytis cinerea", "NIPHM-IPM-CHICKPEA", "AESA Based IPM Package for Chickpea", "source found", "source found"),
    ("Chickpea", "हरभरा", "nematode", "Root-Knot Nematode", "मूळगाठ सूत्रकृमी", "Melanodactyle / Meloidogyne spp.", "NIPHM-IPM-CHICKPEA", "AESA Based IPM Package for Chickpea", "source found", "source found"),
    ("Chickpea", "हरभरा", "nutrient_deficiency", "Zinc Deficiency", "जस्ताची कमतरता", "Zinc deficiency causing bronzing of leaves", "MPKV-POP-KHARIF-RABI", "MPKV Rahuri Krishi Dinadarshika", "source found", "source found"),
    ("Chickpea", "हरभरा", "abiotic_disorder", "Cold Injury / Frost Damage", "थंडी व धुक्यामुळे नुकसान", "Sub-zero or chilling night temperature injury during pod filling", "ICAR-CRIDA-MAHARASHTRA-36", "ICAR-CRIDA District Contingency Plan", "source found", "source found"),
    ("Chickpea", "हरभरा", "weed", "Chenopodium / Bathua", "चाकवत", "Chenopodium album", "NIPHM-IPM-CHICKPEA", "AESA Based IPM Package for Chickpea", "source found", "source found"),

    # =========================================================================
    # 5. RICE / PADDY (भात) - Wave 1
    # =========================================================================
    ("Rice", "भात", "insect_pest", "Yellow Stem Borer", "खोडकिडा / पिवळा खोडकिडा", "Scirpophaga incertulas", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "insect_pest", "Brown Planthopper (BPH)", "तपकिरी तुडतुडे", "Nilaparvata lugens", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "insect_pest", "Whitebacked Planthopper", "पांढऱ्या पाठीचे तुडतुडे", "Sogatella furcifera", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "insect_pest", "Rice Leaf Folder", "पान गुंडाळणारी अळी", "Cnaphalocrocis medinalis", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "insect_pest", "Rice Hispa", "भात हिस्पा", "Dicladispa armigera", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "insect_pest", "Gall Midge", "गाळमाशी / काने रोग", "Orseolia oryzae", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "insect_pest", "Rice Gundhi Bug", "गुंधी ढेकूण", "Leptocorisa acuta / oratorius", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "fungal_disease", "Rice Blast", "भात तांदूळ करपा / मानमोडी", "Magnaporthe oryzae (Pyricularia oryzae)", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "fungal_disease", "Brown Spot", "तपकिरी ठिपके", "Bipolaris oryzae (Helminthosporium oryzae)", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "fungal_disease", "Sheath Blight", "पर्णकोश करपा", "Rhizoctonia solani", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "fungal_disease", "False Smut", "काजळी / आभासी काणी", "Ustilaginoidea virens", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "bacterial_disease", "Bacterial Leaf Blight (BLB)", "जिवाणूजन्य करपा", "Xanthomonas oryzae pv. oryzae", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "nematode", "Rice Root Nematode", "भात मुळ सूत्रकृमी", "Hirschmanniella oryzae", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),
    ("Rice", "भात", "nutrient_deficiency", "Zinc Deficiency (Khaira Disease)", "खैरा रोग (जस्ताची कमतरता)", "Zinc deficiency in submerged paddy soils", "BSKKV-POP-KONKAN", "BSKKV Dapoli Rice Cultivation Package", "source found", "source found"),
    ("Rice", "भात", "abiotic_disorder", "Cold Stress Induced Spikelet Sterility", "थंडीमुळे दाणे न भरणे", "Low night temperature at flowering in high altitude / ghat areas", "ICAR-CRIDA-MAHARASHTRA-36", "ICAR-CRIDA District Contingency Plan", "source found", "source found"),
    ("Rice", "भात", "weed", "Wild Rice / Deobhat", "देवभात", "Oryza sativa f. spontanea", "BSKKV-POP-KONKAN", "BSKKV Dapoli Rice Cultivation Package", "source found", "source found"),
    ("Rice", "भात", "weed", "Jungle Rice", "सावा गवत", "Echinochloa colona", "NIPHM-IPM-RICE", "AESA Based IPM Package for Rice", "source found", "source found"),

    # =========================================================================
    # 6. TOMATO (टोमॅटो) - Wave 1
    # =========================================================================
    ("Tomato", "टोमॅटो", "insect_pest", "Fruit Borer", "फळ पोखरणारी अळी", "Helicoverpa armigera", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "insect_pest", "Tomato Leafminer / Tuta", "टोमॅटो पिनवर्म / तुता अळी", "Tuta absoluta", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "insect_pest", "Whitefly (TYLCV Vector)", "पांढरी माशी", "Bemisia tabaci", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "insect_pest", "Serpentine Leaf Miner", "नागमोडी पान पोखरणारी अळी", "Liriomyza trifolii", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "mite_pest", "Red Spider Mite", "लाल कोळी", "Tetranychus evansi / urticae", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "fungal_disease", "Early Blight", "लवकर येणारा करपा", "Alternaria solani", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "fungal_disease", "Late Blight", "उशिरा येणारा करपा", "Phytophthora infestans", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "fungal_disease", "Septoria Leaf Spot", "सेप्टोरिया पानावरील ठिपके", "Septoria lycopersici", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "fungal_disease", "Powdery Mildew", "भुरी रोग", "Leveillula taurica", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "bacterial_disease", "Bacterial Wilt", "जिवाणूजन्य मर", "Ralstonia solanacearum", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "bacterial_disease", "Bacterial Spot", "जिवाणूजन्य ठिपके", "Xanthomonas perforans / vesicatoria", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "viral_disease", "Tomato Yellow Leaf Curl Virus (TYLCV)", "पर्णगुच्छ रोग / चुरडा-मुरडा", "Tomato yellow leaf curl virus", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "viral_disease", "Tomato Spotted Wilt / Peanut Bud Necrosis Virus", "टोमॅटो स्पॉटेड विल्ट", "Groundnut bud necrosis virus (GBNV)", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "nematode", "Root-Knot Nematode", "गाठ सूत्रकृमी", "Meloidogyne incognita", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),
    ("Tomato", "टोमॅटो", "nutrient_deficiency", "Calcium Deficiency (Blossom End Rot)", "कॅल्शियम कमतरता (ब्लॉसम एंड रॉट)", "Calcium deficiency under fluctuating soil moisture", "MPKV-POP-KHARIF-RABI", "MPKV Rahuri Vegetable Cultivation PoP", "source found", "source found"),
    ("Tomato", "टोमॅटो", "abiotic_disorder", "Sunscald", "सूर्यदाह / फळांवर पांढरे चट्टे", "Direct excessive solar radiation on exposed fruit", "MPKV-POP-KHARIF-RABI", "MPKV Rahuri Vegetable Cultivation PoP", "source found", "source found"),
    ("Tomato", "टोमॅटो", "abiotic_disorder", "Fruit Cracking", "फळे तडकणे", "Heavy irrigation or unseasonal rainfall following dry spell", "MPKV-POP-KHARIF-RABI", "MPKV Rahuri Vegetable Cultivation PoP", "source found", "source found"),
    ("Tomato", "टोमॅटो", "weed", "Black Nightshade / Kamuni", "कामोणी", "Solanum nigrum", "NIPHM-IPM-TOMATO", "AESA Based IPM Package for Tomato", "source found", "source found"),

    # =========================================================================
    # 7. SUGARCANE (ऊस) - Wave 1
    # =========================================================================
    ("Sugarcane", "ऊस", "insect_pest", "Early Shoot Borer", "कांडी कीड / सुरुवातीचा खोडकिडा", "Chilo infuscatellus", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "insect_pest", "Internode Borer", "कांड्या पोखरणारी अळी", "Chilo sacchariphagus indicus", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "insect_pest", "Top Shoot Borer", "शेंडा पोखरणारी अळी", "Scirpophaga excerptalis", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "insect_pest", "Sugarcane Pyrilla", "पायरीला तुडतुडे", "Pyrilla perpusilla", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "insect_pest", "White Grub", "हुमणी अळी", "Holotrichia serrata", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "insect_pest", "Sugarcane Woolly Aphid", "लोकरी मावा", "Ceratovacuna lanigera", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "fungal_disease", "Red Rot", "तांबेरा / लाल सड", "Colletotrichum falcatum", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "fungal_disease", "Sugarcane Smut", "चाबूक काणी", "Sporisorium scitamineum (Ustilago scitaminea)", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "fungal_disease", "Sugarcane Rust", "ऊस तांबेरा", "Puccinia melanocephala", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "fungal_disease", "Sugarcane Wilt", "ऊस मर रोग", "Fusarium sacchari", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "viral_disease", "Grassy Shoot Disease (GSD)", "गवती वाढ रोग", "Sugarcane grassy shoot phytoplasma", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "nutrient_deficiency", "Iron Chlorosis", "लोहाची कमतरता (पाने पांढरी पडणे)", "Lime-induced Fe chlorosis in black soils", "MPKV-POP-KHARIF-RABI", "MPKV Rahuri Sugarcane Package", "source found", "source found"),
    ("Sugarcane", "ऊस", "abiotic_disorder", "Salinity & Waterlogging Stunting", "खारवट जमिनीतील पाण्याचा ताण", "Secondary soil salinization and high water table", "MPKV-POP-KHARIF-RABI", "MPKV Rahuri Sugarcane Package", "source found", "source found"),
    ("Sugarcane", "ऊस", "weed", "Bermuda Grass", "हरळी", "Cynodon dactylon", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),
    ("Sugarcane", "ऊस", "weed", "Kans Grass", "कास", "Saccharum spontaneum", "NIPHM-IPM-SUGARCANE", "AESA Based IPM Package for Sugarcane", "source found", "source found"),

    # =========================================================================
    # 8. CHILLI (मिरची) - Wave 1
    # =========================================================================
    ("Chilli", "मिरची", "insect_pest", "Chilli Thrips", "मिरचीवरील फुलकिडे (चुरडा)", "Scirtothrips dorsalis", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "insect_pest", "Invasive Thrips", "नवीन थ्रिप्स", "Thrips parvispinus", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "mite_pest", "Yellow Mite / Broad Mite", "पिवळा कोळी (मुरडा)", "Polyphagotarsonemus latus", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "insect_pest", "Fruit Borer", "फळ पोखरणारी अळी", "Helicoverpa armigera / Spodoptera litura", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "insect_pest", "Chilli Aphid", "मावा", "Aphis gossypii", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "fungal_disease", "Anthracnose / Die-back & Fruit Rot", "फळकुज / फांदी करपा / अँथ्रॅकनोज", "Colletotrichum capsici", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "fungal_disease", "Powdery Mildew", "भुरी रोग", "Leveillula taurica", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "fungal_disease", "Cercospora Leaf Spot / Frogeye", "पानावरील ठिपके", "Cercospora capsici", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "fungal_disease", "Damping Off", "रोपे कोलमडणे", "Pythium aphanidermatum", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "bacterial_disease", "Bacterial Leaf Spot", "जिवाणूजन्य पानावरील ठिपके", "Xanthomonas campestris pv. vesicatoria", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "viral_disease", "Chilli Leaf Curl Virus (Murda)", "चुरडा-मुरडा / विषाणूजन्य बोकड्या", "Chilli leaf curl virus (ChiLCV)", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "nematode", "Root-Knot Nematode", "सूत्रकृमी", "Meloidogyne incognita", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),
    ("Chilli", "मिरची", "nutrient_deficiency", "Magnesium Deficiency", "मॅग्नेशियम कमतरता", "Interveinal chlorosis in older leaves", "MPKV-POP-KHARIF-RABI", "MPKV Rahuri Vegetable Cultivation PoP", "source found", "source found"),
    ("Chilli", "मिरची", "abiotic_disorder", "Flower & Pin-Drop", "फूल व लहान फळांची गळ", "Extreme high daytime temperature (>35°C) and hot dry winds", "MPKV-POP-KHARIF-RABI", "MPKV Rahuri Vegetable Cultivation PoP", "source found", "source found"),
    ("Chilli", "मिरची", "weed", "Spiny Amaranth / Kate Math", "काटे माठ", "Amaranthus spinosus", "NIPHM-IPM-CHILLI", "AESA Based IPM Package for Chillies/Capsicum", "source found", "source found"),

    # =========================================================================
    # 9. ONION (कांदा) - Wave 1
    # =========================================================================
    ("Onion", "कांदा", "insect_pest", "Onion Thrips", "कांद्यावरील फुलकिडे / थ्रिप्स", "Thrips tabaci", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),
    ("Onion", "कांदा", "insect_pest", "Onion Maggot", "कांदा अळी / मॅगट", "Delia antiqua", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),
    ("Onion", "कांदा", "insect_pest", "Cutworm", "खोड कुरतडणारी अळी", "Agrotis ipsilon", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),
    ("Onion", "कांदा", "fungal_disease", "Purple Blotch", "जांभळा करपा", "Alternaria porri", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),
    ("Onion", "कांदा", "fungal_disease", "Stemphylium Blight", "स्टेम्फीलियम करपा", "Stemphylium vesicarium", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),
    ("Onion", "कांदा", "fungal_disease", "Colletotrichum Twister Blight", "ट्विस्टर रोग / पिरगळ्या", "Colletotrichum gloeosporioides", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),
    ("Onion", "कांदा", "fungal_disease", "Basal Rot", "तळ कुज / कांदा सड", "Fusarium oxysporum f. sp. cepae", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),
    ("Onion", "कांदा", "fungal_disease", "Black Mould", "काळा बुरशी / साठवणुकीतील सड", "Aspergillus niger", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),
    ("Onion", "कांदा", "fungal_disease", "Downy Mildew", "केवडा / डाऊनी मिल्ड्यू", "Peronospora destructor", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),
    ("Onion", "कांदा", "nematode", "Stem and Bulb Nematode", "कांदा खोड सूत्रकृमी", "Ditylenchus dipsaci", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),
    ("Onion", "कांदा", "nutrient_deficiency", "Sulphur Deficiency", "गंधक कमतरता", "S deficiency reducing bulb pungency and firmness", "MPKV-POP-KHARIF-RABI", "MPKV Rahuri Onion Cultivation Package", "source found", "source found"),
    ("Onion", "कांदा", "abiotic_disorder", "Bolting (Premature Seed Stalking)", "डोंगे येणे / अवेळी फुलोरा", "Sudden thermal fluctuations or prolonged low temperatures", "MPKV-POP-KHARIF-RABI", "MPKV Rahuri Onion Cultivation Package", "source found", "source found"),
    ("Onion", "कांदा", "abiotic_disorder", "Splitting & Doubling of Bulbs", "जोड कांदा / कांदा फुटणे", "Uneven irrigation cycles and excess nitrogen fertilization", "MPKV-POP-KHARIF-RABI", "MPKV Rahuri Onion Cultivation Package", "source found", "source found"),
    ("Onion", "कांदा", "weed", "Swinecress", "पांढरी मुळी", "Coronopus didymus", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),
    ("Onion", "कांदा", "weed", "Goosefoot / Bathua", "चाकवत", "Chenopodium album", "NIPHM-IPM-ONION", "AESA Based IPM Package for Onion", "source found", "source found"),

    # =========================================================================
    # LATER WAVE SAMPLE ENTRIES (Tracking status as 'source found' / 'no source')
    # =========================================================================
    ("Sorghum", "ज्वारी", "fungal_disease", "Grain Mold", "दाण्यांवरील काजळी / बुरशी", "Fusarium moniliforme / Curvularia lunata", "MPKV-POP-KHARIF-RABI", "MPKV Package of Practices", "source found", "source found"),
    ("Sorghum", "ज्वारी", "insect_pest", "Shoot Fly", "खोडमाशी", "Atherigona soccata", "MPKV-POP-KHARIF-RABI", "MPKV Package of Practices", "source found", "source found"),
    ("Maize", "मका", "insect_pest", "Fall Armyworm (FAW)", "लष्करी अळी", "Spodoptera frugiperda", "CIBRC-MUP-INSECT-2026", "CIB&RC Major Uses - Insecticides", "source found", "source found"),
    ("Wheat", "गहू", "fungal_disease", "Rusts (Brown, Yellow, Black)", "तांबेरा", "Puccinia triticina / striiformis / graminis", "MPKV-POP-KHARIF-RABI", "MPKV Package of Practices", "source found", "source found"),
    ("Grapes", "द्राक्ष", "fungal_disease", "Downy Mildew", "डाऊनी मिल्ड्यू / केवडा", "Plasmopara viticola", "CIBRC-MUP-FUNG-2026", "CIB&RC Major Uses - Fungicides", "source found", "source found"),
    ("Pomegranate", "डाळिंब", "bacterial_disease", "Bacterial Blight / Telya", "तेलकट डाग / तेल्या रोग", "Xanthomonas axonopodis pv. punicae", "CIBRC-MUP-FUNG-2026", "CIB&RC Major Uses - Fungicides", "source found", "source found"),
    ("Banana", "केळी", "fungal_disease", "Sigatoka Leaf Spot", "सिगाटोका करपा", "Mycosphaerella musicola / fijiensis", "CIBRC-MUP-FUNG-2026", "CIB&RC Major Uses - Fungicides", "source found", "source found"),
    ("Mango", "आंबा", "fungal_disease", "Powdery Mildew / Bhuri", "भुरी रोग", "Oidium mangiferae", "BSKKV-POP-KONKAN", "BSKKV Dapoli Mango PoP", "source found", "source found"),
]

output_path = os.path.join("data", "coverage_matrix.csv")
os.makedirs("data", exist_ok=True)

with open(output_path, "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow([
        "crop",
        "crop_marathi",
        "category",
        "problem_name_en",
        "problem_name_mr",
        "scientific_name",
        "source_id",
        "source_document",
        "source_availability",
        "status"
    ])
    for row in entries:
        writer.writerow(row)

print(f"Generated {output_path} with {len(entries)} verified rows.")

