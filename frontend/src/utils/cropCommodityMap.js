/**
 * Crop to Mandi APMC Commodity Mapping Table
 * Supports English, Marathi, and Hindi names with official Agmarknet commodity keys.
 */

export const CROP_COMMODITY_MAP = {
  Tomato: {
    en: 'Tomato',
    mr: 'टोमॅटो',
    hi: 'टमाटर',
    mandi: 'Tomato',
  },
  Potato: {
    en: 'Potato',
    mr: 'बटाटा',
    hi: 'आलू',
    mandi: 'Potato',
  },
  Onion: {
    en: 'Onion',
    mr: 'कांदा',
    hi: 'प्याज',
    mandi: 'Onion',
  },
  Cotton: {
    en: 'Cotton',
    mr: 'कापूस',
    hi: 'कपास',
    mandi: 'Cotton',
  },
  Mango: {
    en: 'Mango',
    mr: 'आंबा',
    hi: 'आम',
    mandi: 'Mango',
  },
  Rice: {
    en: 'Rice / Paddy',
    mr: 'भात / तांदूळ',
    hi: 'धान / चावल',
    mandi: 'Paddy(Dhan)',
  },
  Paddy: {
    en: 'Paddy',
    mr: 'भात / धान',
    hi: 'धान',
    mandi: 'Paddy(Dhan)',
  },
  Wheat: {
    en: 'Wheat',
    mr: 'गहू',
    hi: 'गेहूं',
    mandi: 'Wheat',
  },
  Sugarcane: {
    en: 'Sugarcane',
    mr: 'ऊस',
    hi: 'गन्ना',
    mandi: 'Jaggery (Gur)',
  },
  Soybean: {
    en: 'Soybean',
    mr: 'सोयाबीन',
    hi: 'सोयाबीन',
    mandi: 'Soyabean',
  },
  Soyabean: {
    en: 'Soybean',
    mr: 'सोयाबीन',
    hi: 'सोयाबीन',
    mandi: 'Soyabean',
  },
  Maize: {
    en: 'Maize / Corn',
    mr: 'मका',
    hi: 'मक्का',
    mandi: 'Maize',
  },
  Corn: {
    en: 'Corn',
    mr: 'मका',
    hi: 'मक्का',
    mandi: 'Maize',
  },
  Chilli: {
    en: 'Chilli',
    mr: 'हिरवी मिरची',
    hi: 'हरी मिर्च',
    mandi: 'Chilli Green',
  },
  'Chilli Green': {
    en: 'Green Chilli',
    mr: 'हिरवी मिरची',
    hi: 'हरी मिर्च',
    mandi: 'Chilli Green',
  },
  Pomegranate: {
    en: 'Pomegranate',
    mr: 'डाळिंब',
    hi: 'अनार',
    mandi: 'Pomegranate (Anar)',
  },
  'Pomegranate (Anar)': {
    en: 'Pomegranate',
    mr: 'डाळिंब',
    hi: 'अनार',
    mandi: 'Pomegranate (Anar)',
  },
  Banana: {
    en: 'Banana',
    mr: 'केळी',
    hi: 'केला',
    mandi: 'Banana',
  },
  Grapes: {
    en: 'Grapes',
    mr: 'द्राक्षे',
    hi: 'अंगूर',
    mandi: 'Grapes',
  },
  Orange: {
    en: 'Orange',
    mr: 'संत्रा',
    hi: 'संतरा',
    mandi: 'Orange (Santra)',
  },
  'Orange (Santra)': {
    en: 'Orange',
    mr: 'संत्रा',
    hi: 'संतरा',
    mandi: 'Orange (Santra)',
  },
  Apple: {
    en: 'Apple',
    mr: 'सफरचंद',
    hi: 'सेब',
    mandi: 'Apple',
  },
  Gram: {
    en: 'Gram / Chana',
    mr: 'हरभरा / चणा',
    hi: 'चना',
    mandi: 'Gram (Chana/Whole)',
  },
  Chana: {
    en: 'Gram / Chana',
    mr: 'हरभरा / चणा',
    hi: 'चना',
    mandi: 'Gram (Chana/Whole)',
  },
  'Gram (Chana/Whole)': {
    en: 'Gram / Chana',
    mr: 'हरभरा / चणा',
    hi: 'चना',
    mandi: 'Gram (Chana/Whole)',
  },
  Tur: {
    en: 'Tur / Arhar',
    mr: 'तूर',
    hi: 'अरहर / तूर',
    mandi: 'Arhar (Tur/Red Gram)(Whole)',
  },
  Arhar: {
    en: 'Tur / Arhar',
    mr: 'तूर',
    hi: 'अरहर / तूर',
    mandi: 'Arhar (Tur/Red Gram)(Whole)',
  },
  'Arhar (Tur/Red Gram)(Whole)': {
    en: 'Tur / Arhar',
    mr: 'तूर',
    hi: 'अरहर / तूर',
    mandi: 'Arhar (Tur/Red Gram)(Whole)',
  },
  Turmeric: {
    en: 'Turmeric',
    mr: 'हळद',
    hi: 'हल्दी',
    mandi: 'Turmeric',
  },
  Cashewnuts: {
    en: 'Cashewnuts',
    mr: 'काजू',
    hi: 'काजू',
    mandi: 'Cashewnuts',
  },
  Sapota: {
    en: 'Sapota (Chikoo)',
    mr: 'चीकू',
    hi: 'चीकू',
    mandi: 'Sapota (Chikoo)',
  },
  'Sapota (Chikoo)': {
    en: 'Sapota (Chikoo)',
    mr: 'चीकू',
    hi: 'चीकू',
    mandi: 'Sapota (Chikoo)',
  },
};

/**
 * Resolves any crop identifier string to its best matched Mandi commodity name.
 */
export function getMandiCommodityForCrop(cropName) {
  if (!cropName) return '';
  const clean = cropName.trim();
  // Exact match
  if (CROP_COMMODITY_MAP[clean]) {
    return CROP_COMMODITY_MAP[clean].mandi;
  }
  // Case-insensitive match
  const lower = clean.toLowerCase();
  for (const [key, val] of Object.entries(CROP_COMMODITY_MAP)) {
    if (key.toLowerCase() === lower || val.en.toLowerCase().includes(lower) || lower.includes(key.toLowerCase())) {
      return val.mandi;
    }
  }
  return clean;
}

/**
 * Gets localized label for crop
 */
export function getLocalizedCropName(cropName, language = 'English') {
  if (!cropName) return '';
  const clean = cropName.trim();
  const entry = CROP_COMMODITY_MAP[clean];
  if (!entry) return clean;
  if (language === 'Marathi') return entry.mr || entry.en;
  if (language === 'Hindi') return entry.hi || entry.en;
  return entry.en;
}

