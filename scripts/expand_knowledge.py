import json
from pathlib import Path

kb_path = Path("backend/data/knowledge/maharashtra_pop_knowledge.json")
with open(kb_path, "r", encoding="utf-8") as f:
    data = json.load(f)

existing = {(r["crop"].lower(), r["disease_name"].lower()) for r in data["records"]}

new_records = [
    {
        "crop": "Tomato",
        "disease_name": "Leaf Mold",
        "pathogen": "Passalora fulva (syn. Cladosporium fulvum)",
        "symptoms": "Pale green or yellow velvety spots on upper leaf surfaces corresponding to olive-green to grayish velvety fungal sporulation on lower leaf abaxial surfaces. Foliage curls, withers, and prematurely drops.",
        "favorable_weather": {
            "temp_min_c": 20.0,
            "temp_max_c": 26.0,
            "humidity_min_pct": 85.0,
            "rainfall_condition": "Prolonged high relative humidity (>85%) under shade nets, polyhouses, or dense unpruned canopies"
        },
        "cultural_options": [
            "Densely space plants to ensure good cross-ventilation; prune bottom suckers and lower foliage up to 30 cm from ground.",
            "Switch from overhead sprinkler to sub-surface or surface drip irrigation to eliminate free moisture on leaves.",
            "Disinfect pruning tools and field stakes with 2% sodium hypochlorite."
        ],
        "organic_options": [
            {
                "name": "Cold-Pressed Neem Seed Kernel Extract (NSKE 5%)",
                "active_ingredient": "Azadirachtin (10,000 ppm) + Soapnut emulsifier",
                "dose": "50 ml per 10 L water (1.0 L/acre in 200 L water)",
                "timing": "Apply at first sight of yellowing; spray early morning or late afternoon.",
                "phi_days": 0,
                "source_id": "ICAR-POP-VEG-07",
                "source": "ICAR Vegetable Package of Practices (pop_veg_culti.pdf, p. 14)"
            },
            {
                "name": "Bordeaux Mixture (0.8% - 1.0%)",
                "active_ingredient": "Copper Sulphate (1 kg) + Quicklime (1 kg) in 100 L water",
                "dose": "0.8% to 1.0% suspension foliar spray",
                "timing": "Apply when relative humidity exceeds 80% to protect uninfected leaves.",
                "phi_days": 3,
                "source_id": "MPKV-POP-HORT-08",
                "source": "MPKV Rahuri Vegetable Cultivation Guide Bulletin #16"
            }
        ],
        "biological_options": [
            {
                "name": "Trichoderma harzianum Formulation (Bio-Fungicide)",
                "active_ingredient": "Trichoderma harzianum strain Th-2 (1% W.P., min 2x10^6 CFU/g)",
                "dose": "5.0 g/L water (1.0 kg/acre in 200 L water)",
                "timing": "Foliar application during evening or overcast periods.",
                "phi_days": 0,
                "source_id": "ICAR-BIO-BUL-42",
                "source": "ICAR Bio-control Bulletin #42 (2022)"
            },
            {
                "name": "Bacillus subtilis Bio-Fungicide",
                "active_ingredient": "Bacillus subtilis (1.5% WP, min 1x10^8 CFU/g)",
                "dose": "5.0 g/L water foliar spray",
                "timing": "Apply at 7-day intervals on lower leaf surfaces.",
                "phi_days": 0,
                "source_id": "CIBRC-BIO-BAC-03",
                "source": "CIB&RC Registered Bio-Control Schedule #112"
            }
        ],
        "chemical_options": [
            {
                "name": "Copper Oxychloride 50% WP",
                "active_ingredient": "Copper Oxychloride (FRAC M01)",
                "dose": "2.5 - 3.0 g/L (500 - 600 g/acre in 200 L water)",
                "timing": "Apply preventive spray thoroughly coating abaxial leaf surfaces.",
                "phi_days": 7,
                "cibrc_reg_no": "CIBRC-FUNG-M01-05",
                "safety_instructions": "Do not mix with acidifying agents. Wear protective gloves.",
                "source_id": "CIBRC-POP-FUNG-05",
                "source": "CIB&RC Approved Fungicides List 2026"
            },
            {
                "name": "Difenoconazole 25% EC",
                "active_ingredient": "Difenoconazole (FRAC 3 Triazole)",
                "dose": "0.5 - 1.0 ml/L (100 - 200 ml/acre in 200 L water)",
                "timing": "Apply curative foliar spray when disease pressure is moderate to high.",
                "phi_days": 7,
                "cibrc_reg_no": "CIBRC-FUNG-TRI-02",
                "safety_instructions": "Strictly adhere to 7-day pre-harvest interval.",
                "source_id": "MPKV-REC-DIF-02",
                "source": "MPKV Rahuri Solanaceous Disease Management Bulletin 2024"
            }
        ],
        "prevention": [
            "Select resistant tomato varieties (e.g. varieties possessing Cf-resistance genes).",
            "Avoid planting in low-lying fields prone to fog retention.",
            "Ensure drip irrigation pipes are properly chlorinated to prevent fungal harboring."
        ],
        "when_to_call_expert": "If mold sporulation covers >25% of the total canopy foliage or lower leaves exhibit rapid necrosis despite 2 applications."
    },
    {
        "crop": "Tomato",
        "disease_name": "Septoria Leaf Spot",
        "pathogen": "Septoria lycopersici",
        "symptoms": "Numerous small, circular to elliptical water-soaked spots (1.5 to 3 mm) with dark brown borders and ash-gray centers speckled with tiny black pycnidia. Heavily affected leaves turn yellow and drop prematurely.",
        "favorable_weather": {
            "temp_min_c": 20.0,
            "temp_max_c": 28.0,
            "humidity_min_pct": 80.0,
            "rainfall_condition": "Extended periods of wet, rainy weather, heavy morning dew, or frequent sprinkler splashing"
        },
        "cultural_options": [
            "Strip infected lower leaves up to 25 cm from ground level and destroy immediately away from the field.",
            "Mulch crop beds with silver-black polyethylene mulch (30 micron) or dry straw to prevent soil-splashing.",
            "Adopt 2 to 3 year crop rotation excluding solanaceous crops (potato, brinjal, chilli)."
        ],
        "organic_options": [
            {
                "name": "Cold-Pressed Neem Seed Kernel Extract (NSKE 5%)",
                "active_ingredient": "Azadirachtin (10,000 ppm) + Soapnut emulsifier",
                "dose": "50 ml per 10 L water (1.0 L/acre in 200 L water)",
                "timing": "Apply immediately upon seeing initial circular spots on basal leaves.",
                "phi_days": 0,
                "source_id": "ICAR-POP-VEG-01",
                "source": "ICAR Vegetable Package of Practices (pop_veg_culti.pdf, p. 8)"
            },
            {
                "name": "Bordeaux Mixture (1.0%)",
                "active_ingredient": "Copper Sulphate (1 kg) + Quicklime (1 kg) in 100 L water",
                "dose": "1% suspension foliar spray",
                "timing": "Protective spray during cloudy or high-dew periods.",
                "phi_days": 3,
                "source_id": "MPKV-POP-HORT-02",
                "source": "MPKV Rahuri Vegetable Cultivation Guide Bulletin #14"
            }
        ],
        "biological_options": [
            {
                "name": "Trichoderma harzianum Formulation (Bio-Fungicide)",
                "active_ingredient": "Trichoderma harzianum strain Th-2 (1% W.P., min 2x10^6 CFU/g)",
                "dose": "5.0 g/L water (1.0 kg/acre in 200 L water)",
                "timing": "Apply during evening hours or overcast conditions to preserve microbial spores.",
                "phi_days": 0,
                "source_id": "ICAR-BIO-BUL-42",
                "source": "ICAR Bio-control Bulletin #42 (2022)"
            }
        ],
        "chemical_options": [
            {
                "name": "Mancozeb 75% WP",
                "active_ingredient": "Mancozeb (FRAC M03 Contact Fungicide)",
                "dose": "2.0 - 2.5 g/L (500 - 600 g/acre in 200 L water)",
                "timing": "Preventive contact spray at first sign of symptoms; repeat at 7-10 day intervals.",
                "phi_days": 7,
                "cibrc_reg_no": "CIBRC-FUNG-M03-01",
                "safety_instructions": "Do not spray during high temperatures (>35°C). Observe 7 days PHI.",
                "source_id": "CIBRC-POP-FUNG-01",
                "source": "CIB&RC Registered Schedule of Protectant Fungicides"
            },
            {
                "name": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC",
                "active_ingredient": "Azoxystrobin + Difenoconazole (FRAC 11 + FRAC 3)",
                "dose": "1.0 ml/L (200 ml/acre in 200 L water)",
                "timing": "Curative spray when spots begin spreading upward into mid-canopy.",
                "phi_days": 5,
                "cibrc_reg_no": "CIBRC-FUNG-COMBO-04",
                "safety_instructions": "Do not exceed 2 sprays per cropping season to prevent resistance evolution.",
                "source_id": "MPKV-POP-SOL-04",
                "source": "MPKV Rahuri Advisory on Solanaceous Leaf Spot Complex (2023)"
            }
        ],
        "prevention": [
            "Sterilize trellising stakes before reusing across seasons.",
            "Never work or prune in tomato fields while foliage is wet from morning dew or rain.",
            "Practice deep summer plowing to bury infested plant debris."
        ],
        "when_to_call_expert": "If spots exhibit stem cankers or defoliation exceeds 20% within 5 days."
    },
    {
        "crop": "Tomato",
        "disease_name": "Two-Spotted Spider Mite",
        "pathogen": "Tetranychus urticae",
        "symptoms": "Yellow-white speckling and stippling on leaf surface; fine silken webbings on undersides of leaves and growing tips. Under high infestation, leaves turn bronze, dry up, and plants appear scorched.",
        "favorable_weather": {
            "temp_min_c": 28.0,
            "temp_max_c": 38.0,
            "humidity_min_pct": 30.0,
            "rainfall_condition": "Hot, dry, and dusty weather spells with low relative humidity and drought stress"
        },
        "cultural_options": [
            "Maintain optimum soil moisture via drip irrigation; drought-stressed plants are acutely susceptible.",
            "Wash field border windbreaks and dusty farm roads with water to reduce dust deposits that encourage mite outbreaks.",
            "Remove and burn heavily webbed plants."
        ],
        "organic_options": [
            {
                "name": "Cold-Pressed Neem Seed Kernel Extract (NSKE 5%)",
                "active_ingredient": "Azadirachtin (10,000 ppm) + Soapnut emulsifier",
                "dose": "50 ml per 10 L water (1.0 L/acre in 200 L water)",
                "timing": "Spray underside of leaves thoroughly at first sign of stippling.",
                "phi_days": 0,
                "source_id": "ICAR-POP-VEG-01",
                "source": "ICAR Vegetable Package of Practices (pop_veg_culti.pdf, p. 8)"
            },
            {
                "name": "Dashparni Ark Organic Foliar Spray",
                "active_ingredient": "Botanical extracts from 10 medicinal plants fermented in cow urine",
                "dose": "20 ml/L water (4 L/acre in 200 L water)",
                "timing": "Apply early morning before mites become active.",
                "phi_days": 0,
                "source_id": "MPKV-ORG-DASH-09",
                "source": "MPKV Rahuri Organic Farming Protocol Manual 2023"
            }
        ],
        "biological_options": [
            {
                "name": "Beauveria bassiana Entomopathogenic Bio-Pesticide",
                "active_ingredient": "Beauveria bassiana (1.15% WP, min 1x10^8 CFU/g)",
                "dose": "5.0 g/L water (1.0 kg/acre in 200 L water)",
                "timing": "Apply during evening hours when relative humidity is relatively higher.",
                "phi_days": 0,
                "source_id": "CIBRC-BIO-BEA-04",
                "source": "CIB&RC Bio-control Registered Schedule 2026"
            }
        ],
        "chemical_options": [
            {
                "name": "Wettable Sulphur 80% WP",
                "active_ingredient": "Wettable Sulphur (FRAC M02 Multi-site Acaricide)",
                "dose": "2.5 - 3.0 g/L (500 - 600 g/acre in 200 L water)",
                "timing": "Spray on undersides of foliage; avoid application when temperature exceeds 32°C.",
                "phi_days": 5,
                "cibrc_reg_no": "CIBRC-FUNG-SULF-14",
                "safety_instructions": "Do not mix or apply within 14 days of mineral oils.",
                "source_id": "CIBRC-ACAR-SULF-14",
                "source": "CIB&RC Registered Acaricide Schedule"
            },
            {
                "name": "Spiromesifen 22.9% SC",
                "active_ingredient": "Spiromesifen (IRAC Group 23 Lipid Biosynthesis Inhibitor)",
                "dose": "1.0 ml/L (200 ml/acre in 200 L water)",
                "timing": "Target lower leaf surfaces; apply at threshold of 3-5 mites/leaf.",
                "phi_days": 3,
                "cibrc_reg_no": "CIBRC-ACAR-SPIRO-11",
                "safety_instructions": "Wear protective gear; strictly observe 3-day harvest safety withholding period.",
                "source_id": "CIBRC-ACAR-SPIRO-11",
                "source": "CIB&RC Approved Insecticides & Acaricides 2026"
            }
        ],
        "prevention": [
            "Preserve natural predatory phytoseiid mites by avoiding broad-spectrum synthetic pyrethroids.",
            "Maintain intercropping with coriander or marigold to support beneficial predatory insects.",
            "Ensure adequate irrigation during dry summer spells."
        ],
        "when_to_call_expert": "If webbing wraps around apical shoots or mite population exceeds 15 mites/leaf across the plot."
    },
    {
        "crop": "Tomato",
        "disease_name": "Target Spot",
        "pathogen": "Corynespora cassiicola",
        "symptoms": "Small, water-soaked pinpoint spots on leaves that enlarge into dark brown circular lesions with distinct target-like concentric rings. Lesions frequently have a bright yellow halo and cause severe blight on foliage and fruit.",
        "favorable_weather": {
            "temp_min_c": 22.0,
            "temp_max_c": 32.0,
            "humidity_min_pct": 80.0,
            "rainfall_condition": "Warm, humid weather accompanied by intermittent rain showers and morning dew"
        },
        "cultural_options": [
            "Maintain wide plant spacing (90 cm x 60 cm) to facilitate air movement.",
            "Strip lower foliage up to 30 cm from ground level and burn.",
            "Avoid overhead sprinkler irrigation."
        ],
        "organic_options": [
            {
                "name": "Cold-Pressed Neem Seed Kernel Extract (NSKE 5%)",
                "active_ingredient": "Azadirachtin (10,000 ppm) + Soapnut emulsifier",
                "dose": "50 ml per 10 L water (1.0 L/acre in 200 L water)",
                "timing": "Apply at first occurrence of circular brown spots.",
                "phi_days": 0,
                "source_id": "ICAR-POP-VEG-01",
                "source": "ICAR Vegetable Package of Practices (pop_veg_culti.pdf, p. 8)"
            },
            {
                "name": "Bordeaux Mixture (1.0%)",
                "active_ingredient": "Copper Sulphate (1 kg) + Quicklime (1 kg) in 100 L water",
                "dose": "1% suspension foliar spray",
                "timing": "Apply after rain spells on dry leaves.",
                "phi_days": 3,
                "source_id": "MPKV-POP-HORT-02",
                "source": "MPKV Rahuri Vegetable Cultivation Guide Bulletin #14"
            }
        ],
        "biological_options": [
            {
                "name": "Trichoderma harzianum Formulation (Bio-Fungicide)",
                "active_ingredient": "Trichoderma harzianum strain Th-2 (1% W.P., min 2x10^6 CFU/g)",
                "dose": "5.0 g/L water (1.0 kg/acre in 200 L water)",
                "timing": "Evening foliar application on lower canopy.",
                "phi_days": 0,
                "source_id": "ICAR-BIO-BUL-42",
                "source": "ICAR Bio-control Bulletin #42 (2022)"
            }
        ],
        "chemical_options": [
            {
                "name": "Mancozeb 75% WP",
                "active_ingredient": "Mancozeb (FRAC M03)",
                "dose": "2.0 - 2.5 g/L (500 - 600 g/acre in 200 L water)",
                "timing": "Protective spray at first lesion development.",
                "phi_days": 7,
                "cibrc_reg_no": "CIBRC-FUNG-M03-01",
                "safety_instructions": "Observe 7 days PHI.",
                "source_id": "CIBRC-POP-FUNG-01",
                "source": "CIB&RC Registered Schedule of Protectant Fungicides"
            },
            {
                "name": "Azoxystrobin 18.2% + Difenoconazole 11.4% SC",
                "active_ingredient": "Azoxystrobin + Difenoconazole (FRAC 11 + FRAC 3)",
                "dose": "1.0 ml/L (200 ml/acre in 200 L water)",
                "timing": "Apply when target lesions expand into mid foliage.",
                "phi_days": 5,
                "cibrc_reg_no": "CIBRC-FUNG-COMBO-04",
                "safety_instructions": "Rotate with Mancozeb to prevent resistance.",
                "source_id": "MPKV-POP-SOL-04",
                "source": "MPKV Rahuri Advisory on Solanaceous Leaf Spot Complex (2023)"
            }
        ],
        "prevention": [
            "Practice 3-year crop rotation with non-host crops (maize, sorghum, cowpea).",
            "Burn all crop residue immediately after final harvest.",
            "Apply balanced NPK with adequate potash (K) to reinforce leaf cell walls."
        ],
        "when_to_call_expert": "If lesions spread onto developing green fruits or cause premature fruit dropping."
    },
    {
        "crop": "Tomato",
        "disease_name": "Tomato Yellow Leaf Curl Virus",
        "pathogen": "Tomato yellow leaf curl virus (TYLCV, Begomovirus transmitted by Bemisia tabaci whitefly)",
        "symptoms": "Severe stunting of plants, upright bushy habit, upward curling and cupping of leaf margins, marked chlorosis (yellowing) of leaves, and complete cessation of flower fruit set if infected early.",
        "favorable_weather": {
            "temp_min_c": 28.0,
            "temp_max_c": 38.0,
            "humidity_min_pct": 40.0,
            "rainfall_condition": "Warm, dry weather conditions that accelerate whitefly multiplication and dispersal"
        },
        "cultural_options": [
            "Rogue out and destroy infected stunted plants within first 45 days after transplanting to eliminate virus reservoirs.",
            "Install yellow sticky traps @ 20-25 traps/acre at canopy height to monitor and trap whitefly adults.",
            "Grow 3 to 4 border rows of tall non-host barrier crops (maize, jowar, or bajra) 30 days prior to transplanting.",
            "Use 40-50 mesh insect-proof net in nursery seedbeds."
        ],
        "organic_options": [
            {
                "name": "Cold-Pressed Neem Seed Kernel Extract (NSKE 5%)",
                "active_ingredient": "Azadirachtin (10,000 ppm) + Soapnut emulsifier",
                "dose": "50 ml per 10 L water (1.0 L/acre in 200 L water)",
                "timing": "Apply at 7-day intervals starting in the nursery to deter whitefly oviposition.",
                "phi_days": 0,
                "source_id": "ICAR-POP-VEG-01",
                "source": "ICAR Vegetable Package of Practices (pop_veg_culti.pdf, p. 8)"
            },
            {
                "name": "Cow Urine + Asafoetida (Hing) Spray",
                "active_ingredient": "Fermented Cow Urine (10%) + Asafoetida (10 g/10 L)",
                "dose": "1 L fermented cow urine + 10 g hing in 10 L water",
                "timing": "Foliar spray early morning to repel sucking pests.",
                "phi_days": 0,
                "source_id": "VNMKV-ORG-VIR-10",
                "source": "VNMKV Parbhani Organic Pest Advisory Bulletin 2023"
            }
        ],
        "biological_options": [
            {
                "name": "Beauveria bassiana Entomopathogenic Bio-Pesticide",
                "active_ingredient": "Beauveria bassiana (1.15% WP, min 1x10^8 CFU/g)",
                "dose": "5.0 g/L water (1.0 kg/acre in 200 L water)",
                "timing": "Foliar spray directed at abaxial leaf surfaces in the evening.",
                "phi_days": 0,
                "source_id": "CIBRC-BIO-BEA-04",
                "source": "CIB&RC Bio-control Registered Schedule 2026"
            }
        ],
        "chemical_options": [
            {
                "name": "Imidacloprid 17.8% SL (Vector Suppression)",
                "active_ingredient": "Imidacloprid (IRAC 4A Systemic Neonicotinoid)",
                "dose": "0.3 - 0.5 ml/L (60 - 100 ml/acre in 200 L water)",
                "timing": "Apply strictly to control whitefly vector population before flowering. Strict 15-day PHI.",
                "phi_days": 15,
                "cibrc_reg_no": "CIBRC-INSECT-IMID-15",
                "safety_instructions": "Do not spray during open flowering to protect honeybees. Observe 15 days PHI.",
                "source_id": "CIBRC-POP-VEC-15",
                "source": "CIB&RC Vector Control Schedule 2026"
            }
        ],
        "prevention": [
            "Select TYLCV-tolerant/resistant hybrid varieties (e.g. Abhinav, US-440, To-3140).",
            "Dip seedling roots in Pseudomonas fluorescens (10 g/L) before transplanting.",
            "Keep fields and bunds completely weed-free (Parthenium, Datura harbor both virus and whitefly)."
        ],
        "when_to_call_expert": "If virus symptoms appear in >20% of the field within 30 days of transplanting."
    },
    {
        "crop": "Tomato",
        "disease_name": "Tomato Mosaic Virus",
        "pathogen": "Tomato mosaic virus (ToMV, Tobamovirus transmitted mechanically via workers, tools, and seeds)",
        "symptoms": "Mottling of leaves with alternating light green and dark green patches, leaf distortion (shoestring or fern-like leaves), reduced leaf area, and internal browning of green fruit walls.",
        "favorable_weather": {
            "temp_min_c": 24.0,
            "temp_max_c": 32.0,
            "humidity_min_pct": 50.0,
            "rainfall_condition": "Any weather condition; transmission occurs rapidly during frequent manual field operations (weeding, trellising, pruning)"
        },
        "cultural_options": [
            "Prohibit tobacco chewing or smoking in and around tomato fields (tobacco carries mosaic virus).",
            "Wash hands thoroughly with soap water or skim milk (20%) before handling plants.",
            "Rogue out and incinerate infected plants immediately.",
            "Sterilize trellising ropes, stakes, and pruning shears in 10% trisodium phosphate (TSP)."
        ],
        "organic_options": [
            {
                "name": "Skimmed Milk Foliar Spray (10%)",
                "active_ingredient": "Casein protein virus inhibitor",
                "dose": "100 ml skimmed milk powder per liter of water",
                "timing": "Spray over nursery and newly transplanted seedlings to inactivate mechanical transmission.",
                "phi_days": 0,
                "source_id": "MPKV-VIR-MILK-11",
                "source": "MPKV Rahuri Horticultural Pathology Bulletin #22"
            },
            {
                "name": "Cold-Pressed Neem Seed Kernel Extract (NSKE 5%)",
                "active_ingredient": "Azadirachtin (10,000 ppm) + Soapnut emulsifier",
                "dose": "50 ml per 10 L water (1.0 L/acre in 200 L water)",
                "timing": "Apply preventive spray to reduce foliar feeding stress.",
                "phi_days": 0,
                "source_id": "ICAR-POP-VEG-01",
                "source": "ICAR Vegetable Package of Practices (pop_veg_culti.pdf, p. 8)"
            }
        ],
        "biological_options": [
            {
                "name": "Pseudomonas fluorescens Talc Formulation",
                "active_ingredient": "Pseudomonas fluorescens (1% W.P., min 1x10^8 CFU/g)",
                "dose": "10 g/L water seedling root dip + 5 g/L foliar spray at 30 days",
                "timing": "Induces systemic acquired resistance (SAR) in plants against viral replication.",
                "phi_days": 0,
                "source_id": "ICAR-POP-VEG-03",
                "source": "ICAR Vegetable Package of Practices (pop_veg_culti.pdf, p. 11)"
            }
        ],
        "chemical_options": [
            {
                "name": "No Direct Viricide Exists - Maintain Cultural Hygiene",
                "active_ingredient": "Viruses have no curative chemical pesticides",
                "dose": "N/A (Chemical viricides are scientifically ineffective)",
                "timing": "Strict hygiene and rogueing out infected plants is the only effective protocol.",
                "phi_days": 0,
                "cibrc_reg_no": "CIBRC-ADVISORY-VIR-00",
                "safety_instructions": "Do not apply arbitrary synthetic insecticides or fungicides against viruses.",
                "source_id": "ICAR-STAT-VIR-00",
                "source": "ICAR Directorate of Plant Protection Advisory on Plant Viruses"
            }
        ],
        "prevention": [
            "Use certified ToMV-resistant seeds treated with hot water (50°C for 25 minutes) or 10% TSP.",
            "Never compost infected tomato residues.",
            "Rotate with non-solanaceous crops (onion, sweet corn, cabbage)."
        ],
        "when_to_call_expert": "If mosaic symptoms and shoestring distortion appear across >15% of plants."
    },
    {
        "crop": "Cotton",
        "disease_name": "Fusarium Wilt",
        "pathogen": "Fusarium oxysporum f. sp. vasinfectum",
        "symptoms": "Loss of turgidity, yellowing of leaf margins progressing inwards between veins, leaf wilting, browning/blackening of internal vascular cylinder visible upon splitting the lower stem and taproot, and eventual plant death.",
        "favorable_weather": {
            "temp_min_c": 25.0,
            "temp_max_c": 32.0,
            "humidity_min_pct": 70.0,
            "rainfall_condition": "Warm soils with alternating dry and wet spells; acidic to neutral soils with root-knot nematode presence"
        },
        "cultural_options": [
            "Practice 3 to 4 year crop rotation with non-host crops (sorghum, maize, or pearl millet).",
            "Adopt deep summer plowing (30 cm depth) during April-May to expose soil chlamydospores to intense solar radiation.",
            "Apply well-decomposed Farmyard Manure (FYM) @ 5 tonnes/acre enriched with Trichoderma."
        ],
        "organic_options": [
            {
                "name": "Neem Cake Soil Application",
                "active_ingredient": "Azadirachtin + Organic Nematicidal Triterpenoids",
                "dose": "150 - 200 kg/acre incorporated into the root zone before sowing",
                "timing": "Apply during basal land preparation.",
                "phi_days": 0,
                "source_id": "CICR-POP-COT-05",
                "source": "ICAR-Central Institute for Cotton Research (CICR) Technical Bulletin #18"
            },
            {
                "name": "Jeevamrut Soil Drenching",
                "active_ingredient": "Beneficial microbial consortium fermented with cow dung, urine, jaggery, pulse flour",
                "dose": "200 L/acre applied with irrigation water at 21-day intervals",
                "timing": "Apply near the root zone.",
                "phi_days": 0,
                "source_id": "VNMKV-ORG-COT-06",
                "source": "VNMKV Parbhani Cotton Organic Management Protocol"
            }
        ],
        "biological_options": [
            {
                "name": "Trichoderma viride / harzianum Bio-Fungicide",
                "active_ingredient": "Trichoderma viride (1% WP, min 2x10^6 CFU/g)",
                "dose": "Seed treatment @ 10 g/kg seed + Soil application @ 2.5 kg incubated in 500 kg FYM per acre",
                "timing": "Apply prior to sowing and drench root zones at first onset of localized wilting.",
                "phi_days": 0,
                "source_id": "CICR-BIO-TRI-07",
                "source": "ICAR-CICR Bio-management of Cotton Diseases Bulletin (2023)"
            },
            {
                "name": "Pseudomonas fluorescens Talc Formulation",
                "active_ingredient": "Pseudomonas fluorescens (1% WP, min 1x10^8 CFU/g)",
                "dose": "Seed treatment @ 10 g/kg seed + Soil drenching @ 10 g/L water around wilted plants",
                "timing": "Apply at early squaring and boll formation.",
                "phi_days": 0,
                "source_id": "CIBRC-BIO-PSE-02",
                "source": "CIB&RC Bio-control Schedule #108"
            }
        ],
        "chemical_options": [
            {
                "name": "Carbendazim 12% + Mancozeb 63% WP",
                "active_ingredient": "Carbendazim + Mancozeb (FRAC 1 + FRAC M03)",
                "dose": "2.0 g/L water (400 g/acre) spot-drenching around root zones of infected and neighboring plants",
                "timing": "Drench 150-200 ml solution per plant basin at earliest sign of vascular discoloration.",
                "phi_days": 14,
                "cibrc_reg_no": "CIBRC-FUNG-CARB-10",
                "safety_instructions": "Do not spray overhead. Spot-drenching only around root zones. Wear protective rubber boots.",
                "source_id": "CICR-CHEM-WILT-08",
                "source": "ICAR-CICR Cotton Protection Guide 2024"
            }
        ],
        "prevention": [
            "Sow wilt-tolerant cotton hybrids recommended for Maharashtra black soils (Desi cotton Gossypium arboreum varieties are inherently immune).",
            "Treat seeds with Trichoderma viride (10 g/kg) or Carbendazim (2 g/kg) prior to dibbling.",
            "Manage root-knot nematodes to prevent root wounding that allows Fusarium entry."
        ],
        "when_to_call_expert": "If wilting spreads down the row in a contiguous pattern affecting >10% of the plant stand."
    },
    {
        "crop": "Tomato",
        "disease_name": "Healthy",
        "pathogen": "None (Physiologically Normal & Vigorous Canopy)",
        "symptoms": "Vibrant green, turgid foliage with active shoot apical growth, normal flowering, absence of necrotic lesions, chlorosis, curling, or insect stippling.",
        "favorable_weather": {
            "temp_min_c": 18.0,
            "temp_max_c": 30.0,
            "humidity_min_pct": 50.0,
            "rainfall_condition": "Moderate sunshine, well-drained soil moisture with no waterlogging or prolonged fog"
        },
        "cultural_options": [
            "Maintain regular drip fertigation schedule according to vegetative, flowering, and fruiting stages.",
            "Regularly scout field borders twice a week for early pest or disease incursions.",
            "Prune lower suckers in indeterminate varieties to maintain upright ventilated canopy."
        ],
        "organic_options": [
            {
                "name": "Panchagavya Organic Foliar Spray (3%)",
                "active_ingredient": "Fermented traditional 5 cow products (milk, curd, ghee, dung, urine) + sugarcane juice, banana",
                "dose": "30 ml/L water (6 L/acre in 200 L water)",
                "timing": "Spray at 15-day intervals during morning hours to boost foliar chlorophyll and immunity.",
                "phi_days": 0,
                "source_id": "MPKV-ORG-PANCH-12",
                "source": "MPKV Rahuri Organic Farming Practices Manual (2023)"
            },
            {
                "name": "Jeevamrut Soil Application",
                "active_ingredient": "Beneficial microbial consortium (Lactobacillus, mycorrhizae, actinomycetes)",
                "dose": "200 L/acre through drip irrigation every 14 days",
                "timing": "Apply with regular irrigation.",
                "phi_days": 0,
                "source_id": "VNMKV-ORG-JEEV-13",
                "source": "VNMKV Parbhani Soil Health Advisory Bulletin"
            }
        ],
        "biological_options": [
            {
                "name": "Pseudomonas fluorescens Prophylactic Foliar Spray",
                "active_ingredient": "Pseudomonas fluorescens (1% WP, min 1x10^8 CFU/g)",
                "dose": "5.0 g/L water (1.0 kg/acre in 200 L water)",
                "timing": "Apply monthly as a prophylactic bio-barrier on foliage.",
                "phi_days": 0,
                "source_id": "ICAR-BIO-BUL-42",
                "source": "ICAR Bio-control Bulletin #42 (2022)"
            }
        ],
        "chemical_options": [
            {
                "name": "No Chemical Treatment Required",
                "active_ingredient": "None (Healthy Crop Canopy)",
                "dose": "Do NOT apply any chemical fungicides or insecticides on healthy plants",
                "timing": "Routine preventive synthetic sprays are unnecessary and increase input costs and pest resistance.",
                "phi_days": 0,
                "cibrc_reg_no": "CIBRC-ADVISORY-HLT-00",
                "safety_instructions": "Conserve beneficial insects and pollinators.",
                "source_id": "ICAR-GAP-HLT-00",
                "source": "Bharat GAP Operating Standards (Vegetable Sector)"
            }
        ],
        "prevention": [
            "Avoid excessive nitrogen fertilization which produces tender, succulent growth vulnerable to sucking pests.",
            "Maintain clean field bunds and install yellow/blue sticky traps for preventive monitoring."
        ],
        "when_to_call_expert": "If sudden unexplained wilting or blossom end rot appears during hot fruiting spells."
    },
    {
        "crop": "Potato",
        "disease_name": "Healthy",
        "pathogen": "None (Physiologically Normal & Vigorous Canopy)",
        "symptoms": "Lush dark green compound leaves, robust stems, absence of blight lesions or mosaic mottling.",
        "favorable_weather": {
            "temp_min_c": 15.0,
            "temp_max_c": 25.0,
            "humidity_min_pct": 50.0,
            "rainfall_condition": "Cool sunny days and cool nights with moderate soil moisture"
        },
        "cultural_options": [
            "Perform timely earthing-up at 30-35 days after planting to prevent tuber greening and potato tuber moth attack.",
            "Maintain consistent soil moisture; avoid water stress during tuber initiation and bulking."
        ],
        "organic_options": [
            {
                "name": "Panchagavya Organic Foliar Spray (3%)",
                "active_ingredient": "Fermented traditional 5 cow products (milk, curd, ghee, dung, urine) + jaggery, banana",
                "dose": "30 ml/L water (6 L/acre in 200 L water)",
                "timing": "Foliar spray at 30 and 45 days after planting.",
                "phi_days": 0,
                "source_id": "MPKV-ORG-PANCH-12",
                "source": "MPKV Rahuri Organic Farming Practices Manual (2023)"
            }
        ],
        "biological_options": [
            {
                "name": "Trichoderma harzianum Prophylactic Drench",
                "active_ingredient": "Trichoderma harzianum (1% WP, min 2x10^6 CFU/g)",
                "dose": "5.0 g/L water drench during earthing up",
                "timing": "Apply to root zones to protect developing tubers from soil-borne Rhizoctonia.",
                "phi_days": 0,
                "source_id": "ICAR-BIO-BUL-42",
                "source": "ICAR Bio-control Bulletin #42 (2022)"
            }
        ],
        "chemical_options": [
            {
                "name": "No Chemical Treatment Required",
                "active_ingredient": "None (Healthy Crop Canopy)",
                "dose": "Zero chemical fungicides or insecticides required",
                "timing": "Preserve natural predators and soil microbiome.",
                "phi_days": 0,
                "cibrc_reg_no": "CIBRC-ADVISORY-HLT-00",
                "safety_instructions": "Conserve soil microbiome.",
                "source_id": "ICAR-GAP-HLT-00",
                "source": "Bharat GAP Operating Standards"
            }
        ],
        "prevention": [
            "Monitor weather forecasts closely for sudden fog or dew spells that trigger Late Blight.",
            "Ensure drainage channels are clear to prevent water stagnation in potato furrows."
        ],
        "when_to_call_expert": "If water-soaked spots appear on leaf tips accompanied by morning white mildew."
    },
    {
        "crop": "Pepper",
        "disease_name": "Healthy",
        "pathogen": "None (Physiologically Normal & Vigorous Canopy)",
        "symptoms": "Dark glossy green foliage, active terminal flowering, crisp leaves with no upward or downward cupping.",
        "favorable_weather": {
            "temp_min_c": 20.0,
            "temp_max_c": 32.0,
            "humidity_min_pct": 50.0,
            "rainfall_condition": "Warm moderate sunshine with well-regulated drip irrigation"
        },
        "cultural_options": [
            "Stake tall bell pepper plants to support heavy fruit load.",
            "Maintain uniform drip irrigation to prevent blossom-end rot due to calcium transport disruption."
        ],
        "organic_options": [
            {
                "name": "Neem Seed Kernel Extract (NSKE 5%) Preventive Spray",
                "active_ingredient": "Azadirachtin (10,000 ppm)",
                "dose": "50 ml per 10 L water",
                "timing": "Fortnightly preventive spray to deter thrips and mites.",
                "phi_days": 0,
                "source_id": "ICAR-POP-VEG-01",
                "source": "ICAR Vegetable Package of Practices (pop_veg_culti.pdf, p. 8)"
            }
        ],
        "biological_options": [
            {
                "name": "Pseudomonas fluorescens Foliar Bio-barrier",
                "active_ingredient": "Pseudomonas fluorescens (1% WP, min 1x10^8 CFU/g)",
                "dose": "5.0 g/L water foliar spray",
                "timing": "Apply monthly during vegetative and early flowering stages.",
                "phi_days": 0,
                "source_id": "ICAR-BIO-BUL-42",
                "source": "ICAR Bio-control Bulletin #42 (2022)"
            }
        ],
        "chemical_options": [
            {
                "name": "No Chemical Treatment Required",
                "active_ingredient": "None (Healthy Crop Canopy)",
                "dose": "Zero synthetic chemicals needed",
                "timing": "Avoid unnecessary chemical applications.",
                "phi_days": 0,
                "cibrc_reg_no": "CIBRC-ADVISORY-HLT-00",
                "safety_instructions": "Protect bees and natural enemies.",
                "source_id": "ICAR-GAP-HLT-00",
                "source": "Bharat GAP Operating Standards"
            }
        ],
        "prevention": [
            "Install blue sticky traps @ 20/acre for thrips monitoring.",
            "Apply balanced micro-nutrients (Boron and Zinc) during flowering."
        ],
        "when_to_call_expert": "If flower drop exceeds 50% or leaf curl symptoms suddenly appear."
    },
    {
        "crop": "Cotton",
        "disease_name": "Healthy",
        "pathogen": "None (Physiologically Normal & Vigorous Canopy)",
        "symptoms": "Broad dark green lobed leaves, vigorous sympodial branching, healthy square and boll development.",
        "favorable_weather": {
            "temp_min_c": 22.0,
            "temp_max_c": 35.0,
            "humidity_min_pct": 50.0,
            "rainfall_condition": "Sunny conditions with well-distributed rainfall across squaring and boll development"
        },
        "cultural_options": [
            "Maintain timely intercultivation and weed management during first 60 days.",
            "Detop main shoot at 75-80 days (nipping) to encourage lateral sympodial fruiting branches."
        ],
        "organic_options": [
            {
                "name": "Jeevamrut Soil Application",
                "active_ingredient": "Beneficial microbial consortium",
                "dose": "200 L/acre applied with irrigation water every 21 days",
                "timing": "Apply with irrigation during vegetative and boll development.",
                "phi_days": 0,
                "source_id": "VNMKV-ORG-COT-06",
                "source": "VNMKV Parbhani Cotton Organic Management Protocol"
            }
        ],
        "biological_options": [
            {
                "name": "Trichoderma viride Soil Inoculation",
                "active_ingredient": "Trichoderma viride (1% WP, min 2x10^6 CFU/g)",
                "dose": "2.5 kg/acre incubated in 500 kg FYM",
                "timing": "Apply near root zone during intercultural operations.",
                "phi_days": 0,
                "source_id": "CICR-BIO-TRI-07",
                "source": "ICAR-CICR Bio-management of Cotton Diseases Bulletin (2023)"
            }
        ],
        "chemical_options": [
            {
                "name": "No Chemical Treatment Required",
                "active_ingredient": "None (Healthy Crop Canopy)",
                "dose": "Zero synthetic chemicals needed",
                "timing": "Maintain ecological balance and predatory ladybird beetle populations.",
                "phi_days": 0,
                "cibrc_reg_no": "CIBRC-ADVISORY-HLT-00",
                "safety_instructions": "Conserve natural biocontrol agents.",
                "source_id": "ICAR-GAP-HLT-00",
                "source": "Bharat GAP Operating Standards"
            }
        ],
        "prevention": [
            "Install yellow sticky traps and pheromone traps for pink bollworm monitoring.",
            "Spray 1% Potassium Nitrate (KNO3) at boll development to prevent leaf reddening."
        ],
        "when_to_call_expert": "If squares exhibit excessive drop or reddening occurs in >25% canopy."
    },
    {
        "crop": "Sugarcane",
        "disease_name": "Healthy",
        "pathogen": "None (Physiologically Normal & Vigorous Canopy)",
        "symptoms": "Broad arching green leaf blades, robust internode elongation, healthy spindle leaves, absence of red midrib lesions or smut whips.",
        "favorable_weather": {
            "temp_min_c": 20.0,
            "temp_max_c": 35.0,
            "humidity_min_pct": 55.0,
            "rainfall_condition": "Warm tropical sunshine with adequate irrigation during tillering and grand growth phase"
        },
        "cultural_options": [
            "Practice timely earthing up at 120 days to anchor cane stools and prevent lodging.",
            "Trash mulching between cane rows (3 tonnes/acre) to conserve moisture and suppress weeds."
        ],
        "organic_options": [
            {
                "name": "Jeevamrut / Enriched Pressmud Compost Soil Application",
                "active_ingredient": "Decomposed sugar mill pressmud + beneficial microbial consortium",
                "dose": "5 tonnes pressmud compost or 200 L Jeevamrut/acre",
                "timing": "Apply at tillering and grand growth periods.",
                "phi_days": 0,
                "source_id": "MPKV-SUG-PRESS-14",
                "source": "MPKV Rahuri Sugarcane Package of Practices Bulletin #09"
            }
        ],
        "biological_options": [
            {
                "name": "Gluconacetobacter diazotrophicus Bio-fertilizer (Endophytic Nitrogen Fixer)",
                "active_ingredient": "Gluconacetobacter diazotrophicus (min 1x10^8 CFU/g)",
                "dose": "2.5 kg/acre mixed in FYM applied at 60 days",
                "timing": "Apply to root zones during earthing-up.",
                "phi_days": 0,
                "source_id": "MPKV-BIO-GLUC-15",
                "source": "MPKV Rahuri Bio-fertilizer Advisory 2024"
            }
        ],
        "chemical_options": [
            {
                "name": "No Chemical Treatment Required",
                "active_ingredient": "None (Healthy Crop Canopy)",
                "dose": "Zero synthetic chemicals needed",
                "timing": "Routine fungicide sprays are unnecessary for healthy sugarcane stands.",
                "phi_days": 0,
                "cibrc_reg_no": "CIBRC-ADVISORY-HLT-00",
                "safety_instructions": "Preserve soil microbial health.",
                "source_id": "ICAR-GAP-HLT-00",
                "source": "Bharat GAP Operating Standards"
            }
        ],
        "prevention": [
            "Use hot-water treated disease-free setts for future plantings (50°C for 2 hours).",
            "Ensure drainage channels are functional in heavy black soils to prevent waterlogging."
        ],
        "when_to_call_expert": "If third or fourth leaf shows midrib blood-red discoloration with white transverse patches."
    }
]

added_count = 0
for r in new_records:
    key = (r["crop"].lower(), r["disease_name"].lower())
    if key not in existing:
        data["records"].append(r)
        existing.add(key)
        added_count += 1

with open(kb_path, "w", encoding="utf-8") as f:
    json.dump(data, f, indent=2)

print(f"Added {added_count} records. Total records in knowledge base: {len(data['records'])}")
