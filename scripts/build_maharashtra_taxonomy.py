"""
Builds data/taxonomy/maharashtra_crops.yaml adhering to Phase 1.1 specification:
Covers Cereals, Millets, Pulses, Oilseeds, Cash Crops, Fruits, Vegetables, Spices, Flowers, Plantation, Fodder
with English/Marathi/Hindi names, season, agro-climatic zones, diseases/pests/deficiencies with sources,
and dataset_status (none/partial/good).
Sources: ICAR-CRIDA, Commissionerate of Agriculture MS, MPKV Rahuri, PDKV Akola, VNMKV Parbhani, BSKKV Dapoli, CIB&RC.
"""

import yaml
from pathlib import Path

taxonomy = {
    "version": "1.1.0",
    "state": "Maharashtra",
    "description": "Comprehensive Agro-Climatic Crop Taxonomy for Maharashtra's 36 Districts and 9 Zones",
    "compiled_sources": [
        "ICAR-CRIDA District Agriculture Contingency Plans (Maharashtra State 36 Districts)",
        "Commissionerate of Agriculture, Maharashtra State (krishi.maharashtra.gov.in)",
        "Mahatma Phule Krishi Vidyapeeth (MPKV), Rahuri - Krishi Dinadarshika & Package of Practices",
        "Dr. Panjabrao Deshmukh Krishi Vidyapeeth (PDKV), Akola - Package of Practices",
        "Vasantrao Naik Marathwada Krishi Vidyapeeth (VNMKV), Parbhani - Package of Practices",
        "Dr. Balasaheb Sawant Konkan Krishi Vidyapeeth (BSKKV), Dapoli - Package of Practices",
        "Central Insecticides Board & Registration Committee (CIB&RC), Government of India"
    ],
    "agro_climatic_zones": [
        {
            "id": 1,
            "name": "South Konkan Coastal Zone",
            "marathi_name": "दक्षिण कोकण किनारपट्टी विभाग",
            "rainfall_range_mm": "3000-3500",
            "soil": "Lateritic (जांभा)",
            "districts": ["Ratnagiri", "Sindhudurg"]
        },
        {
            "id": 2,
            "name": "North Konkan Coastal Zone",
            "marathi_name": "उत्तर कोकण किनारपट्टी विभाग",
            "rainfall_range_mm": "2500-3000",
            "soil": "Coastal Alluvial & Saline Clays",
            "districts": ["Thane", "Palghar", "Raigad", "Mumbai Suburban", "Mumbai City"]
        },
        {
            "id": 3,
            "name": "Western Ghat Zone",
            "marathi_name": "घाट माथा विभाग",
            "rainfall_range_mm": "3500-5000",
            "soil": "Lateritic & Mountain Forest Loam",
            "districts": ["Western Pune", "Western Satara", "Western Kolhapur", "Western Nashik", "Western Ahmednagar"]
        },
        {
            "id": 4,
            "name": "Sub-Montane (Transition-1) Zone",
            "marathi_name": "संक्रमण विभाग - १ (कृष्णा खोरे)",
            "rainfall_range_mm": "1250-2500",
            "soil": "Reddish Brown to Medium Black",
            "districts": ["Kolhapur", "Western Sangli", "Satara", "Pune", "Nashik"]
        },
        {
            "id": 5,
            "name": "Western Maharashtra Plain (Transition-2) Zone",
            "marathi_name": "संक्रमण विभाग - २",
            "rainfall_range_mm": "700-1250",
            "soil": "Medium to Deep Black (Vertisols)",
            "districts": ["Pune", "Satara", "Kolhapur", "Sangli", "Ahmednagar", "Nashik"]
        },
        {
            "id": 6,
            "name": "Scarcity Zone",
            "marathi_name": "पर्जन्यछायेचा / अवर्षणग्रस्त विभाग",
            "rainfall_range_mm": "500-750",
            "soil": "Shallow to Medium Calcareous Black",
            "districts": ["Solapur", "Eastern Pune", "Eastern Ahmednagar", "Eastern Satara", "Eastern Sangli", "Dhule", "Jalgaon"]
        },
        {
            "id": 7,
            "name": "Central Maharashtra Plateau (Assured Rainfall) Zone",
            "marathi_name": "मध्य महाराष्ट्र पठारी (निश्चित पावसाचा) विभाग",
            "rainfall_range_mm": "750-900",
            "soil": "Medium Black Regur Soils",
            "districts": ["Chhatrapati Sambhajinagar", "Jalna", "Beed", "Latur", "Dharashiv", "Parbhani", "Nanded", "Hingoli"]
        },
        {
            "id": 8,
            "name": "Central Vidarbha Zone",
            "marathi_name": "मध्य विदर्भ विभाग",
            "rainfall_range_mm": "900-1150",
            "soil": "Deep Heavy Clay Vertisols",
            "districts": ["Amravati", "Akola", "Washim", "Buldhana", "Yavatmal", "Wardha", "Nagpur"]
        },
        {
            "id": 9,
            "name": "Eastern Vidarbha (High Rainfall) Zone",
            "marathi_name": "पूर्व विदर्भ (भरपूर पावसाचा) विभाग",
            "rainfall_range_mm": "1150-1500",
            "soil": "Yellowish Brown / Sandy Loam (Wainganga basin)",
            "districts": ["Nagpur", "Bhandara", "Gondia", "Chandrapur", "Gadchiroli"]
        }
    ],
    "crops": [
        # ==============================================================================
        # 1. CEREALS & MILLETS
        # ==============================================================================
        {
            "id": "rice",
            "name": "Rice / Paddy",
            "marathi_name": "भात / धान",
            "hindi_name": "चावल / धान",
            "botanical_name": "Oryza sativa",
            "category": "Cereals & Millets",
            "seasons": ["Kharif", "Summer"],
            "zones": [1, 2, 3, 4, 9],
            "dataset_status": "good",
            "dataset_notes": "IRRI Rice Leaf Dataset (5,932 imgs) + PlantDoc field set",
            "diseases_pests_deficiencies": [
                {
                    "name": "Bacterial Leaf Blight",
                    "marathi_symptom": "पानांच्या कडा पिवळ्या पडून लाटांसारख्या वाळतात (करपा)",
                    "pathogen": "Xanthomonas oryzae pv. oryzae",
                    "type": "disease",
                    "source": "BSKKV Dapoli & ICAR-CRIDA Rice Contingency Plan",
                    "cibrc_approved_treatment": "Copper Oxychloride 50% WP (2.5 g/L) + Streptocycline (0.1 g/L)"
                },
                {
                    "name": "Rice Blast",
                    "marathi_symptom": "पानांवर डोळ्यासारखे मध्यभागी राखाडी ठिपके (ब्लास्ट / मानमोडी)",
                    "pathogen": "Magnaporthe oryzae (Pyricularia oryzae)",
                    "type": "disease",
                    "source": "BSKKV Dapoli & PDKV Akola",
                    "cibrc_approved_treatment": "Tricyclazole 75% WP @ 0.6 g/L or Isoprothiolane 40% EC @ 1.5 mL/L"
                },
                {
                    "name": "Brown Spot",
                    "marathi_symptom": "पानांवर तपकिरी अंडाकृती डाग",
                    "pathogen": "Bipolaris oryzae",
                    "type": "disease",
                    "source": "MPKV Rahuri & IRRI Pathology",
                    "cibrc_approved_treatment": "Mancozeb 75% WP @ 2.5 g/L"
                },
                {
                    "name": "Zinc Deficiency (Khaira Disease)",
                    "marathi_symptom": "पानांच्या मध्यभागावर तांबूस तपकिri ठिपके (खैरा रोग)",
                    "cause": "Nutritional deficiency (Zn)",
                    "type": "deficiency",
                    "source": "ICAR-CRIDA Eastern Vidarbha",
                    "treatment": "Zinc Sulphate 21% @ 5 g/L + Urea @ 10 g/L foliar spray"
                }
            ]
        },
        {
            "id": "jowar",
            "name": "Sorghum / Jowar",
            "marathi_name": "ज्वारी",
            "hindi_name": "ज्वार",
            "botanical_name": "Sorghum bicolor",
            "category": "Cereals & Millets",
            "seasons": ["Kharif", "Rabi"],
            "zones": [5, 6, 7, 8],
            "dataset_status": "partial",
            "dataset_notes": "ICRISAT and regional images available on Kaggle; requires dedicated field expansion",
            "diseases_pests_deficiencies": [
                {
                    "name": "Grain Mold",
                    "marathi_symptom": "दाण्यांवर गुलाबी व काळी बुरशी",
                    "pathogen": "Fusarium moniliforme / Curvularia lunata",
                    "type": "disease",
                    "source": "MPKV Rahuri Solapur Scarcity Plan",
                    "cibrc_approved_treatment": "Propiconazole 25% EC @ 1 mL/L at flowering"
                },
                {
                    "name": "Anthracnose / Leaf Blight",
                    "marathi_symptom": "पानांवर लाल-तपकिरी गोलाकार डाग",
                    "pathogen": "Colletotrichum graminicola",
                    "type": "disease",
                    "source": "VNMKV Parbhani",
                    "cibrc_approved_treatment": "Mancozeb 75% WP @ 2.5 g/L"
                },
                {
                    "name": "Shoot Fly Pest",
                    "marathi_symptom": "रोपांचा पोंगा वाळणे (डेड हार्ट)",
                    "pest": "Atherigona soccata",
                    "type": "pest",
                    "source": "MPKV Rahuri Package of Practices",
                    "cibrc_approved_treatment": "Seed treatment with Imidacloprid 70% WS @ 10 g/kg"
                }
            ]
        },
        {
            "id": "bajra",
            "name": "Pearl Millet / Bajra",
            "marathi_name": "बाजरी",
            "hindi_name": "बाजरा",
            "botanical_name": "Pennisetum glaucum",
            "category": "Cereals & Millets",
            "seasons": ["Kharif", "Summer"],
            "zones": [5, 6, 7],
            "dataset_status": "partial",
            "dataset_notes": "ICRISAT Pearl Millet sets available; field validation pending",
            "diseases_pests_deficiencies": [
                {
                    "name": "Downy Mildew / Green Ear",
                    "marathi_symptom": "पाने पिवळी पडून कणसाचे पानांमध्ये रूपांतर होणे (गोसावी रोग)",
                    "pathogen": "Sclerospora graminicola",
                    "type": "disease",
                    "source": "MPKV Rahuri Bajra Research Station, Dhule",
                    "cibrc_approved_treatment": "Metalaxyl 35% WS seed treatment @ 6 g/kg + Ridomil MZ @ 2 g/L foliar spray"
                },
                {
                    "name": "Ergot",
                    "marathi_symptom": "कणसातून मधासारखा गोड चिकट द्राव बाहेर पडणे व नंतर काळे खडे तयार होणे",
                    "pathogen": "Claviceps fusiformis",
                    "type": "disease",
                    "source": "MPKV Rahuri Krishi Margadarshika",
                    "cibrc_approved_treatment": "Mancozeb 75% WP @ 2.5 g/L at earhead emergence"
                }
            ]
        },
        {
            "id": "wheat",
            "name": "Wheat",
            "marathi_name": "गहू",
            "hindi_name": "गेहूं",
            "botanical_name": "Triticum aestivum / T. durum",
            "category": "Cereals & Millets",
            "seasons": ["Rabi"],
            "zones": [4, 5, 6, 7, 8],
            "dataset_status": "good",
            "dataset_notes": "Global Wheat dataset + PlantVillage / Kaggle",
            "diseases_pests_deficiencies": [
                {
                    "name": "Brown Rust / Leaf Rust",
                    "marathi_symptom": "पानांवर नारंगी-तपकिरी रंगाच्या पुटकुळ्या (तांबेरा)",
                    "pathogen": "Puccinia triticina",
                    "type": "disease",
                    "source": "MPKV Rahuri Niphad Wheat Research Station",
                    "cibrc_approved_treatment": "Propiconazole 25% EC @ 1 mL/L"
                },
                {
                    "name": "Loose Smut",
                    "marathi_symptom": "कणीस काळ्या भुकटीत रूपांतरित होणे (काजळी)",
                    "pathogen": "Ustilago tritici",
                    "type": "disease",
                    "source": "PDKV Akola Krishi Dinadarshika",
                    "cibrc_approved_treatment": "Carboxin 37.5% + Thiram 37.5% DS seed treatment @ 2.5 g/kg"
                }
            ]
        },
        {
            "id": "maize",
            "name": "Maize / Corn",
            "marathi_name": "मका",
            "hindi_name": "मक्का",
            "botanical_name": "Zea mays",
            "category": "Cereals & Millets",
            "seasons": ["Kharif", "Rabi"],
            "zones": [4, 5, 6, 7, 8],
            "dataset_status": "good",
            "dataset_notes": "PlantVillage + PlantDoc corn classes",
            "diseases_pests_deficiencies": [
                {
                    "name": "Fall Armyworm (FAW)",
                    "marathi_symptom": "कोंब आणि पानांवर छिद्रे व विष्ठा (लष्करी अळी)",
                    "pest": "Spodoptera frugiperda",
                    "type": "pest",
                    "source": "Commissionerate of Agriculture Maharashtra FAW Advisory",
                    "cibrc_approved_treatment": "Chlorantraniliprole 18.5% SC @ 0.4 mL/L or Emamectin Benzoate 5% SG @ 0.4 g/L"
                },
                {
                    "name": "Turcicum Leaf Blight",
                    "marathi_symptom": "पानांवर लांबट बोट किंवा नावेच्या आकाराचे तपकिरी डाग",
                    "pathogen": "Exserohilum turcicum",
                    "type": "disease",
                    "source": "ICAR-IIMR & MPKV Rahuri",
                    "cibrc_approved_treatment": "Mancozeb 75% WP @ 2.5 g/L"
                }
            ]
        },
        {
            "id": "ragi",
            "name": "Finger Millet / Ragi / Nachani",
            "marathi_name": "नाचणी / नागली",
            "hindi_name": "रागी / मडुआ",
            "botanical_name": "Eleusine coracana",
            "category": "Cereals & Millets",
            "seasons": ["Kharif"],
            "zones": [1, 2, 3, 4],
            "dataset_status": "partial",
            "dataset_notes": "Subsets available in Indian Millets datasets; to verify field coverage",
            "diseases_pests_deficiencies": [
                {
                    "name": "Ragi Blast",
                    "marathi_symptom": "पानांवर व बोटांवर तपकिरी-राखाडी ठिपके व मानमोडी",
                    "pathogen": "Pyricularia grisea",
                    "type": "disease",
                    "source": "BSKKV Dapoli Hill Millet Scheme",
                    "cibrc_approved_treatment": "Kitazin 48% EC @ 1 mL/L or Tricyclazole 75% WP @ 0.6 g/L"
                }
            ]
        },

        # ==============================================================================
        # 2. PULSES
        # ==============================================================================
        {
            "id": "pigeonpea",
            "name": "Pigeonpea / Tur / Arhar",
            "marathi_name": "तूर",
            "hindi_name": "अरहर / तूर",
            "botanical_name": "Cajanus cajan",
            "category": "Pulses",
            "seasons": ["Kharif"],
            "zones": [5, 6, 7, 8, 9],
            "dataset_status": "partial",
            "dataset_notes": "ICRISAT and Mendeley pulse datasets contain initial classes; field test set needed",
            "diseases_pests_deficiencies": [
                {
                    "name": "Fusarium Wilt",
                    "marathi_symptom": "झाड एका बाजूने किंवा संपूर्ण वाळणे, खोड कापल्यास आत काळी शीर (उकटा / मर)",
                    "pathogen": "Fusarium udum",
                    "type": "disease",
                    "source": "PDKV Akola & VNMKV Parbhani Pulses Research Unit",
                    "cibrc_approved_treatment": "Trichoderma harzianum @ 10 g/kg seed treatment + Carbendazim @ 2 g/kg"
                },
                {
                    "name": "Sterility Mosaic Disease",
                    "marathi_symptom": "पाने लहान, फिकट हिरवी पिवळी होऊन झाडाला फुले न लागणे (वांझ रोग)",
                    "pathogen": "Pigeonpea sterility mosaic virus (Eriophyid mite vector)",
                    "type": "disease",
                    "source": "ICAR-IIPR & VNMKV Parbhani",
                    "cibrc_approved_treatment": "Fenazaquin 10% EC @ 2 mL/L (vector control)"
                },
                {
                    "name": "Pod Borer Complex",
                    "marathi_symptom": "कळ्या व शेंगांना छिद्रे पाडणे (घाटे अळी)",
                    "pest": "Helicoverpa armigera / Maruca vitrata",
                    "type": "pest",
                    "source": "MPKV Rahuri Contingency Plan",
                    "cibrc_approved_treatment": "Chlorantraniliprole 18.5% SC @ 0.3 mL/L"
                }
            ]
        },
        {
            "id": "chickpea",
            "name": "Chickpea / Gram / Chana",
            "marathi_name": "हरभरा / चना",
            "hindi_name": "चना",
            "botanical_name": "Cicer arietinum",
            "category": "Pulses",
            "seasons": ["Rabi"],
            "zones": [5, 6, 7, 8],
            "dataset_status": "partial",
            "dataset_notes": "Kaggle Chickpea image sets available; requires field test verification",
            "diseases_pests_deficiencies": [
                {
                    "name": "Dry Root Rot / Wilt",
                    "marathi_symptom": "झाडे वाळणे, मुळे कोरडी व कुजलेली होणे (मर रोग)",
                    "pathogen": "Rhizoctonia bataticola / Fusarium oxysporum f. sp. ciceris",
                    "type": "disease",
                    "source": "PDKV Akola Pulse Division",
                    "cibrc_approved_treatment": "Trichoderma viride @ 5 g/kg seed treatment + Thiram @ 2 g/kg"
                },
                {
                    "name": "Gram Pod Borer",
                    "marathi_symptom": "घाटे पोखरून आतले दाणे खाणे (घाटे अळी)",
                    "pest": "Helicoverpa armigera",
                    "type": "pest",
                    "source": "MPKV Rahuri Pulse Plan",
                    "cibrc_approved_treatment": "Emamectin Benzoate 5% SG @ 0.4 g/L or HaNPV 250 LE/ha"
                }
            ]
        },
        {
            "id": "moong",
            "name": "Green Gram / Moong",
            "marathi_name": "मूग",
            "hindi_name": "मूंग",
            "botanical_name": "Vigna radiata",
            "category": "Pulses",
            "seasons": ["Kharif", "Summer"],
            "zones": [5, 6, 7, 8],
            "dataset_status": "partial",
            "dataset_notes": "Kaggle Green Gram disease dataset exists",
            "diseases_pests_deficiencies": [
                {
                    "name": "Yellow Mosaic Virus (MYMV)",
                    "marathi_symptom": "पाने पिवळी धमक पडणे व आकसणे (पिवळा मोझॅक)",
                    "pathogen": "Mungbean yellow mosaic virus (Whitefly vector)",
                    "type": "disease",
                    "source": "VNMKV Parbhani Krishi Margadarshika",
                    "cibrc_approved_treatment": "Dimethoate 30% EC @ 1.5 mL/L (vector control)"
                },
                {
                    "name": "Powdery Mildew",
                    "marathi_symptom": "पानांवर पांढरे पिठासारखे थर (भुरी)",
                    "pathogen": "Erysiphe polygoni",
                    "type": "disease",
                    "source": "MPKV Rahuri",
                    "cibrc_approved_treatment": "Wettable Sulphur 80% WP @ 2.5 g/L"
                }
            ]
        },
        {
            "id": "urad",
            "name": "Black Gram / Urad",
            "marathi_name": "उडीद",
            "hindi_name": "उड़द",
            "botanical_name": "Vigna mungo",
            "category": "Pulses",
            "seasons": ["Kharif"],
            "zones": [5, 6, 7, 8],
            "dataset_status": "partial",
            "dataset_notes": "Kaggle Black Gram datasets; field test holdout required",
            "diseases_pests_deficiencies": [
                {
                    "name": "Leaf Crinkle Disease",
                    "marathi_symptom": "पाने चुरगाळणे व जाड खरखरीत होणे",
                    "pathogen": "Urdbean leaf crinkle virus",
                    "type": "disease",
                    "source": "PDKV Akola",
                    "cibrc_approved_treatment": "Remove infected plants; spray Imidacloprid 17.8% SL @ 0.3 mL/L"
                }
            ]
        },

        # ==============================================================================
        # 3. OILSEEDS
        # ==============================================================================
        {
            "id": "soybean",
            "name": "Soybean",
            "marathi_name": "सोयाबीन",
            "hindi_name": "सोयाबीन",
            "botanical_name": "Glycine max",
            "category": "Oilseeds",
            "seasons": ["Kharif"],
            "zones": [4, 5, 7, 8, 9],
            "dataset_status": "good",
            "dataset_notes": "PlantVillage original (2,527 imgs) + Mendeley Kolhapur soybean set",
            "diseases_pests_deficiencies": [
                {
                    "name": "Soybean Rust",
                    "marathi_symptom": "पानांच्या खाली तांबूस तपकिरी ठिपके (तांबेरा)",
                    "pathogen": "Phakopsora pachyrhizi",
                    "type": "disease",
                    "source": "MPKV Rahuri & Kolhapur ZARS",
                    "cibrc_approved_treatment": "Hexaconazole 5% EC @ 1 mL/L or Propiconazole 25% EC @ 1 mL/L"
                },
                {
                    "name": "Stem Fly / Girdle Beetle",
                    "marathi_symptom": "खोडावर चक्री काप पडणे व फांदी वाळणे (चक्री भुंगा)",
                    "pest": "Obereopsis brevis / Melanagromyza sojae",
                    "type": "pest",
                    "source": "Commissionerate of Agriculture Maharashtra Soybean Advisory",
                    "cibrc_approved_treatment": "Chlorantraniliprole 18.5% SC @ 0.3 mL/L or Thiamethoxam 12.6% + Lambda Cyhalothrin 9.5% ZC @ 0.25 mL/L"
                },
                {
                    "name": "Anthracnose / Pod Blight",
                    "marathi_symptom": "शेंगांवर व पानांवर काळे खोलगट डाग",
                    "pathogen": "Colletotrichum truncatum",
                    "type": "disease",
                    "source": "PDKV Akola & VNMKV Parbhani",
                    "cibrc_approved_treatment": "Tebuconazole 25.9% EC @ 1.25 mL/L"
                }
            ]
        },
        {
            "id": "groundnut",
            "name": "Groundnut / Peanut",
            "marathi_name": "भुईमूग",
            "hindi_name": "मूंगफली",
            "botanical_name": "Arachis hypogaea",
            "category": "Oilseeds",
            "seasons": ["Kharif", "Summer"],
            "zones": [4, 5, 6, 7],
            "dataset_status": "good",
            "dataset_notes": "Multi-Crop Roboflow (groundnut classes) + Kaggle groundnut leaf set",
            "diseases_pests_deficiencies": [
                {
                    "name": "Tikka Leaf Spot (Early & Late)",
                    "marathi_symptom": "पानांवर काळे गोलाकार डाग पिवळ्या वलयासह (टिक्का रोग)",
                    "pathogen": "Cercospora arachidicola / Phaeoisariopsis personata",
                    "type": "disease",
                    "source": "MPKV Rahuri Groundnut Division",
                    "cibrc_approved_treatment": "Tebuconazole 25.9% EC @ 1 mL/L or Mancozeb @ 2.5 g/L"
                },
                {
                    "name": "Groundnut Rust",
                    "marathi_symptom": "पानांच्या खालच्या बाजूला नारंगी तांबूस पुटकुळ्या (तांबेरा)",
                    "pathogen": "Puccinia arachidis",
                    "type": "disease",
                    "source": "PDKV Akola",
                    "cibrc_approved_treatment": "Hexaconazole 5% EC @ 1 mL/L"
                }
            ]
        },
        {
            "id": "sunflower",
            "name": "Sunflower",
            "marathi_name": "सूर्यफूल",
            "hindi_name": "सूरजमुखी",
            "botanical_name": "Helianthus annuus",
            "category": "Oilseeds",
            "seasons": ["Kharif", "Rabi"],
            "zones": [5, 6, 7],
            "dataset_status": "partial",
            "dataset_notes": "Kaggle Sunflower disease subsets; field data collection required",
            "diseases_pests_deficiencies": [
                {
                    "name": "Alternaria Leaf Blight",
                    "marathi_symptom": "पानांवर काळे-तपकिरी गोलाकार चक्राकार डाग",
                    "pathogen": "Alternaria helianthi",
                    "type": "disease",
                    "source": "MPKV Rahuri Oilseeds Scheme",
                    "cibrc_approved_treatment": "Mancozeb 75% WP @ 2.5 g/L"
                }
            ]
        },
        {
            "id": "safflower",
            "name": "Safflower / Kardi",
            "marathi_name": "करडई",
            "hindi_name": "कुसुम",
            "botanical_name": "Carthamus tinctorius",
            "category": "Oilseeds",
            "seasons": ["Rabi"],
            "zones": [5, 6, 7, 8],
            "dataset_status": "partial",
            "dataset_notes": "Solapur Scarcity Zone endemic; regional photos to verify",
            "diseases_pests_deficiencies": [
                {
                    "name": "Safflower Aphid",
                    "marathi_symptom": "शेंड्यावर व पानांवर काळे मावा कीटक व चिकटा (मावा)",
                    "pest": "Uroleucon compositae",
                    "type": "pest",
                    "source": "MPKV Rahuri Solapur Safflower Research Station",
                    "cibrc_approved_treatment": "Dimethoate 30% EC @ 1.5 mL/L or Thiamethoxam 25% WG @ 0.25 g/L"
                },
                {
                    "name": "Alternaria Leaf Spot",
                    "marathi_symptom": "पानांवर तपकिरी वलयांकित ठिपके",
                    "pathogen": "Alternaria carthami",
                    "type": "disease",
                    "source": "PDKV Akola",
                    "cibrc_approved_treatment": "Mancozeb 75% WP @ 2.5 g/L"
                }
            ]
        },
        {
            "id": "sesame",
            "name": "Sesame / Til",
            "marathi_name": "तीळ",
            "hindi_name": "तिल",
            "botanical_name": "Sesamum indicum",
            "category": "Oilseeds",
            "seasons": ["Kharif", "Summer"],
            "zones": [6, 7, 8],
            "dataset_status": "none",
            "dataset_notes": "No standard benchmark dataset found; photo-collection protocol needed",
            "diseases_pests_deficiencies": [
                {
                    "name": "Phyllody",
                    "marathi_symptom": "फुलांचे रूपांतर हिरव्या पानांसारख्या रचनेत होणे (फायलॉडी)",
                    "pathogen": "Phytoplasma (Leafhopper vector)",
                    "type": "disease",
                    "source": "VNMKV Parbhani",
                    "cibrc_approved_treatment": "Imidacloprid 17.8% SL @ 0.3 mL/L"
                }
            ]
        },

        # ==============================================================================
        # 4. CASH CROPS
        # ==============================================================================
        {
            "id": "cotton",
            "name": "Cotton",
            "marathi_name": "कापूस",
            "hindi_name": "कपास",
            "botanical_name": "Gossypium hirsutum / G. arboreum",
            "category": "Cash Crops",
            "seasons": ["Kharif"],
            "zones": [6, 7, 8],
            "dataset_status": "good",
            "dataset_notes": "IEEE DataPort Cotton Dataset + Kaggle Cotton Disease (3,000+ imgs)",
            "diseases_pests_deficiencies": [
                {
                    "name": "Bacterial Blight / Angular Leaf Spot",
                    "marathi_symptom": "पानांवर कोनीय काळे ठिपके व काळी दांडी",
                    "pathogen": "Xanthomonas citri pv. malvacearum",
                    "type": "disease",
                    "source": "ICAR-CICR Nagpur & PDKV Akola",
                    "cibrc_approved_treatment": "Copper Oxychloride 50% WP (25g) + Streptocycline (1g) in 10L water"
                },
                {
                    "name": "Grey Mildew / Dahiya",
                    "marathi_symptom": "पानांच्या खालच्या बाजूला पांढरी दह्यासारखी बुरशी (दहिया रोग)",
                    "pathogen": "Ramularia areola",
                    "type": "disease",
                    "source": "PDKV Akola Cotton Scheme",
                    "cibrc_approved_treatment": "Kresoxim-methyl 44.3% SC @ 1 mL/L or Wettable Sulphur @ 2.5 g/L"
                },
                {
                    "name": "Pink Bollworm",
                    "marathi_symptom": "बोंडात अळी शिरून रुई व बियाणे खाणे, डोकेबाज फुले (गुलाबी बोंडअळी)",
                    "pest": "Pectinophora gossypiella",
                    "type": "pest",
                    "source": "Commissionerate of Agriculture Maharashtra PBW Special Advisory",
                    "cibrc_approved_treatment": "Profex Super (Profenofos + Cypermethrin) @ 2 mL/L or Spinetoram 11.7% SC @ 0.8 mL/L"
                },
                {
                    "name": "Reddening of Leaves (Lalya)",
                    "marathi_symptom": "पाने लाल पडणे व कडा वाळणे (लाल पडणे / लाल्या)",
                    "cause": "Magnesium deficiency & sucking pests complex",
                    "type": "deficiency",
                    "source": "MPKV Rahuri & CICR",
                    "treatment": "Magnesium Sulphate (MgSO4) @ 10 g/L + Urea @ 10 g/L foliar spray"
                }
            ]
        },
        {
            "id": "sugarcane",
            "name": "Sugarcane",
            "marathi_name": "ऊस",
            "hindi_name": "गन्ना",
            "botanical_name": "Saccharum officinarum",
            "category": "Cash Crops",
            "seasons": ["Adsali", "Pre-seasonal", "Suru"],
            "zones": [4, 5, 6, 7],
            "dataset_status": "good",
            "dataset_notes": "Mendeley Sugarcane Leaf Dataset (2,500+ imgs) + Kaggle Sugarcane classes",
            "diseases_pests_deficiencies": [
                {
                    "name": "Red Rot",
                    "marathi_symptom": "कांडी आतून लाल होऊन पांढरे आडवे पट्टे व आंबूस वास (तांबडा कूज)",
                    "pathogen": "Colletotrichum falcatum",
                    "type": "disease",
                    "source": "Vasantdada Sugar Institute (VSI) Pune & MPKV Rahuri",
                    "cibrc_approved_treatment": "Sett treatment with Carbendazim 50% WP @ 1 g/L"
                },
                {
                    "name": "Whip Smut",
                    "marathi_symptom": "शेंड्यातून लांब काळा चाबकासारखा पट्टा निघणे (चाबूक काणी)",
                    "pathogen": "Sporisorium scitamineum",
                    "type": "disease",
                    "source": "VSI Pune",
                    "cibrc_approved_treatment": "Triadimefon 25% WP sett dip @ 1 g/L"
                },
                {
                    "name": "Sugarcane Rust",
                    "marathi_symptom": "पानांवर नारंगी-तपकिरी रंगाचे लांबट ठिपके (तांबेरा)",
                    "pathogen": "Puccinia melanocephala",
                    "type": "disease",
                    "source": "MPKV Rahuri Central Sugarcane Research Station, Padegaon",
                    "cibrc_approved_treatment": "Mancozeb 75% WP @ 2.5 g/L"
                },
                {
                    "name": "Grassy Shoot Disease (GSD)",
                    "marathi_symptom": "बुंध्यातून गवत उगवल्यासारखे असंख्य बारीक पांढरे फुटवे फुटणे (गवताळ वाढ)",
                    "pathogen": "Phytoplasma (Aphid vector)",
                    "type": "disease",
                    "source": "VSI Pune & ICAR-SBI",
                    "cibrc_approved_treatment": "Use disease-free tissue culture plantlets; rogue out infected stools"
                }
            ]
        },

        # ==============================================================================
        # 5. VEGETABLES
        # ==============================================================================
        {
            "id": "tomato",
            "name": "Tomato",
            "marathi_name": "टोमॅटो",
            "hindi_name": "टमाटर",
            "botanical_name": "Solanum lycopersicum",
            "category": "Vegetables",
            "seasons": ["Kharif", "Rabi", "Summer"],
            "zones": [4, 5, 6, 7, 8],
            "dataset_status": "good",
            "dataset_notes": "PlantVillage (10 classes) + PlantDoc in-the-wild test set",
            "diseases_pests_deficiencies": [
                {
                    "name": "Early Blight",
                    "marathi_symptom": "पानांवर गोलाकार वलयांकित करडे-तपकिरी डाग (करपा)",
                    "pathogen": "Alternaria solani",
                    "type": "disease",
                    "source": "MPKV Rahuri Vegetable Scheme",
                    "cibrc_approved_treatment": "Mancozeb 75% WP @ 2.5 g/L or Azoxystrobin 23% SC @ 1 mL/L"
                },
                {
                    "name": "Late Blight",
                    "marathi_symptom": "पानांवर पाणी साचल्यासारखे काळे डाग, पाठीमागे पांढरी बुरशी",
                    "pathogen": "Phytophthora infestans",
                    "type": "disease",
                    "source": "ICAR-IIHR & MPKV Rahuri",
                    "cibrc_approved_treatment": "Cymoxanil 8% + Mancozeb 64% WP @ 2 g/L"
                },
                {
                    "name": "Tomato Leaf Curl Virus (ToLCV)",
                    "marathi_symptom": "पाने लहान, जाड होऊन वरच्या दिशेने वळणे (चुरडा-मुरडा)",
                    "pathogen": "Tomato leaf curl New Delhi virus (Whitefly vector)",
                    "type": "disease",
                    "source": "Commissionerate of Agriculture Maharashtra Vegetable Cell",
                    "cibrc_approved_treatment": "Diafenthiuron 50% WP @ 1.2 g/L (vector control)"
                }
            ]
        },
        {
            "id": "potato",
            "name": "Potato",
            "marathi_name": "बटाटा",
            "hindi_name": "आलू",
            "botanical_name": "Solanum tuberosum",
            "category": "Vegetables",
            "seasons": ["Kharif (Pune/Satara ghats)", "Rabi"],
            "zones": [3, 4, 5],
            "dataset_status": "good",
            "dataset_notes": "PlantVillage (3 classes) + PlantDoc in-the-wild potato classes",
            "diseases_pests_deficiencies": [
                {
                    "name": "Early Blight",
                    "marathi_symptom": "पानांवर गोलाकार वलयांकित तपकिरी डाग",
                    "pathogen": "Alternaria solani",
                    "type": "disease",
                    "source": "ICAR-CPRI Regional Station, Rajgurunagar (Pune)",
                    "cibrc_approved_treatment": "Chlorothalonil 75% WP @ 2 g/L"
                },
                {
                    "name": "Late Blight",
                    "marathi_symptom": "पाने व देठ काळे पडून सडणे",
                    "pathogen": "Phytophthora infestans",
                    "type": "disease",
                    "source": "ICAR-CPRI & MPKV Rahuri",
                    "cibrc_approved_treatment": "Dimethomorph 50% WP @ 1 g/L + Mancozeb @ 2 g/L"
                }
            ]
        },
        {
            "id": "chilli",
            "name": "Chilli / Bell Pepper",
            "marathi_name": "मिरची / ढोबळी मिरची",
            "hindi_name": "मिर्च / शिमला मिर्च",
            "botanical_name": "Capsicum annuum",
            "category": "Vegetables",
            "seasons": ["Kharif", "Rabi", "Summer"],
            "zones": [4, 5, 6, 7, 8],
            "dataset_status": "good",
            "dataset_notes": "Roboflow Multi-Crop (chilli classes) + PlantVillage Pepper classes",
            "diseases_pests_deficiencies": [
                {
                    "name": "Anthracnose / Die Back",
                    "marathi_symptom": "मिरच्यांवर काळे गोल खोलगट डाग व शेंड्याकडून फांद्या वाळणे (मर)",
                    "pathogen": "Colletotrichum capsici",
                    "type": "disease",
                    "source": "MPKV Rahuri & PDKV Akola Chilli Research Unit",
                    "cibrc_approved_treatment": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC @ 1 mL/L"
                },
                {
                    "name": "Chilli Leaf Curl (Murda)",
                    "marathi_symptom": "पाने बोटीसारखी वर वळणे (थ्रिप्स) व खाली वळणे (माईट्स)",
                    "cause": "Thrips & Mites complex + Begomovirus",
                    "type": "pest",
                    "source": "Commissionerate of Agriculture Maharashtra Chilli Cell",
                    "cibrc_approved_treatment": "Fipronil 5% SC @ 2 mL/L (Thrips) and Spiromesifen 22.9% SC @ 1 mL/L (Mites)"
                }
            ]
        },
        {
            "id": "onion",
            "name": "Onion",
            "marathi_name": "कांदा",
            "hindi_name": "प्याज",
            "botanical_name": "Allium cepa",
            "category": "Vegetables",
            "seasons": ["Kharif", "Late Kharif (Rangada)", "Rabi"],
            "zones": [5, 6, 7],
            "dataset_status": "partial",
            "dataset_notes": "ICAR-DOGR Rajgurunagar & Kaggle Onion sets exist",
            "diseases_pests_deficiencies": [
                {
                    "name": "Purple Blotch",
                    "marathi_symptom": "पातीवर जांभळट-तपकिरी रंगाचे लांबट डाग (जांभळा करपा)",
                    "pathogen": "Alternaria porri",
                    "type": "disease",
                    "source": "ICAR-DOGR Rajgurunagar (Pune) & MPKV Rahuri",
                    "cibrc_approved_treatment": "Tebuconazole 25.9% EC @ 1.5 mL/L or Mancozeb @ 2.5 g/L"
                },
                {
                    "name": "Thrips",
                    "marathi_symptom": "पातीवर पांढुरके चंदेरी ओरखडे व पात पिवळी पडणे (फुलकिडे)",
                    "pest": "Thrips tabaci",
                    "type": "pest",
                    "source": "ICAR-DOGR",
                    "cibrc_approved_treatment": "Lambda Cyhalothrin 5% EC @ 0.6 mL/L or Fipronil 5% SC @ 1 mL/L"
                }
            ]
        },
        {
            "id": "garlic",
            "name": "Garlic",
            "marathi_name": "लसूण",
            "hindi_name": "लहसुन",
            "botanical_name": "Allium sativum",
            "category": "Vegetables",
            "seasons": ["Rabi"],
            "zones": [5, 6],
            "dataset_status": "partial",
            "dataset_notes": "ICAR-DOGR collection",
            "diseases_pests_deficiencies": [
                {
                    "name": "Stemphylium Leaf Blight",
                    "marathi_symptom": "पातीवर पिवळसर-तपकिरी ठिपके पडून पात वाळणे",
                    "pathogen": "Stemphylium vesicarium",
                    "type": "disease",
                    "source": "ICAR-DOGR Rajgurunagar",
                    "cibrc_approved_treatment": "Difenoconazole 25% EC @ 1 mL/L"
                }
            ]
        },
        {
            "id": "brinjal",
            "name": "Brinjal / Eggplant",
            "marathi_name": "वांगी",
            "hindi_name": "बैंगन",
            "botanical_name": "Solanum melongena",
            "category": "Vegetables",
            "seasons": ["Kharif", "Rabi", "Summer"],
            "zones": [4, 5, 6, 7, 8],
            "dataset_status": "partial",
            "dataset_notes": "Kaggle Brinjal Disease Dataset exists",
            "diseases_pests_deficiencies": [
                {
                    "name": "Shoot and Fruit Borer",
                    "marathi_symptom": "शेंडे सुकणे व फळांना छिद्रे पडून विष्ठा दिसणे (शेंडे व फळ पोखरणारी अळी)",
                    "pest": "Leucinodes orbonalis",
                    "type": "pest",
                    "source": "MPKV Rahuri Vegetable Division",
                    "cibrc_approved_treatment": "Emamectin Benzoate 5% SG @ 0.4 g/L or Chlorantraniliprole 18.5% SC @ 0.4 mL/L"
                },
                {
                    "name": "Little Leaf of Brinjal",
                    "marathi_symptom": "पाने अतिशय लहान होऊन झाड झुडपासारखे दिसणे (पर्णगुच्छ)",
                    "pathogen": "Phytoplasma (Leafhopper vector)",
                    "type": "disease",
                    "source": "PDKV Akola",
                    "cibrc_approved_treatment": "Dimethoate 30% EC @ 1.5 mL/L (vector control)"
                }
            ]
        },
        {
            "id": "okra",
            "name": "Okra / Bhendi",
            "marathi_name": "भेंडी",
            "hindi_name": "भिंडी",
            "botanical_name": "Abelmoschus esculentus",
            "category": "Vegetables",
            "seasons": ["Kharif", "Summer"],
            "zones": [4, 5, 6, 7, 8],
            "dataset_status": "partial",
            "dataset_notes": "Kaggle Okra disease images",
            "diseases_pests_deficiencies": [
                {
                    "name": "Yellow Vein Mosaic Virus (YVMV)",
                    "marathi_symptom": "पानांच्या शिरा ठळक पिवळ्या पडणे व फळे पांढुरकी कडक होणे (पिवळा मोझॅक)",
                    "pathogen": "Bhendi yellow vein mosaic virus (Whitefly vector)",
                    "type": "disease",
                    "source": "MPKV Rahuri Vegetable Scheme",
                    "cibrc_approved_treatment": "Acetamiprid 20% SP @ 0.3 g/L or Thiamethoxam 25% WG @ 0.3 g/L (vector control)"
                }
            ]
        },
        {
            "id": "cauliflower",
            "name": "Cauliflower",
            "marathi_name": "फ्लॉवर",
            "hindi_name": "फूलगोभी",
            "botanical_name": "Brassica oleracea var. botrytis",
            "category": "Vegetables",
            "seasons": ["Kharif", "Rabi"],
            "zones": [4, 5, 8],
            "dataset_status": "good",
            "dataset_notes": "Multi-Crop Roboflow cauliflower classes",
            "diseases_pests_deficiencies": [
                {
                    "name": "Black Rot",
                    "marathi_symptom": "पानांच्या कडांवर इंग्रजी व्ही (V) आकाराचे पिवळे डाग व काळ्या शिरा",
                    "pathogen": "Xanthomonas campestris pv. campestris",
                    "type": "disease",
                    "source": "MPKV Rahuri",
                    "cibrc_approved_treatment": "Copper Oxychloride 50% WP (2.5 g/L) + Streptocycline (0.1 g/L)"
                }
            ]
        },
        {
            "id": "radish",
            "name": "Radish",
            "marathi_name": "मुळा",
            "hindi_name": "मूली",
            "botanical_name": "Raphanus sativus",
            "category": "Vegetables",
            "seasons": ["Rabi", "Kharif"],
            "zones": [4, 5, 8],
            "dataset_status": "good",
            "dataset_notes": "Multi-Crop Roboflow radish classes",
            "diseases_pests_deficiencies": [
                {
                    "name": "Flea Beetle",
                    "marathi_symptom": "पानांवर लहान गोल छिद्रे (गोळ्या मारल्यासारखे)",
                    "pest": "Phyllotreta cruciferae",
                    "type": "pest",
                    "source": "MPKV Rahuri",
                    "cibrc_approved_treatment": "Malathion 50% EC @ 1.5 mL/L"
                }
            ]
        },

        # ==============================================================================
        # 6. FRUITS
        # ==============================================================================
        {
            "id": "grapes",
            "name": "Grapes",
            "marathi_name": "द्राक्ष",
            "hindi_name": "अंगूर",
            "botanical_name": "Vitis vinifera",
            "category": "Fruits",
            "seasons": ["Foundation Pruning (April)", "Forward Pruning (Sept/Oct)"],
            "zones": [5, 6, 7],
            "dataset_status": "good",
            "dataset_notes": "PlantVillage (4 classes) + PlantDoc grape classes",
            "diseases_pests_deficiencies": [
                {
                    "name": "Downy Mildew",
                    "marathi_symptom": "पानांच्या वर तेलकट पिवळे डाग व पाठीमागे कापसासारखी पांढरी बुरशी (केवडा)",
                    "pathogen": "Plasmopara viticola",
                    "type": "disease",
                    "source": "ICAR-National Research Centre for Grapes (NRCG), Pune",
                    "cibrc_approved_treatment": "Dimethomorph 50% WP @ 1 g/L or Mandipropamid 23.4% SC @ 0.8 mL/L"
                },
                {
                    "name": "Powdery Mildew",
                    "marathi_symptom": "पाने, घड व मण्यांवर राखेसारखी पांढरी बुरशी व मणी तडकणे (भुरी)",
                    "pathogen": "Erysiphe necator",
                    "type": "disease",
                    "source": "ICAR-NRCG Pune Annexure-5 Annexures",
                    "cibrc_approved_treatment": "Fluopyram 200 + Tebuconazole 200 SC @ 0.5 mL/L"
                },
                {
                    "name": "Anthracnose",
                    "marathi_symptom": "काडी व मण्यांवर पक्षाच्या डोळ्यासारखे मध्यभागी खोलगट काळे डाग (करपा)",
                    "pathogen": "Elsinoe ampelina",
                    "type": "disease",
                    "source": "NRCG Pune & MPKV Rahuri",
                    "cibrc_approved_treatment": "Carbendazim 50% WP @ 1 g/L or Copper Oxychloride @ 2.5 g/L"
                }
            ]
        },
        {
            "id": "pomegranate",
            "name": "Pomegranate",
            "marathi_name": "डाळिंब",
            "hindi_name": "अनार",
            "botanical_name": "Punica granatum",
            "category": "Fruits",
            "seasons": ["Ambe Bahar (Jan-Feb)", "Mrig Bahar (June-July)", "Hasta Bahar (Sept-Oct)"],
            "zones": [5, 6, 7],
            "dataset_status": "partial",
            "dataset_notes": "ICAR-NRCP Solapur image sets; regional field collection planned",
            "diseases_pests_deficiencies": [
                {
                    "name": "Bacterial Blight / Telya",
                    "marathi_symptom": "फळांवर काळे त्रिकोणी तेलकट डाग व 'L' किंवा 'Y' आकाराच्या चिरा (तेल्या रोग)",
                    "pathogen": "Xanthomonas axonopodis pv. punicae",
                    "type": "disease",
                    "source": "ICAR-National Research Centre on Pomegranate (NRCP), Solapur",
                    "cibrc_approved_treatment": "Copper Oxychloride (25g) + Streptocycline (2.5g) + Bronopol (Bacteramycin 5g) in 10L water"
                },
                {
                    "name": "Anthracnose / Fruit Spot",
                    "marathi_symptom": "फळांवर काळे गोलाकार डाग (कुजवा)",
                    "pathogen": "Colletotrichum gloeosporioides",
                    "type": "disease",
                    "source": "ICAR-NRCP Solapur Advisory",
                    "cibrc_approved_treatment": "Azoxystrobin 23% SC @ 1 mL/L or Difenoconazole @ 1 mL/L"
                }
            ]
        },
        {
            "id": "banana",
            "name": "Banana",
            "marathi_name": "केळी",
            "hindi_name": "केला",
            "botanical_name": "Musa acuminata",
            "category": "Fruits",
            "seasons": ["Mrig (June-July)", "Kande (Oct-Nov)"],
            "zones": [5, 6, 7],
            "dataset_status": "good",
            "dataset_notes": "Roboflow Multi-Crop (banana classes) + FVD produce dataset",
            "diseases_pests_deficiencies": [
                {
                    "name": "Sigatoka Leaf Spot",
                    "marathi_symptom": "पानांवर पिवळसर-तपकिरी लंबगोलाकार डाग मध्यभागी करडे होऊन पाने वाळणे",
                    "pathogen": "Pseudocercospora musae (Mycosphaerella musicola)",
                    "type": "disease",
                    "source": "MPKV Rahuri Jalgaon Banana Research Station",
                    "cibrc_approved_treatment": "Propiconazole 25% EC @ 1 mL/L + Mineral oil (Banole) @ 10 mL/L"
                },
                {
                    "name": "Panama Wilt",
                    "marathi_symptom": "बाहेरील पाने पिवळी पडून देठाजवळ लोंबकळणे व खोडाला चिरा पडणे (पनामा मर)",
                    "pathogen": "Fusarium oxysporum f. sp. cubense",
                    "type": "disease",
                    "source": "ICAR-NRCB & MPKV",
                    "cibrc_approved_treatment": "Soil drenching with Carbendazim 50% WP @ 2 g/L + Trichoderma viride"
                }
            ]
        },
        {
            "id": "mango",
            "name": "Mango",
            "marathi_name": "आंबा",
            "hindi_name": "आम",
            "botanical_name": "Mangifera indica",
            "category": "Fruits",
            "seasons": ["Flowering (Dec-Feb)", "Fruiting (March-May)"],
            "zones": [1, 2, 4, 7, 8],
            "dataset_status": "good",
            "dataset_notes": "Kaggle Mango Leaf Disease Dataset (4,000+ imgs) + FVD produce",
            "diseases_pests_deficiencies": [
                {
                    "name": "Anthracnose",
                    "marathi_symptom": "पानांवर व मोहरावर काळे डाग व फळे सडणे (करपा)",
                    "pathogen": "Colletotrichum gloeosporioides",
                    "type": "disease",
                    "source": "BSKKV Dapoli Regional Fruit Research Station, Vengurla",
                    "cibrc_approved_treatment": "Copper Oxychloride 50% WP @ 2.5 g/L or Azoxystrobin @ 1 mL/L"
                },
                {
                    "name": "Powdery Mildew",
                    "marathi_symptom": "मोहरावर व लहान फळांवर पांढरी बुरशी पडून मोहर गळणे (भुरी)",
                    "pathogen": "Oidium mangiferae",
                    "type": "disease",
                    "source": "BSKKV Dapoli Vengurla",
                    "cibrc_approved_treatment": "Hexaconazole 5% EC @ 1 mL/L or Wettable Sulphur @ 2 g/L"
                },
                {
                    "name": "Mango Hopper",
                    "marathi_symptom": "मोहरातील रस शोषून मोहर काळा पडणे व चिकटा तयार होणे (तुडतुडे)",
                    "pest": "Amritodus atkinsoni / Idioscopus clypealis",
                    "type": "pest",
                    "source": "Commissionerate of Agriculture Maharashtra Mango Advisory",
                    "cibrc_approved_treatment": "Imidacloprid 17.8% SL @ 0.3 mL/L or Thiamethoxam @ 0.25 g/L"
                }
            ]
        },
        {
            "id": "citrus",
            "name": "Sweet Orange / Mosambi & Mandarin / Santra",
            "marathi_name": "मोसंबी / संत्रा / लिंबू",
            "hindi_name": "मौसमी / संतरा / नींबू",
            "botanical_name": "Citrus sinensis / C. reticulata / C. aurantifolia",
            "category": "Fruits",
            "seasons": ["Ambe Bahar", "Mrig Bahar", "Hasta Bahar"],
            "zones": [6, 7, 8],
            "dataset_status": "good",
            "dataset_notes": "PlantVillage Citrus greening + ICAR-CCRI Nagpur image catalog",
            "diseases_pests_deficiencies": [
                {
                    "name": "Citrus Canker",
                    "marathi_symptom": "पाने, फांद्या व फळांवर खडबडीत तपकिरी खपलीसारखे डाग (कँकर / देवी रोग)",
                    "pathogen": "Xanthomonas citri pv. citri",
                    "type": "disease",
                    "source": "ICAR-Central Citrus Research Institute (CCRI), Nagpur",
                    "cibrc_approved_treatment": "Copper Oxychloride 50% WP (2.5 g/L) + Streptocycline (0.1 g/L)"
                },
                {
                    "name": "Citrus Greening / Huanglongbing",
                    "marathi_symptom": "पाने पिवळी पडणे व फळे हिरवट आंबट राहणे",
                    "pathogen": "Candidatus Liberibacter asiaticus (Citrus psylla vector)",
                    "type": "disease",
                    "source": "ICAR-CCRI Nagpur & PDKV Akola",
                    "cibrc_approved_treatment": "Dimethoate 30% EC @ 1.5 mL/L (vector control)"
                },
                {
                    "name": "Gummosis / Foot Rot",
                    "marathi_symptom": "खोडाची साल तडकून डिंक वाहणे (डिंक्या रोग)",
                    "pathogen": "Phytophthora nicotianae",
                    "type": "disease",
                    "source": "ICAR-CCRI Nagpur",
                    "cibrc_approved_treatment": "Bordeaux paste application on trunk + Metalaxyl MZ @ 2.5 g/L drenching"
                }
            ]
        },
        {
            "id": "custard_apple",
            "name": "Custard Apple / Sitaphal",
            "marathi_name": "सीताफळ",
            "hindi_name": "शरीफा / सीताफल",
            "botanical_name": "Annona squamosa",
            "category": "Fruits",
            "seasons": ["Mrig Bahar (July-Nov)"],
            "zones": [6, 7],
            "dataset_status": "partial",
            "dataset_notes": "Local Beed/Dharashiv sets to verify; Kaggle Custard apple pest images",
            "diseases_pests_deficiencies": [
                {
                    "name": "Mealybug",
                    "marathi_symptom": "फळांच्या खाचांमध्ये पांढरे पिठ्या ढेकूण व काजळी (पिठ्या ढेकूण)",
                    "pest": "Ferrisia virgata",
                    "type": "pest",
                    "source": "VNMKV Parbhani Fruit Research Station, Ambajogai",
                    "cibrc_approved_treatment": "Buprofezin 25% SC @ 1.25 mL/L or Profenofos 50% EC @ 2 mL/L"
                },
                {
                    "name": "Fruit Rot / Anthracnose",
                    "marathi_symptom": "फळांवर काळे डाग पडून फळे कडक काळी होणे (दगड होणे)",
                    "pathogen": "Colletotrichum gloeosporioides",
                    "type": "disease",
                    "source": "VNMKV Ambajogai",
                    "cibrc_approved_treatment": "Copper Oxychloride 50% WP @ 2.5 g/L"
                }
            ]
        },

        # ==============================================================================
        # 7. SPICES
        # ==============================================================================
        {
            "id": "turmeric",
            "name": "Turmeric",
            "marathi_name": "हळद",
            "hindi_name": "हल्दी",
            "botanical_name": "Curcuma longa",
            "category": "Spices",
            "seasons": ["Kharif / Annual (9 months)"],
            "zones": [4, 5, 7],
            "dataset_status": "partial",
            "dataset_notes": "ICAR-IISR & Kaggle Turmeric Leaf Disease Dataset (1,500+ imgs)",
            "diseases_pests_deficiencies": [
                {
                    "name": "Rhizome Rot",
                    "marathi_symptom": "खोड आणि गड्ड्यांचा भाग मऊ पडून सडणे व घाणेरडा वास (कंदकुज)",
                    "pathogen": "Pythium aphanidermatum",
                    "type": "disease",
                    "source": "MPKV Rahuri Turmeric Research Station, Kasbe Digraj (Sangli)",
                    "cibrc_approved_treatment": "Metalaxyl 8% + Mancozeb 64% WP @ 2.5 g/L drenching"
                },
                {
                    "name": "Colletotrichum Leaf Spot",
                    "marathi_symptom": "पानांवर लंबगोलाकार तपकिरी डाग (करपा)",
                    "pathogen": "Colletotrichum curcumae",
                    "type": "disease",
                    "source": "MPKV Kasbe Digraj",
                    "cibrc_approved_treatment": "Azoxystrobin 23% SC @ 1 mL/L or Propiconazole @ 1 mL/L"
                }
            ]
        },
        {
            "id": "ginger",
            "name": "Ginger",
            "marathi_name": "आले / अद्रक",
            "hindi_name": "अदरक",
            "botanical_name": "Zingiber officinale",
            "category": "Spices",
            "seasons": ["Kharif / Annual"],
            "zones": [4, 5, 7],
            "dataset_status": "partial",
            "dataset_notes": "Ginger soft rot and leaf spot subsets available on Kaggle",
            "diseases_pests_deficiencies": [
                {
                    "name": "Soft Rot / Rhizome Rot",
                    "marathi_symptom": "रोपांचे शेंडे पिवळे पडून गड्डा कुजणे (मऊ कंदकुज)",
                    "pathogen": "Pythium myriotylum",
                    "type": "disease",
                    "source": "Commissionerate of Agriculture Maharashtra Ginger Advisory",
                    "cibrc_approved_treatment": "Copper Oxychloride @ 3 g/L or Metalaxyl MZ @ 2.5 g/L drenching"
                }
            ]
        },
        {
            "id": "coriander",
            "name": "Coriander",
            "marathi_name": "कोथिंबीर / धने",
            "hindi_name": "धनिया",
            "botanical_name": "Coriandrum sativum",
            "category": "Spices",
            "seasons": ["Kharif", "Rabi", "Summer"],
            "zones": [4, 5, 6, 7],
            "dataset_status": "partial",
            "dataset_notes": "Small image collections; requires field collection",
            "diseases_pests_deficiencies": [
                {
                    "name": "Powdery Mildew",
                    "marathi_symptom": "पानांवर पांढरी बुरशी (भुरी)",
                    "pathogen": "Erysiphe polygoni",
                    "type": "disease",
                    "source": "MPKV Rahuri",
                    "cibrc_approved_treatment": "Wettable Sulphur 80% WP @ 2 g/L"
                }
            ]
        },

        # ==============================================================================
        # 8. FLOWERS
        # ==============================================================================
        {
            "id": "marigold",
            "name": "Marigold",
            "marathi_name": "झेंडू",
            "hindi_name": "गेंदा",
            "botanical_name": "Tagetes erecta",
            "category": "Flowers",
            "seasons": ["Kharif", "Rabi", "Summer"],
            "zones": [4, 5, 6, 7],
            "dataset_status": "partial",
            "dataset_notes": "Kaggle flower disease subsets",
            "diseases_pests_deficiencies": [
                {
                    "name": "Alternaria Leaf and Flower Blight",
                    "marathi_symptom": "पाने व फुलांच्या पाकळ्यांवर काळे-तपकिरी डाग (करपा)",
                    "pathogen": "Alternaria tagetica",
                    "type": "disease",
                    "source": "MPKV Rahuri Floriculture Unit, Pune",
                    "cibrc_approved_treatment": "Mancozeb 75% WP @ 2.5 g/L"
                }
            ]
        },
        {
            "id": "rose",
            "name": "Rose",
            "marathi_name": "गुलाब",
            "hindi_name": "गुलाब",
            "botanical_name": "Rosa spp.",
            "category": "Flowers",
            "seasons": ["Perennial (Polyhouse / Open field)"],
            "zones": [4, 5],
            "dataset_status": "partial",
            "dataset_notes": "PlantVillage & Kaggle Rose subsets (black spot, powdery mildew)",
            "diseases_pests_deficiencies": [
                {
                    "name": "Black Spot",
                    "marathi_symptom": "पानांवर काळे गोलाकार डाग व पाने पिवळी पडून गळणे",
                    "pathogen": "Diplocarpon rosae",
                    "type": "disease",
                    "source": "MPKV Pune Floriculture Unit",
                    "cibrc_approved_treatment": "Azoxystrobin 23% SC @ 1 mL/L or Carbendazim @ 1 g/L"
                },
                {
                    "name": "Powdery Mildew",
                    "marathi_symptom": "कोवळ्या पानांवर व कळ्यांवर पांढरी बुरशी",
                    "pathogen": "Podosphaera pannosa",
                    "type": "disease",
                    "source": "MPKV Pune",
                    "cibrc_approved_treatment": "Difenoconazole 25% EC @ 0.5 mL/L"
                }
            ]
        },
        {
            "id": "chrysanthemum",
            "name": "Chrysanthemum / Shevanti",
            "marathi_name": "शेवंती",
            "hindi_name": "गुलदाउदी",
            "botanical_name": "Chrysanthemum indicum",
            "category": "Flowers",
            "seasons": ["Kharif / Rabi"],
            "zones": [4, 5, 7],
            "dataset_status": "none",
            "dataset_notes": "No standard dataset found; photo collection protocol required",
            "diseases_pests_deficiencies": [
                {
                    "name": "Septoria Leaf Spot",
                    "marathi_symptom": "पानांवर काळपट गोलाकार डाग",
                    "pathogen": "Septoria chrysanthemella",
                    "type": "disease",
                    "source": "MPKV Rahuri",
                    "cibrc_approved_treatment": "Mancozeb 75% WP @ 2 g/L"
                }
            ]
        },

        # ==============================================================================
        # 9. PLANTATION CROPS
        # ==============================================================================
        {
            "id": "coconut",
            "name": "Coconut",
            "marathi_name": "नारळ",
            "hindi_name": "नारियल",
            "botanical_name": "Cocos nucifera",
            "category": "Plantation Crops",
            "seasons": ["Perennial"],
            "zones": [1, 2],
            "dataset_status": "partial",
            "dataset_notes": "ICAR-CPCRI and Kaggle coconut disease datasets available",
            "diseases_pests_deficiencies": [
                {
                    "name": "Bud Rot",
                    "marathi_symptom": "शेंड्यातील कोंब कुजणे व पाने पिवळी पडून कोलमडणे (पोंगाकूज)",
                    "pathogen": "Phytophthora palmivora",
                    "type": "disease",
                    "source": "BSKKV Dapoli Regional Coconut Research Station, Bhatye (Ratnagiri)",
                    "cibrc_approved_treatment": "Bordeaux paste application to crown + Metalaxyl MZ @ 2.5 g/L"
                },
                {
                    "name": "Rhinoceros Beetle",
                    "marathi_symptom": "पानांना इंग्रजी व्ही (V) आकाराचा काप पडणे (शेंडे भुंगा)",
                    "pest": "Oryctes rhinoceros",
                    "type": "pest",
                    "source": "BSKKV Bhatye",
                    "cibrc_approved_treatment": "Pheromone traps (Oryctalure) + filling leaf axils with sand + neem cake"
                }
            ]
        },
        {
            "id": "cashew",
            "name": "Cashewnut",
            "marathi_name": "काजू",
            "hindi_name": "काजू",
            "botanical_name": "Anacardium occidentale",
            "category": "Plantation Crops",
            "seasons": ["Perennial (Fruiting Feb-May)"],
            "zones": [1, 2],
            "dataset_status": "partial",
            "dataset_notes": "ICAR-DCR cashew image collection",
            "diseases_pests_deficiencies": [
                {
                    "name": "Tea Mosquito Bug (TMB)",
                    "marathi_symptom": "कोवळ्या फुटीवर व मोहरावर काळे डाग पडून मोहर वाळणे (टी मॉस्किटो बग)",
                    "pest": "Helopeltis antonii",
                    "type": "pest",
                    "source": "BSKKV Dapoli Cashew Scheme, Vengurla",
                    "cibrc_approved_treatment": "Lambda Cyhalothrin 5% EC @ 0.6 mL/L or Profenofos 50% EC @ 1.5 mL/L"
                }
            ]
        },
        {
            "id": "arecanut",
            "name": "Arecanut / Betelnut",
            "marathi_name": "सुपारी",
            "hindi_name": "सुपारी",
            "botanical_name": "Areca catechu",
            "category": "Plantation Crops",
            "seasons": ["Perennial"],
            "zones": [1, 2],
            "dataset_status": "partial",
            "dataset_notes": "ICAR-CPCRI arecanut sets",
            "diseases_pests_deficiencies": [
                {
                    "name": "Koleroga / Fruit Rot",
                    "marathi_symptom": "सुपाऱ्या कुजून मोठ्या प्रमाणात गळणे (कोळेरोग)",
                    "pathogen": "Phytophthora meadii",
                    "type": "disease",
                    "source": "BSKKV Dapoli",
                    "cibrc_approved_treatment": "Bordeaux mixture 1% spray on bunches before monsoon"
                }
            ]
        },
        {
            "id": "betelvine",
            "name": "Betelvine / Pan",
            "marathi_name": "नागवेल / पान",
            "hindi_name": "पान",
            "botanical_name": "Piper betle",
            "category": "Plantation Crops",
            "seasons": ["Perennial"],
            "zones": [1, 2, 4, 5],
            "dataset_status": "none",
            "dataset_notes": "Sangli/Solapur betelvine; photo collection protocol required",
            "diseases_pests_deficiencies": [
                {
                    "name": "Foot Rot / Leaf Rot",
                    "marathi_symptom": "वेलीच्या मुळाजवळ सडणे व पाने गळणे",
                    "pathogen": "Phytophthora parasitica var. piperina",
                    "type": "disease",
                    "source": "MPKV Rahuri Betelvine Research Scheme",
                    "cibrc_approved_treatment": "Bordeaux mixture 1% drenching"
                }
            ]
        },

        # ==============================================================================
        # 10. FODDER CROPS
        # ==============================================================================
        {
            "id": "lucerne",
            "name": "Lucerne / Alfalfa",
            "marathi_name": "लसूण घास",
            "hindi_name": "लहसुन घास / अल्फाल्फा",
            "botanical_name": "Medicago sativa",
            "category": "Fodder Crops",
            "seasons": ["Rabi / Multi-cut perennial"],
            "zones": [4, 5, 6],
            "dataset_status": "none",
            "dataset_notes": "No standard dataset found; photo collection protocol required",
            "diseases_pests_deficiencies": [
                {
                    "name": "Rust / Leaf Spot",
                    "marathi_symptom": "पानांवर तपकिरी-नारंगी ठिपके",
                    "pathogen": "Uromyces striatus",
                    "type": "disease",
                    "source": "MPKV Rahuri Forage Crops Scheme",
                    "cibrc_approved_treatment": "Harvest early to avoid chemical spray; bio-control with Trichoderma viride"
                }
            ]
        },
        {
            "id": "hybrid_napier",
            "name": "Hybrid Napier / Jaywant",
            "marathi_name": "नेपिअर गवत / जयवंत",
            "hindi_name": "नेपियर घास",
            "botanical_name": "Pennisetum purpureum x P. glaucum",
            "category": "Fodder Crops",
            "seasons": ["Perennial multi-cut"],
            "zones": [4, 5, 6, 7, 8],
            "dataset_status": "none",
            "dataset_notes": "No standard dataset found; photo collection protocol required",
            "diseases_pests_deficiencies": [
                {
                    "name": "Helminthosporium Leaf Blight",
                    "marathi_symptom": "पानांवर लांबट तपकिरी पट्टे",
                    "pathogen": "Bipolaris sacchari",
                    "type": "disease",
                    "source": "MPKV Rahuri & BAIF",
                    "cibrc_approved_treatment": "Frequent cutting; avoid chemical residue for dairy cattle"
                }
            ]
        }
    ]
}

# Write both data/taxonomy and backend/data/taxonomy
output_paths = [
    Path("data/taxonomy/maharashtra_crops.yaml"),
    Path("backend/data/taxonomy/maharashtra_crops.yaml")
]

for p in output_paths:
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w", encoding="utf-8") as f:
        yaml.dump(taxonomy, f, allow_unicode=True, sort_keys=False, indent=2)
    print(f"Successfully generated {p} with {len(taxonomy['crops'])} crops and {len(taxonomy['agro_climatic_zones'])} zones.")
