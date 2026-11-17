/**
 * Technical Namespace ('tech')
 * Holds relocated model identifiers, calibration metrics, benchmark statistics,
 * and academic citations so they remain accessible to evaluators without leaking
 * into the default farmer view.
 */

export const TECH_DICTIONARY = {
  models: {
    stage1: {
      name: 'MobileNetV3-Large (Stage 1 Crop ID)',
      architecture: 'MobileNetV3-Large (Custom linear classification head, 1024 hidden, dropout 0.2)',
      classes: 12,
      accuracy: '99.59%',
      macroF1: '0.9955',
      fieldZeroShotAccuracy: '88.56%',
      target: 'Crop species validation & Non-plant OOD rejection',
    },
    stage2_tomato: {
      name: 'ResNet-50 (Tomato Pathology Head)',
      architecture: 'torchvision ResNet-50 with post-hoc temperature scaling (T=1.34)',
      classes: 10,
      accuracy: '99.75%',
      calibratedECE: '7.21%',
      marginThreshold: 'p1 - p2 >= 0.12',
    },
    stage2_potato: {
      name: 'ResNet-50 (Potato Pathology Head)',
      architecture: 'torchvision ResNet-50 with temperature scaling (T=1.28)',
      classes: 3,
      accuracy: '99.69%',
      calibratedECE: '4.03%',
      marginThreshold: 'p1 - p2 >= 0.12',
    },
    stage2_pepper: {
      name: 'ResNet-50 (Pepper Pathology Head)',
      architecture: 'torchvision ResNet-50 with temperature scaling (T=1.19)',
      classes: 2,
      accuracy: '99.73%',
      calibratedECE: '3.11%',
      marginThreshold: 'p1 - p2 >= 0.12',
    },
    stage2_cotton: {
      name: 'ResNet-50 (Cotton Pathology Head)',
      architecture: 'torchvision ResNet-50 with temperature scaling (T=1.41)',
      classes: 4,
      accuracy: '98.49%',
      calibratedECE: '4.42%',
      marginThreshold: 'p1 - p2 >= 0.12',
    },
    stage2_sugarcane: {
      name: 'ResNet-50 (Sugarcane Pathology Head)',
      architecture: 'torchvision ResNet-50 with temperature scaling (T=1.37)',
      classes: 3,
      accuracy: '96.72%',
      calibratedECE: '7.36%',
      marginThreshold: 'p1 - p2 >= 0.12',
    },
  },
  datasets: {
    plantvillage: {
      name: 'PlantVillage Dataset',
      citation: 'Hughes & Salathé (2015), Penn State & EPFL',
      license: 'CC BY-SA 4.0',
      split: 'Deterministic group split (seed 42, 70/15/15)',
    },
    plantdoc: {
      name: 'PlantDoc In-the-Wild Field Dataset',
      citation: 'Singh et al. (2020), IIT Roorkee',
      license: 'Academic Open Dataset',
      images: 2598,
    },
    cotton: {
      name: 'Cotton Disease Benchmark Dataset',
      citation: 'CICR Nagpur & PDKV Akola, IEEE DataPort',
      license: 'IEEE Open Access',
      images: 1709,
    },
    sugarcane: {
      name: 'Maharashtra Sugarcane Pathology Dataset',
      citation: 'Mendeley Data, Western Maharashtra Sugarcane Stations',
      license: 'CC BY 4.0',
      images: 299,
    },
  },
  citations: {
    cibrc: 'Central Insecticides Board & Registration Committee (CIB&RC) Major Uses of Pesticides (MUP) 2026',
    icar_pop: 'ICAR & Maharashtra State Agricultural Universities (MPKV, PDKV, VNMKV, BSKKV) Package of Practices',
    bharat_gap: 'National Horticulture Board (NHB) Bharat GAP Operating Guidelines',
    open_meteo: 'Open-Meteo Weather API (ECMWF, GFS, DWD blended microclimate models)',
    data_gov: 'Agmarknet wholesale arrival feed via data.gov.in (OGDL)',
  },
};

export const getTechDetailsForCrop = (cropName) => {
  const c = (cropName || '').toLowerCase();
  if (c.includes('tomato')) return TECH_DICTIONARY.models.stage2_tomato;
  if (c.includes('potato')) return TECH_DICTIONARY.models.stage2_potato;
  if (c.includes('pepper') || c.includes('chilli')) return TECH_DICTIONARY.models.stage2_pepper;
  if (c.includes('cotton')) return TECH_DICTIONARY.models.stage2_cotton;
  if (c.includes('sugar')) return TECH_DICTIONARY.models.stage2_sugarcane;
  return TECH_DICTIONARY.models.stage1;
};

