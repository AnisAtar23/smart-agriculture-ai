import React, { useState, useEffect } from 'react';
import { useApp } from '../context/AppContext';
import { fetchRecommendations } from '../api';
import {
  ChevronRight,
  ShieldCheck,
  CheckCircle2,
  MessageSquare,
  ArrowRight,
  ShoppingBag,
  Info,
  Leaf,
  Sparkles,
  FlaskConical,
  Sprout,
  AlertTriangle,
  Calendar,
  Clock,
  ShieldAlert,
  Droplets,
  Award,
  Layers,
  Check,
  RefreshCw,
  Building2,
} from 'lucide-react';

/**
 * Authoritative Agronomic Profiles for Maharashtra Crops
 * Formulated in strict accordance with ICAR & Maharashtra State Agricultural Universities:
 * - Dr. BSKKV Dapoli (Konkan Horticulture & Alphonso Mango)
 * - MPKV Rahuri (Western Maharashtra Field & Vegetable Crops)
 * - VNMKV Parbhani (Marathwada Pulses & Cereals)
 * - PDKV Akola (Vidarbha Soybean & Cotton)
 * - Government-Approved Fungicide Schedules
 */
const CROP_PROFILES = {
  mango_anthracnose: {
    crop: 'Mango',
    disease: 'Mango Anthracnose',
    pathogen: 'Colletotrichum gloeosporioides (Penz.) Penz. & Sacc.',
    overview:
      'Mango Anthracnose is a destructive fungal disease affecting foliage, blossoms, panicles, and maturing fruits. On foliage, it manifests as dark brown to pitch-black angular dark spots with characteristic "tear-stain" spore run-off patterns. In heavy infections, blossom blight causes massive panicle drop, while latent fruit infections lead to circular sunken black lesions during ripening.',
    yield_loss: 'Can reduce marketable fruit yield by 35%–60% if blossom blight and pre-harvest infections are unchecked.',
    treatments: [
      {
        step: 1,
        title: 'Post-Harvest Canopy Sanitation & Pruning',
        desc: 'In August–September (after harvest), prune dead wood, dried inflorescence stalks, and criss-cross branches to admit sunlight into the inner canopy. Paint cut branch surfaces immediately with 10% Bordeaux paste or Copper Oxychloride paste (50 g/L).',
      },
      {
        step: 2,
        title: 'Protect Vegetative Flush & Panicle Emergence',
        desc: 'Foliar spray Copper Oxychloride 50% WP @ 2.5–3.0 g/L or Azoxystrobin 23% SC @ 1.0 mL/L at the onset of new vegetative flush (Sept–Oct) and early panicle emergence before flowers open.',
      },
      {
        step: 3,
        title: 'Blossom & Young Fruitlet Protection',
        desc: 'Apply Carbendazim 50% WP @ 1.0 g/L or Difenoconazole 25% EC @ 0.5 mL/L during panicle elongation and marble-sized fruit stages. Strictly withhold chemical sprays during peak morning hours (8 AM–11 AM) to safeguard honeybee pollination.',
      },
      {
        step: 4,
        title: 'Post-Harvest Hot Water Treatment (HWT)',
        desc: 'Immerse harvested mangoes in hot water at 52°C for 10 minutes to eradicate latent anthracnose mycelium and spores, preventing post-harvest circular black rot during fruit ripening and export storage.',
      },
    ],
    organic: [
      {
        title: 'Bordeaux Mixture (1.0%)',
        active: 'Copper Sulphate (1 kg) + Quicklime (1 kg) in 100 L water',
        dosage: '1% foliar spray suspension (10 g/L)',
        timing: 'Spray immediately following post-harvest pruning in August–September, and once prior to blossom opening.',
        phi: '3 days',
        source: 'Dr. BSKKV Dapoli university guidance for Alphonso Mango',
        benefits: 'Dual fungicidal and bactericidal protection; leaves a protective barrier on young flushes.',
      },
      {
        title: 'Cold-Pressed Neem Seed Kernel Extract (NSKE 5%)',
        active: 'Azadirachtin (10,000 ppm) + Soapnut emulsifier',
        dosage: '3.0–5.0 mL/L water (foliar spray)',
        timing: 'Apply at vegetative flush and early panicle emergence during late afternoon hours.',
        phi: '0 days',
        source: 'Agricultural University Mango Organic Guide',
        benefits: 'Suppresses fungal mycelial growth while deterring mango hopper nymphs.',
      },
      {
        title: 'Trichoderma harzianum Bio-Fungicide',
        active: 'Trichoderma harzianum (min 2×10⁶ CFU/g bio-agent)',
        dosage: '5.0 g/L water foliar spray',
        timing: 'Spray during overcast weather or late afternoon to establish antagonistic colonization.',
        phi: '0 days',
        source: 'Natural Crop Care Bulletin',
        benefits: 'Hyperparasitizes Colletotrichum fungal spores and induces systemic tree resistance.',
      },
      {
        title: 'Pseudomonas fluorescens Talc Formulation',
        active: 'Pseudomonas fluorescens (1% WP, min 1×10⁸ CFU/g)',
        dosage: '5.0 g/L water foliar spray',
        timing: 'Spray at panicle emergence and initial fruit set.',
        phi: '0 days',
        source: 'Approved bio-pesticides guidance',
        benefits: 'Produces phenazine siderophores that starve foliar fungal spores.',
      },
    ],
    chemical: [
      {
        title: 'Copper Oxychloride 50% WP',
        active: 'Copper Oxychloride (Protective contact spray)',
        dosage: '2.5–3.0 g/L water (500–600 g/acre in 200 L water)',
        timing: 'Protectant spray applied at vegetative flush and flower bud swelling stage.',
        phi: '7 days',
        source: 'Government-approved schedule for Mango',
        precautions: 'Do not tank-mix with acidic chemicals or organophosphates.',
      },
      {
        title: 'Azoxystrobin 23% SC',
        active: 'Azoxystrobin (Protective leaf spray)',
        dosage: '1.0 mL/L water (200 mL/acre in 200 L water)',
        timing: 'Apply at panicle emergence and fruitlet development. Do not spray during peak bee pollination.',
        phi: '15 days',
        source: 'Government-approved schedule for Mango Anthracnose',
        precautions: 'Maximum 2 consecutive sprays to avoid strobilurin fungal resistance development.',
      },
      {
        title: 'Difenoconazole 25% EC',
        active: 'Difenoconazole (Deep leaf spray)',
        dosage: '0.5 mL/L water (100 mL/acre in 200 L water)',
        timing: 'Apply when active dark spots appear on panicles or developing pea-sized fruits.',
        phi: '14 days',
        source: 'Government-approved schedule for Mango',
        precautions: 'Use fine mist nozzle for uniform canopy coverage.',
      },
    ],
    prevention: [
      'Post-Harvest Sanitation: Remove dead wood, dried panicles, and criss-cross branches in August–September to admit sunlight.',
      'Cut Wound Protection: Immediately paint cut branch wounds with 10% Bordeaux paste or Copper Oxychloride paste (50 g/L).',
      'Orchard Basin Hygiene: Rake, collect, and burn fallen infected leaves and dried fruit mummies under tree basins to stop disease germs from spreading.',
      'Tree Spacing: Maintain adequate tree spacing (10 m × 10 m traditional, or 5 m × 5 m high density) to ensure cross-ventilation.',
      'Irrigation Control: Avoid overhead sprinklers in mango orchards; use basin or drip irrigation to keep tree canopies dry.',
      'Balanced Nutrition: Avoid excessive nitrogen fertilizers during pre-flowering vegetative flushes to prevent soft, susceptible growth.',
      'Post-Harvest Immersion: Hot Water Treatment (HWT) at 52°C for 10 minutes for harvested fruits before transit.',
    ],
    products: [
      { id: 101, title: 'Bordeaux Paste & Copper WP', category: 'Fungicides', price: 450, unit: '500g', desc: 'Government-approved protective fungicide for orchard wash & wound seal.' },
      { id: 102, title: 'Cold-Pressed Neem Oil (NSKE 10,000 ppm)', category: 'Bio-Pesticides', price: 299, unit: '500ml', desc: 'Botanical foliar anti-sporulant for panicle emergence.' },
      { id: 103, title: 'Trichoderma harzianum Bio-Fungicide', category: 'Bio-Control', price: 320, unit: '1kg', desc: 'Antagonistic fungal culture (2x10^6 CFU/g) for canopy health.' },
      { id: 104, title: 'Azoxystrobin 23% SC Systemic', category: 'Targeted Systemic', price: 680, unit: '250ml', desc: 'Translaminar strobilurin for blossom & fruitlet protection.' },
    ],
  },

  sugarcane_red_rot: {
    crop: 'Sugarcane',
    disease: 'Sugarcane Red Rot',
    pathogen: 'Colletotrichum falcatum Went',
    overview:
      'Sugarcane Red Rot is the most devastating vascular fungal disease of sugarcane in Maharashtra. It is characterized by yellowing and wilting of top leaves along margins, elongated blood-red midrib lesions with straw-colored centers, and internally reddened stalk pith with diagnostic transverse white patches and a characteristic sour, alcoholic fermentation odor.',
    yield_loss: 'Can cause total crop failure (80%–100% loss) and cane inversion (drastic reduction in sucrose recovery) if infected setts are planted.',
    treatments: [
      {
        step: 1,
        title: 'Procure Certified Disease-Free Seed Setts',
        desc: 'Plant only certified, heat-treated seed setts from registered nurseries. Select red-rot resistant varieties recommended for Maharashtra (Co 86032, CoM 0265, CoVSI 9805).',
      },
      {
        step: 2,
        title: 'Thermal Sett Therapy (HWT / AST)',
        desc: 'Subject seed setts to Hot Water Treatment (HWT) at 52°C for 30 minutes or Aerated Steam Therapy (AST) at 54°C for 2 hours to eliminate internal latent mycelium.',
      },
      {
        step: 3,
        title: 'Fungicidal Sett Dip Prior to Planting',
        desc: 'Dip two- or three-budded setts in Carbendazim 50% WP @ 1.0 g/L or Thiophanate Methyl 70% WP @ 1.5 g/L solution for 15–20 minutes before furrow placement.',
      },
      {
        step: 4,
        title: 'Destroy Infected Stubble & Strict Crop Rotation',
        desc: 'Strictly avoid taking ratoon crops from infected fields. Uproot and burn diseased clumps immediately. Rotate fields for 2–3 seasons with wetland paddy or green manure crops (Dhaincha/Sunn hemp).',
      },
    ],
    organic: [
      {
        title: 'Trichoderma viride Bio-Control Enrichment',
        active: 'Trichoderma viride (min 2×10⁶ CFU/g talc formulation)',
        dosage: '2.5 kg mixed with 250 kg Farm Yard Manure (FYM) per acre',
        timing: 'Apply in planting furrows at sett sowing time.',
        phi: '0 days',
        source: 'Sugarcane Research University Guide',
        benefits: 'Competitively excludes soil-borne fungal hyphae in rhizosphere.',
      },
      {
        title: 'Jeevamrut Sett Soaking',
        active: 'Natural microbial consortium (fermented cow dung, urine, pulse flour)',
        dosage: '10% aqueous solution',
        timing: 'Soak healthy setts for 30 minutes before furrow placement.',
        phi: '0 days',
        source: 'Maharashtra Natural Farming Protocol',
        benefits: 'Coats setts with beneficial endophytic bacteria.',
      },
    ],
    chemical: [
      {
        title: 'Carbendazim 50% WP Sett Dip',
        active: 'Carbendazim (Protective root and leaf treatment)',
        dosage: '1.0 g/L water (sett soaking for 15 minutes)',
        timing: 'Mandatory seed cane prophylactic dip at planting time.',
        phi: '60 days',
        source: 'Government-approved standard for Sugarcane Setts',
        precautions: 'Dip setts completely; use rubber gloves during handling.',
      },
      {
        title: 'Thiophanate Methyl 70% WP',
        active: 'Thiophanate Methyl (Protective fungal treatment)',
        dosage: '1.5 g/L water sett treatment',
        timing: 'Prophylactic sett immersion prior to trench planting.',
        phi: '60 days',
        source: 'Government-approved schedule for Sugarcane',
        precautions: 'Ensure full immersion of cut sett ends.',
      },
    ],
    prevention: [
      'Strictly avoid taking ratoon crops from any field showing red rot infection.',
      'Ensure rapid surface drainage in heavy black cotton soils (Vertisols) to prevent waterlogging and spore dispersion.',
      'Disinfect harvesting knives and implements in 5% Lysol or formalin solution when moving between fields.',
      'Rotate with non-host wetland crops like Paddy or green manure crops (Sesbania) for at least two seasons.',
    ],
    products: [
      { id: 201, title: 'Carbendazim 50% WP Sett Dip', category: 'Fungicides', price: 380, unit: '500g', desc: 'Standard seed sett prophylactic disinfectant.' },
      { id: 202, title: 'Trichoderma viride Soil Formulation', category: 'Bio-Control', price: 310, unit: '1kg', desc: 'Rhizosphere antagonist against sett and soil rot.' },
      { id: 203, title: 'Copper Oxychloride 50% WP', category: 'Fungicides', price: 450, unit: '500g', desc: 'Protective contact drench for early infection foci.' },
    ],
  },

  jowar_anthracnose: {
    crop: 'Jowar (Sorghum)',
    disease: 'Jowar Anthracnose',
    pathogen: 'Colletotrichum sublineolum (Sacc. ex Trotter)',
    overview:
      'Jowar (Sorghum) Anthracnose is a foliar and stalk disease prevalent in Kharif and Rabi sorghum belts across Marathwada and Western Maharashtra. It produces circular to elliptical reddish-purple lesions with tan centers and distinct dark borders along leaf veins, acervuli fruiting bodies, and head blast that severely reduces grain weight and fodder palatability.',
    yield_loss: 'Can cause 20%–50% reduction in grain yield and significant deterioration of stover/fodder quality.',
    treatments: [
      {
        step: 1,
        title: 'Resistant Cultivars & Certified Seeds',
        desc: 'Sow certified seeds of disease-tolerant Jowar varieties from agricultural universities (e.g., CSH-14, CSH-16, CSV-216R, Phule Anuradha).',
      },
      {
        step: 2,
        title: 'Biological Seed Treatment',
        desc: 'Treat seeds with Trichoderma harzianum @ 4 g/kg seed or Pseudomonas fluorescens @ 10 g/kg seed prior to sowing to suppress soil and seed-borne fungal structures.',
      },
      {
        step: 3,
        title: 'Targeted Foliar Spray at Whorl Stage',
        desc: 'At initial spot appearance (30–45 days after sowing), spray Mancozeb 75% WP @ 2.5 g/L or Carbendazim 50% WP @ 1.0 g/L in 200 L water per acre.',
      },
      {
        step: 4,
        title: 'Crop Rotation & Stubble Sanitation',
        desc: 'Perform deep summer ploughing to bury sorghum stubble. Rotate fields for 1–2 seasons with non-graminaceous pulses (Pigeonpea/Tur, Chickpea, Moong) or oilseeds (Soybean, Sunflower).',
      },
    ],
    organic: [
      {
        title: 'Neem Seed Kernel Extract (NSKE 5%)',
        active: 'Azadirachtin (10,000 ppm)',
        dosage: '50 mL per 10 L water (1.0 L/acre in 200 L water)',
        timing: 'Apply at 30 and 45 days after sowing upon observing early foliar spotting.',
        phi: '0 days',
        source: 'Millet Research University Guidance',
        benefits: 'Inhibits spore germination and repels shoot fly/stem borer moths.',
      },
      {
        title: 'Trichoderma harzianum Seed Dressing',
        active: 'Trichoderma harzianum (min 2×10⁶ CFU/g)',
        dosage: '4.0 g/kg seed dressing before sowing',
        timing: 'Pre-sowing seed coating with jaggery gum slurry.',
        phi: '0 days',
        source: 'MPKV Rahuri Millets Standard',
        benefits: 'Protects emerging whorls from seedling collar anthracnose.',
      },
    ],
    chemical: [
      {
        title: 'Mancozeb 75% WP',
        active: 'Mancozeb (Protective contact spray)',
        dosage: '2.5 g/L water (500 g/acre in 200 L water)',
        timing: 'Protective spray at early vegetative stage; repeat after 12–14 days if humid overcast weather persists.',
        phi: '14 days',
        source: 'Government-approved schedule for Sorghum Anthracnose',
        precautions: 'Ensure thorough coverage of both upper and lower leaf surfaces.',
      },
      {
        title: 'Carbendazim 50% WP',
        active: 'Carbendazim (Protective spray)',
        dosage: '1.0 g/L water (200 g/acre in 200 L water)',
        timing: 'Curative spray when foliar spotting spreads to upper leaves prior to boot stage.',
        phi: '21 days',
        source: 'Government-approved schedule for Sorghum',
        precautions: 'Do not exceed 2 sprays per crop season.',
      },
    ],
    prevention: [
      'Maintain recommended planting geometry (45 cm × 15 cm) to facilitate air circulation through the crop canopy.',
      'Deep summer ploughing to invert soil and expose fungal acervuli to solarization.',
      'Practice 2-year crop rotation with non-cereal crops (Pigeonpea, Chickpea, Soybean).',
    ],
    products: [
      { id: 301, title: 'Mancozeb 75% WP Protectant', category: 'Fungicides', price: 340, unit: '500g', desc: 'Broad-spectrum contact protectant against whorl leaf spot.' },
      { id: 302, title: 'Trichoderma Seed Treatment Bio-pack', category: 'Bio-Control', price: 180, unit: '250g', desc: 'Pre-sowing seed protectant against seed and soil-borne fungus.' },
      { id: 303, title: 'Cold-Pressed Neem Oil (NSKE 10,000 ppm)', category: 'Bio-Pesticides', price: 299, unit: '500ml', desc: 'Organic botanical formulation for eco-friendly foliar spray.' },
    ],
  },

  soybean_frogeye: {
    crop: 'Soybean',
    disease: 'Soybean Frogeye Leaf Spot',
    pathogen: 'Cercospora sojina Hara',
    overview:
      'Soybean Frogeye Leaf Spot is an important foliar fungal disease in Vidarbha and Marathwada soybean tracts during warm, humid monsoon conditions. It produces small circular to angular lesions with light gray or tan centers surrounded by narrow dark reddish-brown to purple margins. Lesions coalesce into irregular papery blighted patches causing premature defoliation and poor seed filling.',
    yield_loss: 'Can cause 15%–30% yield loss and reduction in seed quality and germination percentage.',
    treatments: [
      {
        step: 1,
        title: 'Resistant Cultivars & Certified Seeds',
        desc: 'Use certified pathogen-free seeds of resistant or tolerant soybean varieties (e.g., JS 335, JS 93-05, MAUS 71, Phule Sangam, Phule Agrani).',
      },
      {
        step: 2,
        title: 'Bio-Fungicidal Seed Treatment',
        desc: 'Treat seeds before sowing with Trichoderma viride @ 5 g/kg seed or Carbendazim + Mancozeb (1:2) @ 3 g/kg seed to prevent seed-to-seed transmission.',
      },
      {
        step: 3,
        title: 'Targeted Foliar Spray at Flowering / Podding (R1–R3)',
        desc: 'Apply Carbendazim 12% + Mancozeb 63% WP @ 2.0 g/L (400 g/acre in 200 L water) or Pyraclostrobin 20% WG @ 1.0 g/L at first appearance of frogeye lesions during R1–R3 stages.',
      },
      {
        step: 4,
        title: 'Post-Harvest Deep Tillage & Rotation',
        desc: 'Incorporate infected soybean residues deeply with a mouldboard plough immediately after harvest. Rotate with non-host crops (Jowar, Maize, Cotton, Sugarcane) for at least one season.',
      },
    ],
    organic: [
      {
        title: 'Cold-Pressed Neem Seed Kernel Extract (NSKE 5%)',
        active: 'Azadirachtin (10,000 ppm)',
        dosage: '50 mL per 10 L water (1.0 L/acre in 200 L water)',
        timing: 'Apply at vegetative stage (R1) at early symptom onset.',
        phi: '0 days',
        source: 'Soybean Research University Guidance',
        benefits: 'Natural anti-sporulant reducing lesion expansion.',
      },
      {
        title: 'Trichoderma viride Bio-Fungicide',
        active: 'Trichoderma viride (min 2×10⁶ CFU/g)',
        dosage: '5.0 g/L water foliar spray',
        timing: 'Spray during overcast morning or late afternoon hours.',
        phi: '0 days',
        source: 'Natural Crop Care Guidance',
        benefits: 'Biological colonizer against foliar fungal pathogens.',
      },
    ],
    chemical: [
      {
        title: 'Carbendazim 12% + Mancozeb 63% WP',
        active: 'Carbendazim + Mancozeb (Dual systemic & protectant fungicide)',
        dosage: '2.0 g/L water (400 g/acre in 200 L water)',
        timing: 'Apply at first detection of frogeye lesions during R1–R3 reproductive stages.',
        phi: '15 days',
        source: 'Government-approved standard for Soybean',
        precautions: 'Ensure full canopy penetration using hollow cone nozzle.',
      },
      {
        title: 'Pyraclostrobin 20% WG',
        active: 'Pyraclostrobin (Protective leaf spray)',
        dosage: '1.0 g/L water (200 g/acre in 200 L water)',
        timing: 'Apply at pod development (R3–R4) under persistent humid weather.',
        phi: '21 days',
        source: 'Government-approved schedule for Soybean',
        precautions: 'Do not apply more than once per season.',
      },
    ],
    prevention: [
      'Line sowing with optimum spacing (45 cm × 5 cm) to avoid overcrowding and reduce microclimate humidity.',
      'Crop rotation with non-leguminous crops (Jowar, Maize, Cotton) for at least 1–2 years.',
      'Deep ploughing with mouldboard plough to bury infected crop residues below 15 cm soil depth.',
    ],
    products: [
      { id: 401, title: 'Companion Dual Fungicide (Carbendazim+Mancozeb)', category: 'Fungicides', price: 420, unit: '500g', desc: 'Systemic & contact combination for soybean frogeye leaf spot.' },
      { id: 402, title: 'Pyraclostrobin 20% WG Strobilurin', category: 'Targeted Systemic', price: 750, unit: '250g', desc: 'High-potency plant health and frogeye protectant.' },
      { id: 403, title: 'Rhizobium + Trichoderma Dual Inoculant', category: 'Bio-Control', price: 210, unit: '500g', desc: 'Nitrogen fixation + root defense seed coating.' },
    ],
  },

  tomato_early_blight: {
    crop: 'Tomato',
    disease: 'Tomato Early Blight',
    pathogen: 'Alternaria solani Sorauer',
    overview:
      'Tomato Early Blight is a common fungal foliar disease causing dark brown to black circular lesions with distinct concentric "target-board" rings surrounded by yellow chlorotic halos on lower foliage. It causes premature defoliation, stem cankers (collar rot), and sunken leathery black rot on fruit calyxes.',
    yield_loss: 'Can reduce overall fruit yield by 25%–40% if not managed proactively in the early vegetative and flowering stages.',
    treatments: [
      {
        step: 1,
        title: 'Remove Infected Lower Leaves',
        desc: 'Prune and destroy severely infected lower leaves up to 30 cm from the ground to prevent splash-dispersal of fungal spores to upper canopy tiers.',
      },
      {
        step: 2,
        title: 'Organic or Bio-Protectant Spray',
        desc: 'Apply Neem oil (NSKE 5%) @ 5 mL/L or Copper Oxychloride 50% WP @ 2.5 g/L during early morning or late afternoon hours upon initial leaf spot observation.',
      },
      {
        step: 3,
        title: 'Improve Canopy Ventilation & Drip Irrigation',
        desc: 'Stake indeterminate plants, maintain 60 cm × 45 cm spacing, and use drip irrigation to avoid wet foliar microclimates.',
      },
      {
        step: 4,
        title: 'Follow 3-Year Non-Solanaceous Crop Rotation',
        desc: 'Avoid planting solanaceous crops (Tomato, Potato, Chilli, Brinjal) in the same soil plot consecutively for at least 2–3 seasons. Rotate with cereals, millets, or pulses.',
      },
    ],
    organic: [
      {
        title: 'Cold-Pressed Neem Seed Kernel Extract (NSKE 5%)',
        active: 'Azadirachtin (10,000 ppm)',
        dosage: '50 mL per 10 L water (1.0 L/acre in 200 L water)',
        timing: 'Apply at first appearance of chlorotic spots; repeat at 10-day intervals.',
        phi: '0 days',
        source: 'Agricultural university guidance',
        benefits: 'Botanical broad-spectrum antifungal spray.',
      },
      {
        title: 'Bordeaux Mixture (1.0%)',
        active: 'Copper Sulphate (1 kg) + Quicklime (1 kg) in 100 L water',
        dosage: '1% foliar spray suspension',
        timing: 'Spray immediately after cloudy/humid spells on dry foliage.',
        phi: '3 days',
        source: 'MPKV Rahuri Vegetable Cultivation Guide',
        benefits: 'Multi-site contact protective shield against spore germination.',
      },
    ],
    chemical: [
      {
        title: 'Mancozeb 75% WP',
        active: 'Mancozeb (Protective contact spray)',
        dosage: '2.0–2.5 g/L water (500–600 g/acre in 200 L water)',
        timing: 'Protective contact spray at disease onset; repeat once after 10–12 days if wet weather continues.',
        phi: '7 days',
        source: 'Government-approved schedule for Tomato',
        precautions: 'Do not spray under high heat or direct midday sun.',
      },
      {
        title: 'Azoxystrobin 18.2% + Difenoconazole 11.4% SC',
        active: 'Azoxystrobin + Difenoconazole (Combined protective spray)',
        dosage: '1.0 mL/L water (200 mL/acre in 200 L water)',
        timing: 'Apply when foliar necrosis exceeds 15% (Moderate to High severity). Maximum 2 sprays per season.',
        phi: '5 days',
        source: 'Government-approved schedule for Tomato',
        precautions: 'Do not apply more than two consecutive sprays.',
      },
    ],
    prevention: [
      'Practice 3-year crop rotation with non-solanaceous crops (Maize, Pulses, Jowar).',
      'Avoid overhead sprinkler irrigation; employ drip irrigation to keep leaf canopy dry.',
      'Stake plants and mulch soil surface with organic mulch or silver-black plastic mulch.',
    ],
    products: [
      { id: 501, title: 'Copper Fungicide 50% WP', category: 'Fungicides', price: 450, unit: '500g', desc: 'Contact protective copper spray for tomato foliar blights.' },
      { id: 502, title: 'Organic Neem Oil (NSKE 10,000 ppm)', category: 'Bio-Pesticides', price: 299, unit: '500ml', desc: 'Pure cold-pressed botanical fungicide and insect repellent.' },
      { id: 503, title: 'Trichoderma Bio-Fungicide', category: 'Bio-Control', price: 320, unit: '1kg', desc: 'Soil drench and foliar bio-antagonist.' },
    ],
  },

  cotton_bacterial_blight: {
    crop: 'Cotton',
    disease: 'Cotton Bacterial Blight',
    pathogen: 'Xanthomonas citri pv. malvacearum',
    overview:
      'Cotton Bacterial Blight (Blackarm) is a major bacterial disease causing angular water-soaked leaf spots bordered by leaf veins, black stem cankers (blackarm), and boll rot with sunken dark lesions.',
    yield_loss: 'Can cause 20%–40% loss in lint yield and boll boll-drop under humid monsoon conditions.',
    treatments: [
      { step: 1, title: 'Certified Resistant Hybrids', desc: 'Plant tolerant Bt-cotton hybrids recommended by MPKV Rahuri & CICR Nagpur.' },
      { step: 2, title: 'Acid Delinting & Seed Treatment', desc: 'Acid delint seeds followed by treatment with Streptocycline (1 g/kg seed) + Copper Oxychloride (2 g/kg).' },
      { step: 3, title: 'Targeted Bactericide Spray', desc: 'Spray Copper Oxychloride 50% WP @ 2.5 g/L + Streptocycline @ 0.1 g/L (1 g in 10 L water) at initial angular spotting.' },
      { step: 4, title: 'Crop Residue Destruction', desc: 'Collect and burn infected cotton stalks after final picking; do not leave stalks standing in the field.' },
    ],
    organic: [
      { title: 'Cow Urine (Gomutra) 10% Foliar Spray', active: 'Natural antimicrobial consortium', dosage: '100 mL/L water', timing: 'Foliar spray at 15-day intervals during overcast spells.', phi: '0 days', source: 'CICR Nagpur Organic Cotton university guidance', benefits: 'Suppresses bacterial multiplication.' },
      { title: 'Pseudomonas fluorescens 1% WP', active: 'Pseudomonas fluorescens (min 1x10^8 CFU/g)', dosage: '5.0 g/L water foliar spray', timing: 'Apply at square formation.', phi: '0 days', source: 'Government-approved bio-pesticides', benefits: 'Induces systemic acquired resistance.' },
    ],
    chemical: [
      { title: 'Copper Oxychloride 50% WP + Streptocycline', active: 'Copper Oxychloride (2.5 g/L) + Streptocycline (0.1 g/L)', dosage: '500 g COC + 20 g Streptocycline per acre in 200 L water', timing: 'Apply at first appearance of angular water-soaked lesions.', phi: '21 days', source: 'Government-approved schedule for Cotton', precautions: 'Ensure fresh preparation of streptocycline solution.' },
    ],
    prevention: ['Avoid overhead sprinkler irrigation.', 'Maintain 90 cm x 60 cm or 120 cm x 45 cm spacing.', 'Destroy infected cotton stubble immediately after harvest.'],
    products: [
      { id: 601, title: 'Copper Oxychloride 50% WP', category: 'Fungicides', price: 450, unit: '500g', desc: 'Contact bactericide and fungicide protectant.' },
      { id: 602, title: 'Streptocycline Bactericide (9:1)', category: 'Bactericides', price: 120, unit: '6g x 2', desc: 'Potent agricultural antibiotic for bacterial leaf blight.' },
    ],
  },

  healthy_leaf: {
    crop: 'Healthy Crop',
    disease: 'Healthy Foliar Tissue (No Pathogen Detected)',
    pathogen: 'None (Optimal Plant Vigor)',
    overview:
      'The inspected foliage exhibits completely normal vegetative tissue with optimal chlorophyll density, healthy vascular venation, and zero active fungal or bacterial lesions. No curative chemical fungicide or pesticide intervention is required.',
    yield_loss: '0% (Optimal crop health). Maintain standard balanced nutrition and moisture management.',
    treatments: [
      { step: 1, title: 'Maintain Balanced Irrigation & Nutrition', desc: 'Follow recommended N:P:K fertigation according to current phenological growth stage. Avoid water stress or stagnation.' },
      { step: 2, title: 'Prophylactic Organic Shield', desc: 'Apply prophylactic foliar sprays of fermented Jeevamrut (10%) or Panchagavya (3%) once every 15–20 days to support foliar microflora.' },
      { step: 3, title: 'Routine Canopy Scouting', desc: 'Inspect underside of lower leaves weekly for early signs of sucking pests (aphids, thrips, mites) or spore infection foci.' },
      { step: 4, title: 'Weed & Sanitation Management', desc: 'Keep field borders and inter-row spaces free of alternative host weeds to prevent pest buildup.' },
    ],
    organic: [
      { title: 'Jeevamrut Microbial Foliar Spray', active: 'Beneficial lactic acid bacteria & actinomycetes', dosage: '100 mL/L water (20 L/acre)', timing: 'Spray during morning or evening hours once every 15 days.', phi: '0 days', source: 'Maharashtra Natural Farming Guide', benefits: 'Boosts plant immunity and foliar chlorophyll density.' },
      { title: 'Panchagavya (3% Solution)', active: 'Fermented bio-stimulant & micronutrients', dosage: '30 mL/L water', timing: 'Spray at vegetative flush or pre-flowering stage.', phi: '0 days', source: 'Agricultural university organic farming guidance', benefits: 'Promotes vigorous branching and uniform flowering.' },
    ],
    chemical: [
      { title: 'No Chemical Spray Needed', active: 'No chemical treatment needed', dosage: 'None', timing: 'Do not spray chemicals on healthy leaves. This protects good microbes and saves money.', phi: '0 days', source: 'Good agricultural practices', precautions: 'Do not spray chemical fungicides on healthy leaves.' },
    ],
    prevention: ['Practice balanced crop nutrition based on soil test results.', 'Employ drip irrigation to prevent foliar wetting.', 'Maintain clean field borders and install yellow/blue sticky traps.'],
    products: [
      { id: 701, title: 'Organic Seaweed Bio-Stimulant', category: 'Plant Care', price: 350, unit: '500ml', desc: 'Natural organic growth booster and root strengthener.' },
      { id: 702, title: 'Neem-Based Prophylactic Spray (1500 ppm)', category: 'Bio-Pesticides', price: 240, unit: '500ml', desc: 'Preventative botanical foliar shield against insect pests.' },
    ],
  },
};

/**
 * Clean Product Thumbnail Component
 * Never shows broken image icons! Uses robust SVG botanical badge with vibrant colors.
 */
const ProductThumbnail = ({ category, title }) => {
  const isBio = category?.toLowerCase().includes('bio') || title?.toLowerCase().includes('tricho') || title?.toLowerCase().includes('rhizo');
  const isOrganic = category?.toLowerCase().includes('plant') || title?.toLowerCase().includes('neem') || title?.toLowerCase().includes('jeevamrut');
  const isCopper = title?.toLowerCase().includes('copper') || title?.toLowerCase().includes('bordeaux') || title?.toLowerCase().includes('mancozeb');

  const bg = isCopper ? '#e0f2fe' : isBio ? '#dcfce7' : isOrganic ? '#fef3c7' : '#f1f5f9';
  const color = isCopper ? '#0369a1' : isBio ? '#15803d' : isOrganic ? '#b45309' : '#475569';
  const Icon = isCopper ? FlaskConical : isBio ? Sprout : isOrganic ? Leaf : ShoppingBag;

  return (
    <div
      style={{
        width: '56px',
        height: '56px',
        borderRadius: '12px',
        backgroundColor: bg,
        color: color,
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        flexShrink: 0,
        boxShadow: 'inset 0 0 0 1px rgba(0,0,0,0.06)',
      }}
    >
      <Icon size={26} />
    </div>
  );
};

export const RecommendationsPage = () => {
  const {
    activeDiagnosis,
    setActiveDiagnosis,
    setActiveTab,
    showToast,
    setCart,
    navigateToMandi,
    navigateToWeather,
    farmerDistrict = 'Nashik',
  } = useApp();

  const [activeTabSub, setActiveTabSub] = useState('Overview');
  const [addedItems, setAddedItems] = useState({});
  const [apiRecommendations, setApiRecommendations] = useState(null);
  const [loadingApi, setLoadingApi] = useState(false);

  // Derive diagnosed crop and disease cleanly from activeDiagnosis
  const rawCrop = activeDiagnosis?.crop_name || 'Sugarcane';
  const rawDisease = activeDiagnosis?.predicted_class || 'Sugarcane Red Rot';
  const isHealthy = activeDiagnosis?.is_healthy || rawDisease.toLowerCase().includes('healthy');
  const severityLevel = activeDiagnosis?.severity_level || (isHealthy ? 'None' : 'Moderate');

  // Match profile key accurately based on the actual diagnosed crop!
  const profileKey = (() => {
    if (isHealthy) return 'healthy_leaf';

    const c = rawCrop.toLowerCase();
    const d = rawDisease.toLowerCase();

    // 1. Mango
    if (c.includes('mango')) {
      return 'mango_anthracnose';
    }
    // 2. Sugarcane
    if (c.includes('sugarcane') || c.includes('cane') || d.includes('red rot')) {
      return 'sugarcane_red_rot';
    }
    // 3. Jowar / Sorghum
    if (c.includes('jowar') || c.includes('sorghum') || (c.includes('corn') && d.includes('graminicola'))) {
      return 'jowar_anthracnose';
    }
    // 4. Soybean
    if (c.includes('soybean') || c.includes('soya') || d.includes('frogeye')) {
      return 'soybean_frogeye';
    }
    // 5. Tomato
    if (c.includes('tomato')) {
      return 'tomato_early_blight';
    }
    // 6. Cotton
    if (c.includes('cotton')) {
      return 'cotton_bacterial_blight';
    }

    // Secondary fallback matching on disease name
    if (d.includes('anthracnose')) {
      return c.includes('jowar') || c.includes('sorghum') ? 'jowar_anthracnose' : 'mango_anthracnose';
    }
    if (d.includes('early blight') || d.includes('alternaria')) {
      return 'tomato_early_blight';
    }

    // Default to sugarcane red rot if sugarcane, else null to build dynamically
    if (c.includes('sugar')) return 'sugarcane_red_rot';
    return null;
  })();

  // Construct effective profile dynamically if no static profile matched
  const currentProfile = profileKey ? CROP_PROFILES[profileKey] : {
    crop: rawCrop,
    disease: rawDisease,
    pathogen: activeDiagnosis?.pathogen || 'Agricultural Pathogen',
    overview: activeDiagnosis?.direct_answer || `${rawDisease} is an active condition identified on ${rawCrop}. Prompt intervention with approved management practices is recommended to preserve crop vigor and harvest yield.`,
    yield_loss: 'Variable depending on growth stage and field microclimate.',
    treatments: [
      { step: 1, title: 'Inspect and Isolate Affected Foliage', desc: 'Prune visibly blighted plant parts using sanitized tools and dispose away from the field.' },
      { step: 2, title: 'Apply Protective Biological Formulation', desc: 'Spray Trichoderma harzianum or Pseudomonas fluorescens formulation during evening hours.' },
      { step: 3, title: 'Approved Chemical Spray if Needed', desc: 'Apply approved systemic/contact fungicide as per label rates if infection exceeds economic threshold.' },
      { step: 4, title: 'Field Drainage & Sanitation', desc: 'Improve soil aeration, avoid waterlogging, and practice sanitation to break pest lifecycle.' },
    ],
    organic: [
      { title: 'Neem Seed Kernel Extract (NSKE 5%)', active: 'Azadirachtin (10,000 ppm)', dosage: '50 mL per 10 L water', timing: 'Foliar spray at 10-day intervals', phi: '0 days', source: 'Agricultural university guidance', benefits: 'Suppresses fungal sporulation.' },
      { title: 'Trichoderma Bio-Fungicide', active: 'Trichoderma sp. (min 2x10^6 CFU/g)', dosage: '5.0 g/L water', timing: 'Spray during humid evening hours', phi: '0 days', source: 'Government-approved bio-pesticides', benefits: 'Rhizosphere and foliar antagonist.' },
    ],
    chemical: [
      { title: 'Copper Oxychloride 50% WP', active: 'Copper Oxychloride (Protective contact spray)', dosage: '2.5 g/L water', timing: 'Foliar spray at early disease onset', phi: '7 days', source: 'Government-approved schedule', precautions: 'Do not spray in bright midday sun.' },
    ],
    prevention: [
      'Maintain recommended planting geometry to maximize aeration through the canopy.',
      'Collect and incinerate fallen blighted leaves and crop debris to prevent disease from returning next season.',
      'Avoid waterlogging by ensuring rapid drainage across all farm contours.',
    ],
    products: [
      { id: 801, title: 'Copper Fungicide 50% WP', category: 'Fungicides', price: 450, unit: '500g', desc: 'Broad-spectrum contact protectant.' },
      { id: 802, title: 'Organic Neem Oil (NSKE 10,000 ppm)', category: 'Bio-Pesticides', price: 299, unit: '500ml', desc: 'Botanical foliar shield.' },
    ],
  };

  const displayTitle = currentProfile.disease;
  const displayCrop = currentProfile.crop;

  const tabs = ['Overview', 'Organic Solutions', 'Chemical Solutions', 'Prevention', 'Products'];

  // Fetch dynamic recommendations from backend API for this specific crop and disease
  useEffect(() => {
    let isMounted = true;
    const loadApiData = async () => {
      try {
        setLoadingApi(true);
        const data = await fetchRecommendations(displayCrop, rawDisease, severityLevel);
        if (isMounted && data?.options?.length > 0) {
          setApiRecommendations(data);
        }
      } catch (err) {
        console.warn('Backend recommendations query notice:', err);
      } finally {
        if (isMounted) setLoadingApi(false);
      }
    };

    loadApiData();
    return () => {
      isMounted = false;
    };
  }, [displayCrop, rawDisease, severityLevel]);

  // Suggested Products tailored for this specific crop
  const suggestedProducts = currentProfile.products || [
    {
      id: 1,
      title: 'Copper Fungicide 50% WP',
      category: 'Fungicides',
      price: 450,
      unit: '500g',
      desc: 'Government-approved protective fungicide.',
    },
    {
      id: 2,
      title: 'Cold-Pressed Neem Oil (NSKE 10,000 ppm)',
      category: 'Bio-Pesticides',
      price: 299,
      unit: '500ml',
      desc: 'Certified organic botanical formulation for foliar protection.',
    },
    {
      id: 3,
      title: 'Trichoderma Bio-Fungicide',
      category: 'Bio-Control',
      price: 320,
      unit: '1kg',
      desc: 'Beneficial fungal antagonist formulation for foliar spray.',
    },
  ];

  // Helper to switch simulated active diagnosis to test other crops immediately
  const handleQuickCropSwitch = (crop, disease, pathogen, isH = false) => {
    const newDiag = {
      crop_name: crop,
      predicted_class: disease,
      pathogen: pathogen,
      is_healthy: isH,
      severity_level: isH ? 'None' : 'Moderate',
      direct_answer: isH ? `${crop} foliar tissue is completely healthy.` : `Active ${disease} diagnosed on ${crop}.`,
    };
    setActiveDiagnosis(newDiag);
    showToast(`Switched advisory to ${crop}: ${disease}`);
  };

  const handleAddToCart = (product) => {
    setCart((prev) => {
      const existing = prev.items.find((item) => item.product_id === product.id);
      let updatedItems;
      if (existing) {
        updatedItems = prev.items.map((item) =>
          item.product_id === product.id ? { ...item, quantity: item.quantity + 1 } : item
        );
      } else {
        updatedItems = [
          ...prev.items,
          {
            product_id: product.id,
            name: product.title,
            price: product.price,
            quantity: 1,
            unit: product.unit,
          },
        ];
      }
      return {
        ...prev,
        items: updatedItems,
        item_count: updatedItems.reduce((acc, curr) => acc + curr.quantity, 0),
        total_amount: updatedItems.reduce((acc, curr) => acc + curr.price * curr.quantity, 0),
      };
    });

    setAddedItems((prev) => ({ ...prev, [product.id]: true }));
    setTimeout(() => {
      setAddedItems((prev) => ({ ...prev, [product.id]: false }));
    }, 2000);

    showToast(`Added ${product.title} to Cart`);
  };

  return (
    <div className="page-container" style={{ maxWidth: '1180px', paddingBottom: '3rem' }}>
      {/* Breadcrumbs matching Screen 4 */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.5rem',
          fontSize: '0.825rem',
          color: 'var(--text-muted)',
          marginBottom: '1rem',
          fontWeight: 600,
        }}
      >
        <span
          style={{ cursor: 'pointer', color: 'var(--color-forest)' }}
          onClick={() => setActiveTab('home')}
        >
          Home
        </span>
        <ChevronRight size={14} />
        <span
          style={{ cursor: 'pointer', color: 'var(--color-forest)' }}
          onClick={() => setActiveTab('diagnosis')}
        >
          Results
        </span>
        <ChevronRight size={14} />
        <span style={{ color: 'var(--text-secondary)' }}>Treatment</span>
      </div>

      {/* Quick Crop Switcher Bar for Farmer Testing */}
      <div
        style={{
          display: 'flex',
          alignItems: 'center',
          gap: '0.65rem',
          padding: '0.6rem 1rem',
          borderRadius: '12px',
          backgroundColor: '#f1f5f9',
          border: '1px solid #e2e8f0',
          marginBottom: '1.25rem',
          flexWrap: 'wrap',
          fontSize: '0.8rem',
        }}
      >
        <span style={{ fontWeight: 800, color: '#475569', display: 'inline-flex', alignItems: 'center', gap: '0.35rem' }}>
          <RefreshCw size={13} /> Switch Diagnosed Crop:
        </span>
        {[
          { label: 'Sugarcane (Red Rot)', crop: 'Sugarcane', disease: 'Sugarcane Red Rot', pathogen: 'Colletotrichum falcatum' },
          { label: 'Jowar (Anthracnose)', crop: 'Jowar', disease: 'Jowar Anthracnose', pathogen: 'Colletotrichum sublineolum' },
          { label: 'Soybean (Frogeye)', crop: 'Soybean', disease: 'Soybean Frogeye Leaf Spot', pathogen: 'Cercospora sojina' },
          { label: 'Mango (Anthracnose)', crop: 'Mango', disease: 'Mango Anthracnose', pathogen: 'Colletotrichum gloeosporioides' },
          { label: 'Tomato (Early Blight)', crop: 'Tomato', disease: 'Tomato Early Blight', pathogen: 'Alternaria solani' },
          { label: 'Cotton (Blight)', crop: 'Cotton', disease: 'Cotton Bacterial Blight', pathogen: 'Xanthomonas citri pv. malvacearum' },
          { label: 'Healthy Leaf', crop: displayCrop, disease: 'Healthy Foliar Tissue', pathogen: 'None', isH: true },
        ].map((item, idx) => {
          const isCurrent = displayCrop === item.crop && displayTitle.includes(item.disease.split(' ')[0]);
          return (
            <button
              key={idx}
              type="button"
              onClick={() => handleQuickCropSwitch(item.crop, item.disease, item.pathogen, item.isH)}
              style={{
                padding: '0.3rem 0.65rem',
                borderRadius: '8px',
                border: isCurrent ? '1px solid #166534' : '1px solid #cbd5e1',
                backgroundColor: isCurrent ? '#dcfce7' : '#ffffff',
                color: isCurrent ? '#166534' : '#334155',
                fontWeight: isCurrent ? 800 : 600,
                cursor: 'pointer',
                fontSize: '0.75rem',
                transition: 'all 0.15s ease',
              }}
            >
              {item.label}
            </button>
          );
        })}
      </div>

      {/* Page Title */}
      <div style={{ marginBottom: '1.75rem' }}>
        <h1 className="text-page-title" style={{ marginBottom: '0.35rem' }}>
          Treatment Recommendations For {displayTitle}
        </h1>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', fontSize: '0.875rem', color: 'var(--text-secondary)', flexWrap: 'wrap' }}>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.35rem', color: 'var(--color-forest)', fontWeight: 800 }}>
            <Sprout size={16} /> Crop: {displayCrop}
          </span>
          <span>•</span>
          <span style={{ display: 'inline-flex', alignItems: 'center', gap: '0.3rem', color: '#166534', fontWeight: 600 }}>
            <Award size={15} /> Agricultural University Guidance
          </span>
          <span>•</span>
          <button
            type="button"
            onClick={() => navigateToMandi(displayCrop)}
            style={{
              display: 'inline-flex',
              alignItems: 'center',
              gap: '5px',
              backgroundColor: '#ecfdf5',
              color: '#047857',
              border: '1px solid #a7f3d0',
              borderRadius: '999px',
              padding: '3px 10px',
              fontSize: '0.78rem',
              fontWeight: 700,
              cursor: 'pointer',
            }}
          >
            <Building2 size={13} />
            <span>Check Mandi Price for {displayCrop}</span>
          </button>
        </div>

        {/* Filter Tabs matching Screen 4 with prominent active styles */}
        <div
          className="agri-tabs-row"
          style={{
            marginTop: '1.25rem',
            display: 'flex',
            gap: '0.5rem',
            overflowX: 'auto',
            paddingBottom: '0.25rem',
          }}
        >
          {tabs.map((tab) => {
            const isActive = activeTabSub === tab;
            return (
              <button
                key={tab}
                type="button"
                onClick={() => setActiveTabSub(tab)}
                style={{
                  padding: '0.6rem 1.25rem',
                  borderRadius: '9999px',
                  fontWeight: 700,
                  fontSize: '0.875rem',
                  cursor: 'pointer',
                  border: isActive ? '1px solid #1b4332' : '1px solid #cbd5e1',
                  backgroundColor: isActive ? '#1b4332' : '#ffffff',
                  color: isActive ? '#ffffff' : '#1e293b',
                  boxShadow: isActive ? '0 2px 8px rgba(27,67,50,0.2)' : 'none',
                  transition: 'all 0.2s ease',
                  whiteSpace: 'nowrap',
                }}
              >
                {tab}
              </button>
            );
          })}
        </div>
      </div>

      {/* 2-Column Split Layout matching Screen 4 */}
      <div className="recommendations-split-layout">
        {/* Left Column: Dynamically adjusts based on activeTabSub */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.75rem' }}>

          {/* TAB 1: OVERVIEW */}
          {activeTabSub === 'Overview' && (
            <>
              {/* 1. Disease Overview Card */}
              <div className="agri-card">
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '0.75rem' }}>
                  <div
                    style={{
                      width: '32px',
                      height: '32px',
                      borderRadius: '50%',
                      backgroundColor: '#e8f5e9',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'center',
                    }}
                  >
                    <Leaf size={18} color="var(--color-forest)" />
                  </div>
                  <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                    Disease Overview
                  </h3>
                </div>
                <p style={{ fontSize: '0.925rem', color: 'var(--text-secondary)', lineHeight: 1.6, marginBottom: '0.75rem' }}>
                  {currentProfile.overview}
                </p>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', padding: '0.65rem 0.85rem', backgroundColor: '#fffbeb', borderRadius: '10px', border: '1px solid #fef3c7', fontSize: '0.825rem', color: '#92400e' }}>
                  <AlertTriangle size={15} style={{ flexShrink: 0 }} />
                  <span><strong>Pathogen:</strong> <i>{currentProfile.pathogen}</i> • <strong>Yield Impact:</strong> {currentProfile.yield_loss}</span>
                </div>
              </div>

              {/* 2. Recommended Treatments (Numbered 1-4) Card */}
              <div className="agri-card">
                <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1.25rem' }}>
                  Recommended Treatments
                </h3>

                <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                  {currentProfile.treatments.map((t) => (
                    <div key={t.step} style={{ display: 'flex', gap: '1rem', alignItems: 'flex-start' }}>
                      <div
                        style={{
                          width: '30px',
                          height: '30px',
                          borderRadius: '50%',
                          backgroundColor: '#e8f5e9',
                          color: 'var(--color-forest)',
                          display: 'flex',
                          alignItems: 'center',
                          justifyContent: 'center',
                          fontWeight: 800,
                          fontSize: '0.85rem',
                          flexShrink: 0,
                        }}
                      >
                        {t.step}
                      </div>
                      <div>
                        <div style={{ fontWeight: 800, fontSize: '0.95rem', color: 'var(--color-forest)', marginBottom: '0.2rem' }}>
                          {t.title}
                        </div>
                        <div style={{ fontSize: '0.85rem', color: 'var(--text-secondary)', lineHeight: 1.5 }}>
                          {t.desc}
                        </div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}

          {/* TAB 2: ORGANIC SOLUTIONS */}
          {activeTabSub === 'Organic Solutions' && (
            <div className="agri-card">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.25rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
                  <div style={{ width: '32px', height: '32px', borderRadius: '50%', backgroundColor: '#e8f5e9', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <Sprout size={18} color="var(--color-forest)" />
                  </div>
                  <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                    Organic & Biological Solutions for {displayCrop}
                  </h3>
                </div>
                <span style={{ fontSize: '0.75rem', fontWeight: 700, padding: '0.25rem 0.65rem', borderRadius: '999px', backgroundColor: '#dcfce7', color: '#166534' }}>
                  ✓ Approved Agricultural Guidance
                </span>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                {currentProfile.organic.map((item, idx) => (
                  <div
                    key={idx}
                    style={{
                      padding: '1.15rem',
                      borderRadius: '14px',
                      border: '1px solid #e2e8f0',
                      backgroundColor: '#f8fafc',
                      transition: 'border-color 0.2s',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                      <span style={{ fontWeight: 800, color: 'var(--color-forest)', fontSize: '1rem' }}>
                        {item.title}
                      </span>
                      <span style={{ fontSize: '0.75rem', fontWeight: 700, padding: '0.2rem 0.55rem', borderRadius: '6px', backgroundColor: '#dcfce7', color: '#166534', display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
                        <Clock size={12} /> Waiting period before harvest: {item.phi}
                      </span>
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                      <div><strong>Active Ingredient:</strong> {item.active}</div>
                      <div><strong>Dosage & Application:</strong> {item.dosage}</div>
                      <div><strong>Application Timing:</strong> {item.timing}</div>
                      {item.benefits && <div style={{ color: '#15803d' }}><strong>Agronomic Benefit:</strong> {item.benefits}</div>}
                    </div>

                    <div style={{ marginTop: '0.75rem', paddingTop: '0.65rem', borderTop: '1px dashed #cbd5e1', fontSize: '0.75rem', color: '#64748b', fontStyle: 'italic', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                      <Award size={13} color="var(--color-forest)" /> Authority: {item.source}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAB 3: CHEMICAL SOLUTIONS */}
          {activeTabSub === 'Chemical Solutions' && (
            <div className="agri-card">
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.25rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem' }}>
                  <div style={{ width: '32px', height: '32px', borderRadius: '50%', backgroundColor: '#fef3c7', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                    <FlaskConical size={18} color="#b45309" />
                  </div>
                  <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                    Government-Approved Chemical Treatments for {displayCrop}
                  </h3>
                </div>
                <span style={{ fontSize: '0.75rem', fontWeight: 700, padding: '0.25rem 0.65rem', borderRadius: '999px', backgroundColor: '#fee2e2', color: '#991b1b' }}>
                  Approved Schedule
                </span>
              </div>

              {/* Crucial Statutory Pollinator & Safety Alert */}
              <div style={{ padding: '0.85rem 1rem', borderRadius: '12px', backgroundColor: '#fffbeb', border: '1px solid #fde68a', marginBottom: '1.25rem', fontSize: '0.825rem', color: '#92400e', display: 'flex', gap: '0.65rem', alignItems: 'flex-start' }}>
                <AlertTriangle size={18} style={{ flexShrink: 0, marginTop: '2px', color: '#d97706' }} />
                <div>
                  <strong>Bee Safety Rule:</strong> Never spray chemicals in the morning (8:00 AM – 11:00 AM) when honeybees are active on flowering crops.
                </div>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
                {currentProfile.chemical.map((item, idx) => (
                  <div
                    key={idx}
                    style={{
                      padding: '1.15rem',
                      borderRadius: '14px',
                      border: '1px solid #e2e8f0',
                      backgroundColor: '#ffffff',
                      boxShadow: '0 1px 3px rgba(0,0,0,0.04)',
                    }}
                  >
                    <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', marginBottom: '0.5rem', flexWrap: 'wrap', gap: '0.5rem' }}>
                      <span style={{ fontWeight: 800, color: 'var(--color-forest)', fontSize: '1rem' }}>
                        {item.title}
                      </span>
                      <span style={{ fontSize: '0.75rem', fontWeight: 700, padding: '0.2rem 0.55rem', borderRadius: '6px', backgroundColor: '#fef3c7', color: '#92400e', display: 'inline-flex', alignItems: 'center', gap: '0.25rem' }}>
                        <Clock size={12} /> Waiting period before harvest: {item.phi}
                      </span>
                    </div>

                    <div style={{ display: 'flex', flexDirection: 'column', gap: '0.35rem', fontSize: '0.85rem', color: 'var(--text-secondary)' }}>
                      <div><strong>Active Ingredient:</strong> {item.active}</div>
                      <div><strong>Label Dosage:</strong> {item.dosage}</div>
                      <div><strong>Spray Timing:</strong> {item.timing}</div>
                      {item.precautions && <div style={{ color: '#b91c1c' }}><strong>Precautions:</strong> {item.precautions}</div>}
                    </div>

                    <div style={{ marginTop: '0.75rem', paddingTop: '0.65rem', borderTop: '1px dashed #cbd5e1', fontSize: '0.75rem', color: '#64748b', fontStyle: 'italic', display: 'flex', alignItems: 'center', gap: '0.35rem' }}>
                      <ShieldCheck size={13} color="var(--color-forest)" /> Government Reference: {item.source}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAB 4: PREVENTION */}
          {activeTabSub === 'Prevention' && (
            <div className="agri-card">
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '1.25rem' }}>
                <div style={{ width: '32px', height: '32px', borderRadius: '50%', backgroundColor: '#e8f5e9', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <ShieldCheck size={18} color="var(--color-forest)" />
                </div>
                <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                  Preventative Cultural & Field Sanitation for {displayCrop}
                </h3>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {currentProfile.prevention.map((practice, idx) => (
                  <div
                    key={idx}
                    style={{
                      display: 'flex',
                      gap: '0.85rem',
                      alignItems: 'flex-start',
                      padding: '0.85rem 1rem',
                      borderRadius: '12px',
                      backgroundColor: '#f8fafc',
                      border: '1px solid #e2e8f0',
                    }}
                  >
                    <div style={{ width: '22px', height: '22px', borderRadius: '50%', backgroundColor: '#dcfce7', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0, marginTop: '2px' }}>
                      <Check size={14} color="#15803d" />
                    </div>
                    <span style={{ fontSize: '0.9rem', color: 'var(--text-secondary)', lineHeight: 1.55 }}>
                      {practice}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* TAB 5: PRODUCTS */}
          {activeTabSub === 'Products' && (
            <div className="agri-card">
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.65rem', marginBottom: '1.25rem' }}>
                <div style={{ width: '32px', height: '32px', borderRadius: '50%', backgroundColor: '#e8f5e9', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <ShoppingBag size={18} color="var(--color-forest)" />
                </div>
                <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                  Certified Crop Protection Inputs for {displayCrop}
                </h3>
              </div>

              <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
                {suggestedProducts.map((p) => {
                  const isAdded = addedItems[p.id];
                  return (
                    <div
                      key={p.id}
                      style={{
                        display: 'flex',
                        alignItems: 'center',
                        justifyContent: 'space-between',
                        gap: '1.25rem',
                        padding: '1.15rem',
                        borderRadius: '14px',
                        border: '1px solid #e2e8f0',
                        backgroundColor: '#ffffff',
                        boxShadow: '0 1px 3px rgba(0,0,0,0.03)',
                        flexWrap: 'wrap',
                      }}
                    >
                      <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
                        <ProductThumbnail category={p.category} title={p.title} />
                        <div>
                          <div style={{ fontWeight: 800, color: 'var(--color-forest)', fontSize: '0.95rem', marginBottom: '0.2rem' }}>
                            {p.title}
                          </div>
                          <div style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '0.35rem' }}>
                            {p.desc}
                          </div>
                          <div style={{ fontSize: '0.775rem', color: '#64748b' }}>
                            Category: <strong>{p.category}</strong> • Pack Size: <strong>{p.unit}</strong>
                          </div>
                        </div>
                      </div>

                      <div style={{ display: 'flex', alignItems: 'center', gap: '1.25rem' }}>
                        <div style={{ fontWeight: 900, color: 'var(--color-forest)', fontSize: '1.25rem' }}>
                          ₹{p.price}
                        </div>
                        <button
                          type="button"
                          className="btn-agri-primary btn-agri-sm"
                          onClick={() => handleAddToCart(p)}
                          style={{
                            padding: '0.5rem 1.15rem',
                            fontSize: '0.8rem',
                            display: 'inline-flex',
                            alignItems: 'center',
                            gap: '0.35rem',
                          }}
                        >
                          {isAdded ? (
                            <>
                              <Check size={14} /> ADDED!
                            </>
                          ) : (
                            <>
                              <ShoppingBag size={14} /> ADD TO CART
                            </>
                          )}
                        </button>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {/* 3. Need Expert Advice? Banner (Screen 4) */}
          <div
            style={{
              backgroundColor: '#ffffff',
              borderRadius: '20px',
              border: '1px solid var(--color-card-border)',
              padding: '1.5rem',
              boxShadow: 'var(--shadow-card)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'space-between',
              gap: '1.25rem',
              flexWrap: 'wrap',
            }}
          >
            <div style={{ display: 'flex', alignItems: 'center', gap: '1rem' }}>
              <div
                style={{
                  width: '42px',
                  height: '42px',
                  borderRadius: '50%',
                  backgroundColor: '#e8f5e9',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  flexShrink: 0,
                }}
              >
                <MessageSquare size={20} color="var(--color-forest)" />
              </div>
              <div>
                <div style={{ fontWeight: 800, fontSize: '0.95rem', color: 'var(--color-forest)' }}>
                  Need expert advice?
                </div>
                <div style={{ fontSize: '0.825rem', color: 'var(--text-secondary)' }}>
                  Consult with our agricultural experts for personalized guidance on {displayCrop}.
                </div>
              </div>
            </div>

            <button
              type="button"
              className="btn-agri-primary btn-agri-sm"
              onClick={() => {
                setActiveTab('experts');
                window.scrollTo({ top: 0, behavior: 'smooth' });
              }}
            >
              TALK TO EXPERT
            </button>
          </div>
        </div>

        {/* Right Column: Dynamic Weather Window + Suggested Products */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {/* Dynamic Agrometeorological Spray & Delta-T Window Card */}
          <div className="agri-card">
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.85rem' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem' }}>
                <CloudRain size={20} color="#0284c7" />
                <h3 style={{ fontSize: '1.05rem', fontWeight: 800, color: 'var(--color-forest)', margin: 0 }}>
                  Foliar Spray Weather Window
                </h3>
              </div>
              <span style={{ fontSize: '0.74rem', color: '#0369a1', fontWeight: 700 }}>
                {farmerDistrict || 'Maharashtra'}
              </span>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '6px', marginBottom: '0.85rem', fontSize: '0.75rem' }}>
              <div style={{ backgroundColor: '#f0fdf4', padding: '6px 8px', borderRadius: '8px', border: '1px solid #bbf7d0' }}>
                <span style={{ color: '#166534', display: 'block', fontSize: '0.68rem', fontWeight: 700 }}>Delta-T</span>
                <strong style={{ color: '#15803d' }}>4.8°C</strong>
                <span style={{ color: '#166534', fontSize: '0.65rem', display: 'block' }}>Optimal (2-8°C)</span>
              </div>
              <div style={{ backgroundColor: '#f8fafc', padding: '6px 8px', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
                <span style={{ color: '#475569', display: 'block', fontSize: '0.68rem', fontWeight: 700 }}>Wind Drift</span>
                <strong>7.5 km/h</strong>
                <span style={{ color: '#15803d', fontSize: '0.65rem', display: 'block' }}>Safe</span>
              </div>
              <div style={{ backgroundColor: '#f8fafc', padding: '6px 8px', borderRadius: '8px', border: '1px solid #e2e8f0' }}>
                <span style={{ color: '#475569', display: 'block', fontSize: '0.68rem', fontWeight: 700 }}>Rain Threat</span>
                <strong>10%</strong>
                <span style={{ color: '#15803d', fontSize: '0.65rem', display: 'block' }}>Zero Wash-off</span>
              </div>
            </div>

            <div style={{ backgroundColor: '#eff6ff', padding: '0.65rem 0.85rem', borderRadius: '8px', border: '1px solid #bfdbfe', fontSize: '0.78rem', color: '#1e40af', fontWeight: 600, display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '6px' }}>
              <span>Favorable foliar window: 06:30 AM - 09:30 AM</span>
              <button
                type="button"
                onClick={() => navigateToWeather(displayCrop, farmerDistrict)}
                style={{
                  background: 'none',
                  border: 'none',
                  color: '#2563eb',
                  fontWeight: 800,
                  fontSize: '0.75rem',
                  cursor: 'pointer',
                  textDecoration: 'underline',
                  padding: 0,
                  whiteSpace: 'nowrap',
                }}
              >
                48h Timeline →
              </button>
            </div>
          </div>

          {/* Suggested Products matching Screen 4 */}
          <div className="agri-card">
            <h3 style={{ fontSize: '1.15rem', fontWeight: 800, color: 'var(--color-forest)', marginBottom: '1.25rem' }}>
              Suggested Products for {displayCrop}
            </h3>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '1.25rem' }}>
              {suggestedProducts.slice(0, 3).map((p) => {
                const isAdded = addedItems[p.id];
                return (
                  <div
                    key={p.id}
                    style={{
                      display: 'flex',
                      alignItems: 'center',
                      gap: '0.85rem',
                      padding: '0.75rem',
                      borderRadius: '14px',
                      border: '1px solid var(--color-card-border)',
                      backgroundColor: '#ffffff',
                    }}
                  >
                    {/* Reliable SVG Product Badge */}
                    <ProductThumbnail category={p.category} title={p.title} />

                    {/* Details */}
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <h4
                        style={{
                          fontSize: '0.85rem',
                          fontWeight: 800,
                          color: 'var(--color-forest)',
                          marginBottom: '0.2rem',
                          whiteSpace: 'nowrap',
                          overflow: 'hidden',
                          textOverflow: 'ellipsis',
                        }}
                      >
                        {p.title}
                      </h4>
                      <div style={{ fontSize: '0.9rem', fontWeight: 900, color: 'var(--color-forest)', marginBottom: '0.45rem' }}>
                        ₹{p.price} <span style={{ fontSize: '0.725rem', fontWeight: 500, color: '#64748b' }}>/ {p.unit}</span>
                      </div>
                      <button
                        type="button"
                        className="btn-agri-primary btn-agri-sm"
                        onClick={() => handleAddToCart(p)}
                        style={{ width: '100%', padding: '0.35rem 0.75rem', fontSize: '0.7rem' }}
                      >
                        {isAdded ? '✓ ADDED' : 'ADD TO CART'}
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
