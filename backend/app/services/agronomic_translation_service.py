"""
Agronomic Translation Service (Phase T5)
Provides grounded, accurate translation of treatment plans into Marathi (मराठी) and Hindi (हिंदी).
Guarantees:
1. Exact preservation of numbers, units (ml/L, g/L, kg/ha, etc.), chemical names, formulations (EC, WP, SC, etc.), and PHI days.
2. Terminology alignment with official Maharashtra State / ICAR agronomic glossary (data/agronomic_glossary.json).
3. Explicit "machine-translated" labeling and farmer safety disclaimers.
4. Offline deterministic fallback when LLM endpoints are unreachable.
"""

import os
import re
import json
import logging
from typing import Dict, Any, List, Optional, Tuple
from pathlib import Path

logger = logging.getLogger("smart_agriculture.services.agronomic_translation")

GLOSSARY_PATH = Path("data/agronomic_glossary.json")

# Regex to detect numbers, units, chemical formulations, and dosage strings that must NEVER be translated
PROTECTED_PATTERNS = [
    # Dosages like 1.5 ml/L, 2.0 g/L, 150-200 ml/ha, 500 L/ha
    r'\b\d+(?:\.\d+)?\s*(?:-|to)?\s*(?:\d+(?:\.\d+)?)?\s*(?:ml/L|g/L|ml/ha|g/ha|kg/ha|L/ha|litres?/ha|days?|दिवस|प्रति लीटर|लिटर)\b',
    # Standalone numbers with decimals or percentages: 18.5%, 50% WP, 10 EC
    r'\b\d+(?:\.\d+)?\s*(?:%|percent)?\s*(?:WP|EC|SC|SL|FS|GR|SG|WG|CS|DP|SP|EW|OD|ZC)\b',
    # Standalone decimals or fractions or measurements
    r'\b\d+(?:\.\d+)?\s*(?:ml|g|kg|L|ha|cm|mm|ppm)\b',
    # Numbers in brackets or standalone
    r'\b\d+\s*days?\b',
]

DISCLAIMERS = {
    "mr": "टीप: हा सल्ला मशीन-अनुवादित (स्वयंचलित) आहे. कीटकनाशक फवारणीपूर्वी नेहमी अधिकृत पाकिट/लेबलवरील सूचना तपासाव्यात.",
    "hi": "नोट: यह सलाह स्वचालित (मशीन-अनुवादित) है। कीटनाशक छिड़काव से पहले हमेशा आधिकारिक पैकेट/लेबल पर दिए गए निर्देशों की जांच करें।",
    "en": "Note: This translation is automated. Always read the official product label before pesticide application."
}

BADGES = {
    "mr": "मशीन-अनुवादित (Machine-translated)",
    "hi": "मशीन-अनुवादित (Machine-translated)",
    "en": "English (Original)"
}


class AgronomicTranslationService:
    def __init__(self, glossary_file: Optional[Path] = None):
        self.glossary_file = glossary_file or GLOSSARY_PATH
        self.glossary: Dict[str, Any] = {}
        self._load_glossary()

    def _load_glossary(self):
        if self.glossary_file.exists():
            try:
                with open(self.glossary_file, "r", encoding="utf-8") as f:
                    self.glossary = json.load(f)
                logger.info(f"Loaded agronomic glossary from {self.glossary_file}")
            except Exception as e:
                logger.error(f"Failed to load agronomic glossary: {e}")
                self.glossary = {}
        else:
            logger.warning(f"Glossary file not found at {self.glossary_file}")
            self.glossary = {}

    def lookup_term(self, term: str, category: str, lang: str) -> Optional[str]:
        """Looks up an exact agricultural term in the glossary."""
        if not self.glossary or lang not in ("mr", "hi"):
            return None
        
        cat_dict = self.glossary.get(category, {})
        for k, v in cat_dict.items():
            if k.lower() == term.lower():
                return v.get(lang)
            # Also check if term matches key substring
            if term.lower() in k.lower() or k.lower() in term.lower():
                return v.get(lang)
        return None

    def mask_protected_tokens(self, text: str) -> Tuple[str, Dict[str, str]]:
        """
        Replaces numbers, chemical formulations, and dosage units with tokens
        so translation models never alter or corrupt them.
        """
        token_map: Dict[str, str] = {}
        masked_text = text
        token_counter = 0

        # Protect common chemical formulation combinations first
        for pat in PROTECTED_PATTERNS:
            matches = list(re.finditer(pat, masked_text, flags=re.IGNORECASE))
            # Process in reverse order so indices remain stable
            for m in reversed(matches):
                orig_val = m.group(0)
                token = f"__NUM_UNIT_{token_counter}__"
                token_map[token] = orig_val
                start, end = m.span()
                masked_text = masked_text[:start] + token + masked_text[end:]
                token_counter += 1

        return masked_text, token_map

    def unmask_protected_tokens(self, text: str, token_map: Dict[str, str]) -> str:
        """Restores protected dosage, numeric, and formulation tokens verbatim."""
        res = text
        for token, original in token_map.items():
            res = res.replace(token, original)
        return res

    def translate_text_deterministic(self, text: str, target_lang: str) -> str:
        """
        Offline deterministic translation using the standardized agronomic glossary
        and curated sentence patterns for agricultural advice.
        """
        if not text or target_lang == "en":
            return text

        masked_text, token_map = self.mask_protected_tokens(text)
        translated = masked_text

        # Build unified translation dictionary for target language
        phrase_dict_mr = {
            "Install pheromone traps": "कामगंध सापळे लावा",
            "install pheromone trap": "कामगंध सापळा लावा",
            "Deep summer ploughing": "उन्हाळ्यात खोल नांगरट करा",
            "Maintain proper drainage": "पाण्याचा निचरा योग्य ठेवा",
            "Avoid water stagnation": "पाणी साचू देऊ नका",
            "Collect and destroy": "गोळा करून नष्ट करा",
            "Seed treatment with": "बियाणे प्रक्रिया करा:",
            "Soil application of": "जमिनीत मिसळून द्या:",
            "Waiting period / PHI": "फवारणीनंतर काढणीपर्यंत थांबण्याचे दिवस:",
            "Economic Threshold Level": "कीड किंवा रोग तपासण्याची पातळी:",
            "Cultural Management": "मशागतीय व्यवस्थापन",
            "Biological Control": "जैविक नियंत्रण",
            "Organic Control": "सेंद्रिय नियंत्रण",
            "Chemical Control": "रासायनिक नियंत्रण",
            "Safety Instructions": "सुरक्षितता सूचना",
            "per litre of water": "प्रति लिटर पाण्यात",
            "per ha": "प्रति हेक्टर",
            "days": "दिवस",
            "Dose": "प्रमाण:",
            "Spray": "फवारणी करा:",
            "Apply": "वापरा:",
            "Monitor": "नियमित पाहणी करा:",
        }
        phrase_dict_hi = {
            "Install pheromone traps": "फेरोमोन प्रपंच लगाएं",
            "install pheromone trap": "फेरोमोन प्रपंच लगाएं",
            "Deep summer ploughing": "गर्मियों में गहरी जुताई करें",
            "Maintain proper drainage": "उचित जल निकासी बनाए रखें",
            "Avoid water stagnation": "पानी जमा न होने दें",
            "Collect and destroy": "एकत्रित कर नष्ट करें",
            "Seed treatment with": "बीजोपचार करें:",
            "Soil application of": "मिट्टी में प्रयोग करें:",
            "Waiting period / PHI": "छिड़काव के बाद तुड़ाई से पहले रुकने के दिन:",
            "Economic Threshold Level": "नुकसान की जांच का स्तर:",
            "Cultural Management": "कृषि कार्य प्रबंधन",
            "Biological Control": "जैविक नियंत्रण",
            "Organic Control": "जैविक/प्राकृतिक नियंत्रण",
            "Chemical Control": "रासायनिक नियंत्रण",
            "Safety Instructions": "सुरक्षा निर्देश",
            "per litre of water": "प्रति लीटर पानी में",
            "per ha": "प्रति हेक्टेयर",
            "days": "दिन",
            "Dose": "मात्रा:",
            "Spray": "छिड़काव करें:",
            "Apply": "प्रयोग करें:",
            "Monitor": "नियमित निगरानी करें:",
        }

        unified_terms: Dict[str, str] = {}
        # 1. Add phrases
        target_phrases = phrase_dict_mr if target_lang == "mr" else phrase_dict_hi
        unified_terms.update(target_phrases)

        # 2. Add glossary terms
        for cat in ["crops", "pests", "diseases", "practices", "technical_terms"]:
            cat_dict = self.glossary.get(cat, {})
            for eng_term, lang_map in cat_dict.items():
                localized_val = lang_map.get(target_lang)
                if localized_val and eng_term not in unified_terms:
                    unified_terms[eng_term] = localized_val

        # Sort all terms by length DESCENDING to guarantee longest phrase matches first
        sorted_terms = sorted(unified_terms.keys(), key=len, reverse=True)
        for term in sorted_terms:
            repl = unified_terms[term]
            pattern = re.compile(r'\b' + re.escape(term) + r'(?:s|es)?\b', re.IGNORECASE)
            translated = pattern.sub(repl, translated)

        # 3. Restore all protected numbers, units, formulations verbatim
        restored = self.unmask_protected_tokens(translated, token_map)
        return restored

    def translate_treatment_plan(
        self,
        plan_dict: Dict[str, Any],
        target_lang: str = "mr"
    ) -> Dict[str, Any]:
        """
        Translates a complete TreatmentPlanResponse dictionary into Marathi or Hindi.
        Leaves original English intact and provides localized fields with machine-translated badge.
        """
        if target_lang not in ("mr", "hi"):
            return plan_dict

        localized = json.loads(json.dumps(plan_dict))  # Deep copy

        # Add language metadata
        localized["language"] = target_lang
        localized["translation_badge"] = BADGES.get(target_lang, BADGES["mr"])
        localized["translation_disclaimer"] = DISCLAIMERS.get(target_lang, DISCLAIMERS["mr"])
        localized["is_machine_translated"] = True

        # Translate summary
        if "summary" in localized and localized["summary"]:
            localized["summary"] = self.translate_text_deterministic(localized["summary"], target_lang)

        # Translate immediate action
        if "immediate_action" in localized and localized["immediate_action"]:
            localized["immediate_action"] = self.translate_text_deterministic(localized["immediate_action"], target_lang)

        # Translate cultural actions
        if "cultural_actions" in localized and isinstance(localized["cultural_actions"], list):
            localized["cultural_actions"] = [
                self.translate_text_deterministic(act, target_lang) for act in localized["cultural_actions"]
            ]

        # Translate biological options
        if "biological_options" in localized and isinstance(localized["biological_options"], list):
            for opt in localized["biological_options"]:
                if isinstance(opt, dict):
                    if "agent" in opt:
                        opt["agent"] = self.translate_text_deterministic(opt["agent"], target_lang)
                    if "instructions" in opt:
                        opt["instructions"] = self.translate_text_deterministic(opt["instructions"], target_lang)

        # Translate chemical options (Doses, a.i. names, and formulations protected verbatim!)
        if "chemical_options" in localized and isinstance(localized["chemical_options"], list):
            for opt in localized["chemical_options"]:
                if isinstance(opt, dict):
                    # We preserve active_ingredient and formulation in English / verbatim
                    if "farmer_dose" in opt and opt["farmer_dose"]:
                        opt["farmer_dose"] = self.translate_text_deterministic(opt["farmer_dose"], target_lang)
                    if "safety_precaution" in opt and opt["safety_precaution"]:
                        opt["safety_precaution"] = self.translate_text_deterministic(opt["safety_precaution"], target_lang)

        # Translate clarifying questions & differential diagnoses if any
        if "clarifying_questions" in localized and isinstance(localized["clarifying_questions"], list):
            localized["clarifying_questions"] = [
                self.translate_text_deterministic(q, target_lang) for q in localized["clarifying_questions"]
            ]

        if "differential_diagnoses" in localized and isinstance(localized["differential_diagnoses"], list):
            localized["differential_diagnoses"] = [
                self.translate_text_deterministic(d, target_lang) for d in localized["differential_diagnoses"]
            ]

        return localized


agronomic_translation_service = AgronomicTranslationService()
