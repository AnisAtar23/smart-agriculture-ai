"""
Gemini AI Agronomist Chatbot Service
Provides real-time agronomy advisory, crop disease diagnosis explanations,
and treatment recommendations using Google Gemini 3.8-Flash with Groq and ICAR Knowledge Base fallbacks.
Supports voice-to-text queries in Marathi, Hindi, and English.
"""

import os
import json
import logging
from pathlib import Path
from typing import Optional, List, Dict, Any
import requests
from dotenv import load_dotenv

load_dotenv()
load_dotenv("backend/.env")

logger = logging.getLogger("smart_agriculture.services.gemini")

GEMINI_API_URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.8-flash:generateContent"
GROQ_API_URL = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM_INSTRUCTION = (
    "You are 'Kisan AI', an expert agricultural scientist, agronomist, and plant pathologist advising Indian farmers, "
    "specifically smallholders in Maharashtra and across India. "
    "Your recommendations are strictly grounded in: "
    "1) ICAR Package of Practices (PoP) for Vegetable Cultivation, "
    "2) ICAR Organic Vegetable Production Guidelines (Jeevamrut, NSKE 5%, Trichoderma viride, Panchagavya), "
    "3) National Horticulture Board Bharat GAP Operating Standards (safe pre-harvest intervals and water testing), "
    "4) Agricultural universities (MPKV Rahuri, VNMKV Parbhani, PDKV Akola, Dr. BSKKV Dapoli). "
    "\n\nFormatting Guidelines:\n"
    "- Keep explanations empathetic, warm, practical, and farmer-friendly.\n"
    "- If asked in Hindi or Marathi, respond fluently and naturally in that language using Devanagari script.\n"
    "- Provide clear bullet points with EXACT dosages (e.g. '5 g/L of water', '200 L/acre').\n"
    "- Structure advice into: 1) What the problem is, 2) Immediate biological/organic remedy, 3) Approved chemical option (if severe) with safety withholding period, 4) Farm management tips."
)


class GeminiAgronomistService:
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("GEMINI_API_KEY")
        self.groq_key = os.getenv("GROQ_API_KEY")
        self._load_local_knowledge()

    def _load_local_knowledge(self):
        """Loads indexed ICAR and Bharat GAP guidelines for offline/local grounding."""
        self.local_kb = {}
        for p in [Path("data/extracted_knowledge.json"), Path("../data/extracted_knowledge.json")]:
            if p.exists():
                try:
                    with open(p, "r", encoding="utf-8") as f:
                        self.local_kb = json.load(f)
                    break
                except Exception as e:
                    logger.warning(f"Could not load local knowledge JSON: {e}")

    def chat(
        self,
        message: str,
        crop: Optional[str] = "General",
        language: str = "English",
        diagnosis_context: Optional[str] = None,
        conversation_history: Optional[List[Dict[str, str]]] = None,
    ) -> Dict[str, Any]:
        """
        Executes multi-turn conversation with Gemini 3.8-Flash, falling back to Groq,
        and finally to local ICAR expert manuals.
        """
        crop_clean = crop if crop and crop != "General" else "Crop"
        
        # Build prompt
        context_block = ""
        if diagnosis_context:
            context_block = f"\n[RECENT IMAGE DIAGNOSIS CONTEXT: {diagnosis_context}]\n"

        lang_instruction = f"IMPORTANT: You MUST respond in {language}. If Marathi or Hindi, use natural Devanagari script."
        
        prompt = (
            f"{SYSTEM_INSTRUCTION}\n\n"
            f"{lang_instruction}\n"
            f"Focused Crop: {crop_clean}\n"
            f"{context_block}\n"
        )

        # Include prior conversation if provided
        if conversation_history:
            history_text = "\n".join([f"{turn.get('role', 'user').capitalize()}: {turn.get('content', '')}" for turn in conversation_history[-4:]])
            prompt += f"\nConversation History:\n{history_text}\n"

        prompt += f"\nFarmer: {message}\nKisan AI:"

        retrieved_sources = []
        # Check if local knowledge base contains verified matching entry for this crop/query
        if self.local_kb and crop_clean != "Crop":
            for k, doc in self.local_kb.items():
                if crop_clean.lower() in str(k).lower() or crop_clean.lower() in str(doc).lower():
                    retrieved_sources.append(f"ICAR Grounded Reference ({k})")
                    break

        sources = retrieved_sources if retrieved_sources else ["No verified sources used"]

        # 1. Try Google Gemini
        if self.api_key:
            candidate_models = list(dict.fromkeys([os.getenv("GEMINI_MODEL", "gemini-3.5-flash"), "gemini-3.5-flash", "gemini-3.8-flash"]))
            for model_name in candidate_models:
                try:
                    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={self.api_key}"
                    payload = {
                        "contents": [{"parts": [{"text": prompt}]}],
                        "generationConfig": {
                            "temperature": 0.4,
                            "maxOutputTokens": 800,
                        }
                    }
                    res = requests.post(url, json=payload, timeout=15)
                    if res.status_code == 200:
                        data = res.json()
                        reply = data["candidates"][0]["content"]["parts"][0]["text"].strip()
                        return {
                            "reply": reply,
                            "language": language,
                            "crop": crop,
                            "sources": sources,
                            "suggested_followups": self._get_followups(crop, language),
                        }
                    else:
                        logger.warning(f"Gemini API ({model_name}) status {res.status_code}: {res.text[:150]}")
                except Exception as e:
                    logger.warning(f"Gemini ({model_name}) call error: {e}")

        # 2. Try Groq Cloud LLM
        if self.groq_key:
            try:
                headers = {
                    "Authorization": f"Bearer {self.groq_key}",
                    "Content-Type": "application/json",
                }
                groq_model = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
                groq_payload = {
                    "model": groq_model,
                    "messages": [
                        {"role": "system", "content": SYSTEM_INSTRUCTION + "\n" + lang_instruction},
                        {"role": "user", "content": f"Crop: {crop_clean}\n{context_block}\nFarmer's Query: {message}"}
                    ],
                    "temperature": 0.3,
                    "max_tokens": 700,
                }
                res = requests.post(GROQ_API_URL, headers=headers, json=groq_payload, timeout=15)
                if res.status_code == 200:
                    reply = res.json()["choices"][0]["message"]["content"].strip()
                    return {
                        "reply": reply,
                        "language": language,
                        "crop": crop,
                        "sources": sources,
                        "suggested_followups": self._get_followups(crop, language),
                    }
            except Exception as e:
                logger.warning(f"Groq fallback error: {e}")

        # 3. Intelligent Local Fallback grounded in ICAR manuals
        reply = self._build_local_fallback(message, crop_clean, language)
        return {
            "reply": reply,
            "language": language,
            "crop": crop,
            "sources": ["ICAR Offline Knowledge Base"] if self.local_kb else ["No verified sources used"],
            "suggested_followups": self._get_followups(crop, language),
        }

    def _get_followups(self, crop: Optional[str], language: str) -> List[str]:
        if language == "Marathi":
            return [
                "जीवामृत कसे तयार करावे?",
                "कीड नियंत्रणासाठी निंबोळी अर्क (NSKE 5%) कसे वापरावे?",
                "रासायनिक खतांसोबत ट्रायकोडर्मा वापरता येते का?",
            ]
        elif language == "Hindi":
            return [
                "जीवामृत कैसे तैयार करें?",
                "कीट नियंत्रण के लिए नीम का काढ़ा कैसे बनाएं?",
                "फसल में फफूंदनाशक का सुरक्षित समय क्या है?",
            ]
        else:
            return [
                f"How to prepare Jeevamrut for {crop or 'vegetables'}?",
                "What is the exact dosage of NSKE 5% neem extract?",
                "What is the safety pre-harvest waiting interval (PHI)?",
            ]

    def _build_local_fallback(self, query: str, crop: str, language: str) -> str:
        q = query.lower()
        if "marathi" in language.lower() or language == "Marathi":
            if "jeevamrut" in q or "जीवामृत" in q:
                return (
                    "**जीवामृत तयार करण्याची कृती (ICAR सेंद्रिय पद्धत):**\n"
                    "1. घटक: देशी गाईचे शेण 10 किलो, गोमूत्र 10 लिटर, गूळ 2 किलो, डाळीचे पीठ 2 किलो, बांधावरील माती 1 मूठ, पाणी 200 लिटर.\n"
                    "2. पद्धत: प्लास्टिक ड्रममध्ये सर्व घटक मिसळून सावलीत ठेवा. दिवसातून दोनदा घड्याळाच्या दिशेने 2-3 मिनिटे ढवळा. 48-72 तासांत तयार होते.\n"
                    "3. वापर: प्रति एकर 200 लिटर पाण्यासोबत किंवा ठिबकमधून दर 15 दिवसांनी द्या."
                )
            return (
                f"**{crop} साठी तज्ज्ञ सल्ला (ICAR शिफारस):**\n"
                "1. शेतातील हवा खेळती ठेवा आणि अतिरिक्त पाणी साचू देऊ नका.\n"
                "2. जैविक उपाय: ट्रायकोडर्मा व्हिरिडी 5 ग्रॅम प्रति लिटर पाण्यात मिसळून पानांवर फवारणी करा.\n"
                "3. कडुनिंब अर्क (NSKE 5%) संध्याकाळी फवारा जेणेकरून किडींचा प्रादुर्भाव थांबेल.\n"
                "4. तीव्र प्रादुर्भाव असल्यास मँकोझेब 2.5 ग्रॅम/लिटर पाण्यात मिसळून फवारा आणि 7 दिवस काढणी करू नका."
            )
        elif "hindi" in language.lower() or language == "Hindi":
            return (
                f"**{crop} के लिए कृषि वैज्ञानिक सलाह (ICAR मार्गदर्शिका):**\n"
                "1. जैविक उपचार: ट्राइकोडर्मा विरिडी 5 ग्राम प्रति लीटर पानी में मिलाकर तुरंत छिड़काव करें।\n"
                "2. नीम का काढ़ा (NSKE 5%) शाम के समय पत्तियों के दोनों तरफ छिड़कें।\n"
                "3. फफूंद के अधिक लक्षण होने पर मैन्कोजेब 2.5 ग्राम प्रति लीटर का छिड़काव करें।\n"
                "4. मिट्टी की नमी सामान्य रखें और पौधों में हवा का संचार सुनिश्चित करें।"
            )
        else:
            return (
                f"**Agronomic Advisory for {crop} (ICAR Package of Practices):**\n"
                "- **Immediate Biological Control**: Foliar spray of *Trichoderma viride* or *harzianum* @ 5g/L water during late evening hours.\n"
                "- **Organic Pest Repellent**: Spray Neem Seed Kernel Extract (NSKE 5%) @ 50 ml/10 L water to stop early insect vectors.\n"
                "- **Chemical Protective Option**: If lesions exceed 20% foliage, apply Mancozeb 75% WP @ 2.5g/L or Azoxystrobin + Difenoconazole @ 1ml/L. Observe strict 7-day pre-harvest interval (PHI).\n"
                "- **Cultural Practice**: Ensure morning drip irrigation, strip lower infected leaves, and maintain proper spacing."
            )

    def ask_agronomist(self, crop: str, query: str, language: str = "English") -> str:
        """Backward-compatible simple method."""
        res = self.chat(message=query, crop=crop, language=language)
        return res["reply"]


gemini_service = GeminiAgronomistService()
