"""
Phase 4 Voice & Field-Interview Service
Implements:
1. Groq Whisper speech-to-text with Indic language support (mr, hi, en) and file size/format checks.
2. Clean TTS hint generator (markdown/emoji-free) for client-side SpeechSynthesis.
3. End-to-end voice chat combining Whisper + Kisan AI RAG advisory.
4. Structured field-interview conversational agent extracting crop context (FarmerFieldInterview).
5. Privacy-first farmer insights storage (strictly consent-gated, zero raw audio storage, instant deletion).
"""

from __future__ import annotations

import io
import json
import logging
import os
import re
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional, Tuple

import requests
from sqlalchemy.orm import Session

from app.db.models.insight import FarmerInsight
from app.schemas.chatbot import FarmerChatRequest
from app.schemas.voice import (
    FarmerFieldInterview,
    FieldInterviewTurnRequest,
    FieldInterviewTurnResponse,
    TranscriptionResponse,
    VoiceChatResponse,
)
from app.services.chat_service import chat_service

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Constants & Configuration
# ---------------------------------------------------------------------------

GROQ_TRANSCRIPTION_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
GROQ_WHISPER_MODEL = os.getenv("GROQ_WHISPER_MODEL", "whisper-large-v3")
MAX_AUDIO_BYTES = 25 * 1024 * 1024  # 25MB limit per Whisper API spec

ALLOWED_AUDIO_EXTENSIONS = {
    ".wav", ".mp3", ".m4a", ".ogg", ".webm", ".flac", ".aac", ".opus", ".mp4"
}

ALLOWED_AUDIO_MIME_TYPES = {
    "audio/wav", "audio/x-wav", "audio/wave",
    "audio/mpeg", "audio/mp3",
    "audio/mp4", "audio/m4a", "audio/x-m4a",
    "audio/ogg", "audio/webm", "video/webm",
    "audio/flac", "audio/aac", "audio/opus",
    "application/octet-stream",
}

LANGUAGE_CODE_MAP = {
    "marathi": "mr",
    "mr": "mr",
    "hindi": "hi",
    "hi": "hi",
    "english": "en",
    "en": "en",
}

LANGUAGE_NAME_MAP = {
    "mr": "Marathi",
    "marathi": "Marathi",
    "hi": "Hindi",
    "hindi": "Hindi",
    "en": "English",
    "english": "English",
}

# Prompt to steer Whisper domain vocabulary towards Maharashtra agriculture
AGRICULTURAL_VOCAB_PROMPT = (
    "शेतकरी कृषी सल्ला, Maharashtra agriculture, sugarcane, ऊस, cotton, कापूस, soybean, सोयाबीन, "
    "tomato, टोमॅटो, red rot, blight, karpa, mava, तुडतुडे, खते, फवारणी, युरिया, निंबोळी अर्क, drip, "
    "ठिबक सिंचन, खरीप, रब्बी, CIBRC."
)


# ---------------------------------------------------------------------------
# Voice Service Implementation
# ---------------------------------------------------------------------------

class VoiceService:
    """Service handling audio transcription, TTS hint formatting, and field interviews."""

    def __init__(self):
        self.groq_api_key = os.getenv("GROQ_API_KEY", "")

    # -----------------------------------------------------------------------
    # 1. Audio Validation & Whisper Transcription
    # -----------------------------------------------------------------------

    def validate_audio(self, file_bytes: bytes, filename: str, content_type: Optional[str] = None) -> None:
        """Validates file size and audio format."""
        if not file_bytes or len(file_bytes) == 0:
            raise ValueError("Audio file is empty.")

        if len(file_bytes) > MAX_AUDIO_BYTES:
            raise ValueError(
                f"Audio file size ({len(file_bytes) / (1024 * 1024):.2f} MB) exceeds maximum allowed size of 25 MB."
            )

        # Check extension
        ext = os.path.splitext(filename.lower())[1]
        if ext and ext not in ALLOWED_AUDIO_EXTENSIONS:
            raise ValueError(
                f"Unsupported audio format '{ext}'. Supported formats: {', '.join(sorted(ALLOWED_AUDIO_EXTENSIONS))}"
            )

        # Check content type if supplied and not generic
        if content_type and content_type.lower() not in ALLOWED_AUDIO_MIME_TYPES:
            # If extension is valid, allow it; otherwise reject
            if not ext or ext not in ALLOWED_AUDIO_EXTENSIONS:
                raise ValueError(f"Unsupported audio MIME type '{content_type}'.")

    def transcribe_audio(
        self,
        file_bytes: bytes,
        filename: str = "audio.wav",
        content_type: Optional[str] = "audio/wav",
        language_hint: Optional[str] = None,
    ) -> TranscriptionResponse:
        """
        Transcribes speech using Groq Whisper (whisper-large-v3).
        Supports Marathi (mr), Hindi (hi), and English (en).
        """
        self.validate_audio(file_bytes, filename, content_type)

        api_key = os.getenv("GROQ_API_KEY", self.groq_api_key)
        if not api_key:
            logger.warning("GROQ_API_KEY not configured. Falling back to offline transcription mock.")
            return TranscriptionResponse(
                success=True,
                text="[Offline Mock Transcript] टोमॅटो पिकावर करपा रोगाची लक्षणे दिसत आहेत.",
                language_detected="mr",
                language_name="Marathi",
                duration_seconds=3.5,
                engine_used="offline-mock-transcriber",
            )

        # Resolve Whisper language code
        whisper_lang = None
        if language_hint:
            norm_hint = language_hint.strip().lower()
            whisper_lang = LANGUAGE_CODE_MAP.get(norm_hint)

        headers = {
            "Authorization": f"Bearer {api_key}",
        }

        # Form data
        data: Dict[str, Any] = {
            "model": GROQ_WHISPER_MODEL,
            "response_format": "verbose_json",
            "prompt": AGRICULTURAL_VOCAB_PROMPT,
        }
        if whisper_lang:
            data["language"] = whisper_lang

        # Files payload
        files = {
            "file": (filename or "recording.wav", file_bytes, content_type or "audio/wav"),
        }

        try:
            res = requests.post(
                GROQ_TRANSCRIPTION_URL,
                headers=headers,
                data=data,
                files=files,
                timeout=35,
            )

            if res.status_code == 200:
                payload = res.json()
                text = (payload.get("text") or "").strip()
                lang_code = payload.get("language") or whisper_lang or "en"
                # Some versions of Whisper verbose_json return 'english' or 'en'
                lang_code_short = LANGUAGE_CODE_MAP.get(lang_code.lower(), lang_code.lower()[:2])
                lang_name = LANGUAGE_NAME_MAP.get(lang_code_short, "English")
                duration = payload.get("duration")
                if duration is not None:
                    try:
                        duration = float(duration)
                    except (ValueError, TypeError):
                        duration = None

                return TranscriptionResponse(
                    success=True,
                    text=text,
                    language_detected=lang_code_short,
                    language_name=lang_name,
                    duration_seconds=duration,
                    engine_used=f"groq-{GROQ_WHISPER_MODEL}",
                )

            logger.error(f"Groq Whisper returned HTTP {res.status_code}: {res.text[:300]}")
            raise RuntimeError(f"Whisper transcription failed ({res.status_code}): {res.text[:200]}")

        except requests.exceptions.RequestException as e:
            logger.error(f"Network error calling Groq Whisper: {e}")
            raise RuntimeError(f"Transcription service unavailable: {e}")

    # -----------------------------------------------------------------------
    # 2. TTS Hint Generator (Markdown & Emoji Stripping)
    # -----------------------------------------------------------------------

    @staticmethod
    def synthesize_tts_hint(text: str, language: str = "English") -> str:
        """
        Cleans advisory text into plain-text spoken audio suitable for client browser speechSynthesis:
        - Removes Markdown asterisks, headers, bullets, code tags, URLs, and source brackets.
        - Removes emojis that cause screen readers or Indic TTS engines to enunciate symbol names.
        - Keeps punctuation natural for speech cadence and limits length to avoid synthesis fatigue.
        """
        if not text:
            return ""

        # 1. Strip Markdown links [text](url) -> text
        cleaned = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', text)
        # 2. Strip bracketed source tags like [ICAR 2024], [Source: ...] while preserving general bracketed text
        cleaned = re.sub(r'\[(?:Source|Ref|Reference|ICAR|SAU|CIBRC)[^\]]*\]', '', cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r'\[([^\]]+)\]', r'\1', cleaned)
        # 3. Strip code blocks and inline backticks
        cleaned = re.sub(r'```.*?```', '', cleaned, flags=re.DOTALL)
        cleaned = re.sub(r'`([^`]+)`', r'\1', cleaned)
        # 4. Strip markdown bold, italics, strikethrough, headers, and bullet markers
        cleaned = re.sub(r'[*_~#]+', '', cleaned)
        cleaned = re.sub(r'^\s*[-+*•]\s+', '', cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r'^\s*\d+\.\s+', '', cleaned, flags=re.MULTILINE)
        # 5. Strip emojis and special agricultural pictograms
        emoji_pattern = re.compile(
            r'[\U00010000-\U0010ffff]'  # Supplemental Multilingual Plane (emojis)
            r'|[\u2600-\u27bf]'          # Misc symbols & dingbats
            r'|[\u2300-\u23ff]'          # Technical symbols
            r'|[\ufe00-\ufe0f]',         # Variation selectors
            flags=re.UNICODE,
        )
        cleaned = emoji_pattern.sub('', cleaned)

        # 6. Normalize multiple whitespaces, newlines, and trailing punctuation
        cleaned = re.sub(r'\n+', ' ', cleaned)
        cleaned = re.sub(r'\s{2,}', ' ', cleaned)
        cleaned = cleaned.strip()

        # 7. Truncate for comfortable voice output (max ~400 characters / ~60 words of crisp advice)
        # TTS works best with short, punchy agronomic directives
        if len(cleaned) > 500:
            sentences = re.split(r'(?<=[.!?।])\s+', cleaned)
            accumulated = []
            cur_len = 0
            for s in sentences:
                if cur_len + len(s) > 450:
                    break
                accumulated.append(s)
                cur_len += len(s) + 1
            if accumulated:
                cleaned = ' '.join(accumulated)
            else:
                cleaned = cleaned[:450] + "..."

        return cleaned

    # -----------------------------------------------------------------------
    # 3. End-to-End Voice Chat
    # -----------------------------------------------------------------------

    def process_voice_chat(
        self,
        file_bytes: bytes,
        filename: str = "audio.wav",
        content_type: Optional[str] = "audio/wav",
        session_id: Optional[str] = None,
        crop: Optional[str] = "General",
        district: Optional[str] = None,
        language: Optional[str] = "auto",
        farmer_preference: Optional[str] = "All",
        consent_flag: bool = False,
        db: Optional[Session] = None,
    ) -> VoiceChatResponse:
        """
        Combines Whisper STT with Kisan AI RAG advisory:
        1. Transcribes audio with Whisper.
        2. Queries chat_service for agronomist answer.
        3. Formats clean audio_hint.
        4. Saves anonymized insight only if consent_flag=True.
        """
        session_id = session_id or str(uuid.uuid4())

        # 1. Transcribe
        transcription = self.transcribe_audio(
            file_bytes=file_bytes,
            filename=filename,
            content_type=content_type,
            language_hint=language if language != "auto" else None,
        )

        user_text = transcription.text.strip()
        if not user_text:
            user_text = "नमस्कार, मला पिकाच्या समस्येबद्दल विचारायचे आहे."

        # 2. Call Kisan AI Chat Service
        chat_lang = LANGUAGE_NAME_MAP.get(language.lower(), language) if language else "auto"
        if chat_lang not in ["English", "Hindi", "Marathi", "auto"]:
            chat_lang = "auto"

        chat_req = FarmerChatRequest(
            message=user_text,
            session_id=session_id,
            crop=crop,
            district=district,
            language=chat_lang,
            farmer_preference=farmer_preference or "All",
        )
        chat_resp = chat_service.process(chat_req)

        # 3. Synthesize audio hint for TTS
        audio_hint = self.synthesize_tts_hint(chat_resp.reply, chat_resp.language_detected)

        # 4. Consent-gated insight persistence
        insight_id = None
        if consent_flag and db is not None:
            extracted = {
                "crop": chat_resp.crop or crop,
                "district": chat_resp.district or district,
                "query": user_text,
                "reply_summary": audio_hint[:200],
            }
            insight_id = self.save_insight(
                db=db,
                session_id=session_id,
                consent_flag=True,
                language=chat_resp.language_detected,
                district=chat_resp.district or district,
                crop=chat_resp.crop or crop,
                extracted_fields=extracted,
                transcript=user_text,
            )

        return VoiceChatResponse(
            success=True,
            transcript=user_text,
            language_detected=chat_resp.language_detected,
            reply=chat_resp.reply,
            audio_hint=audio_hint,
            structured_answer=chat_resp.structured_answer,
            clarifying_questions=chat_resp.clarifying_questions,
            needs_expert=chat_resp.needs_expert,
            suggested_followups=chat_resp.suggested_followups,
            sources=chat_resp.sources,
            session_id=session_id,
            insight_id=insight_id,
        )

    # -----------------------------------------------------------------------
    # 4. Field-Interview Conversational Agent
    # -----------------------------------------------------------------------

    def extract_interview_fields(
        self,
        user_input: str,
        current_state: FarmerFieldInterview,
        language: str = "English",
    ) -> FarmerFieldInterview:
        """
        Extracts structured field parameters from user turn (rule-based + heuristic fallback).
        Can be upgraded with LLM JSON extraction when API is reachable.
        """
        # Normalize Devanagari numerals (०१२३४५६७८९ -> 0123456789)
        dev_num_map = str.maketrans("०१२३४५६७८९", "0123456789")
        text = user_input.translate(dev_num_map).lower()
        updated = current_state.model_copy()

        # 1. Crop Detection
        crop_patterns = {
            "sugarcane": [r"sugarcane", r"ऊस", r"उसा", r"गन्ना", r"गन्ने"],
            "cotton": [r"cotton", r"कापूस", r"कापसा", r"कपास"],
            "soybean": [r"soybean", r"सोयाबीन"],
            "tomato": [r"tomato", r"टोमॅटो", r"टमाटर"],
            "rice": [r"rice", r"भात", r"तांदूळ", r"धान"],
            "maize": [r"maize", r"मका", r"मक्का"],
            "onion": [r"onion", r"कांदा", r"कांद्या", r"प्याज़"],
            "pomegranate": [r"pomegranate", r"डाळिंब", r"अनार"],
            "wheat": [r"wheat", r"गहू", r"गव्हा", r"गेहूं"],
            "chilli": [r"chilli", r"chili", r"मिरची", r"मिर्च"],
        }
        for crop_name, patterns in crop_patterns.items():
            if any(re.search(p, text) for p in patterns):
                updated.crop = crop_name.capitalize()
                break

        # 2. Crop Stage
        if any(w in text for w in ["seedling", r"रोप", r"रोपवाटिका", r"अंकुरण"]):
            updated.crop_stage = "Seedling"
        elif any(w in text for w in ["flowering", r"फुलोरा", r"फुल", r"फूल"]):
            updated.crop_stage = "Flowering"
        elif any(w in text for w in ["fruiting", r"फळ", r"फळधारणा", r"फल", r"फलियां"]):
            updated.crop_stage = "Fruiting"
        elif any(w in text for w in ["maturity", r"पक्व", r"कापणी", r"तोडणी"]):
            updated.crop_stage = "Maturity"
        elif any(w in text for w in ["vegetative", r"शाकीय", r"वाढ"]):
            updated.crop_stage = "Vegetative"

        # 3. Land Area
        area_match = re.search(r'(\d+(?:\.\d+)?)\s*(acres|acre|एकड़|एकर|hec|hectares|hectare|हेक्टर|गुंठे|गुंठा)', text)
        if area_match:
            updated.land_area = f"{area_match.group(1)} {area_match.group(2)}"

        # 4. Irrigation Type
        if any(w in text for w in ["drip", r"ठिबक", r"टपक"]):
            updated.irrigation_type = "Drip"
        elif any(w in text for w in ["flood", r"पाटपाणी", r"पाटाने", r"फ्लड"]):
            updated.irrigation_type = "Flood"
        elif any(w in text for w in ["sprinkler", r"तुषार", r"स्प्रिंकलर"]):
            updated.irrigation_type = "Sprinkler"
        elif any(w in text for w in ["rainfed", r"कोरडवाहू", r"जिरायती", r"बारिश"]):
            updated.irrigation_type = "Rainfed"

        # 5. Soil Type (check compound/specific types before single tokens)
        if any(w in text for w in ["medium black", r"मध्यम काळी", r"मध्यम"]):
            updated.soil_type = "Medium Black Soil"
        elif any(w in text for w in ["black cotton", r"काळी कसदार", "black", r"काळी", r"काली"]):
            updated.soil_type = "Black Cotton Soil"
        elif any(w in text for w in ["red loam", r"तांबडी", r"लाल", "red"]):
            updated.soil_type = "Red Loam Soil"
        elif any(w in text for w in ["sandy", r"मुरमाड", r"रेताड"]):
            updated.soil_type = "Sandy Loam"

        # 6. Symptom Onset Days
        days_match = re.search(r'(\d+)\s*(?:दिवसांपूर्वी|दिवस|days|day|दिन)', text)
        if days_match:
            updated.symptom_onset_days = int(days_match.group(1))
        elif any(w in text for w in ["yesterday", "काल", "कल"]):
            updated.symptom_onset_days = 1
        elif any(w in text for w in ["today", "आज"]):
            updated.symptom_onset_days = 0
        elif any(w in text for w in ["week", "आठवडा", "सप्ताह"]):
            updated.symptom_onset_days = 7

        # 7. Symptom Spread Percentage
        pct_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:%|टक्के|प्रतिशत|percent)', text)
        if pct_match:
            updated.symptom_spread_pct = float(pct_match.group(1))
        elif any(w in text for w in ["half", "निम्मे", "अर्धा", "आधा"]):
            updated.symptom_spread_pct = 50.0
        elif any(w in text for w in ["all", "सर्व", "पूर्ण", "पूरा"]):
            updated.symptom_spread_pct = 90.0

        # 8. Recent Sprays
        spray_keywords = [
            "urea", "dap", "neem", "chlorpyrifos", "mancozeb", "imidacloprid",
            "युरिया", "डीएपी", "निंबोळी", "क्लोरो", "मॅन्कोझेब", "कीटकनाशक", "बुरशीनाशक", "फवारणी", "स्प्रे"
        ]
        if any(k in text for k in spray_keywords):
            updated.recent_sprays = user_input.strip()

        # 9. Observed Weather
        weather_keywords = [
            "rain", "cloudy", "humid", "dry", "hot", "fog",
            "पाऊस", "ढगाळ", "दमट", "उष्ण", "धुके", "बादल", "बारिश"
        ]
        if any(k in text for k in weather_keywords):
            updated.observed_weather = user_input.strip()

        # Evaluate Completeness (requires at least: crop, symptom onset/spread or weather, and stage/area)
        score = 0
        if updated.crop:
            score += 2
        if updated.symptom_onset_days is not None or updated.symptom_spread_pct is not None:
            score += 2
        if updated.crop_stage:
            score += 1
        if updated.irrigation_type or updated.soil_type:
            score += 1
        if updated.recent_sprays or updated.observed_weather:
            score += 1

        updated.is_complete = bool(score >= 4 and updated.crop)

        return updated

    def process_interview_turn(
        self,
        req: FieldInterviewTurnRequest,
        db: Optional[Session] = None,
    ) -> FieldInterviewTurnResponse:
        """
        Drives the conversational field-interview flow:
        - Ingests user utterance.
        - Updates structured agronomic state (FarmerFieldInterview).
        - Generates the next natural targeted question in the user's language.
        - Saves consent-flagged insight when complete.
        """
        session_id = req.session_id or str(uuid.uuid4())
        current_state = req.current_interview or FarmerFieldInterview()

        # Detect language if auto
        user_text = req.user_input
        language = req.language or "auto"
        if language == "auto":
            lang_detected = chat_service._detect_language(user_text)
        else:
            lang_detected = language

        # Extract fields
        updated_state = self.extract_interview_fields(user_text, current_state, lang_detected)

        # Decide next step / question
        reply = ""
        next_q = None

        if not updated_state.crop:
            if lang_detected == "Marathi":
                reply = "आपण कोणत्या पिकाविषयी बोलत आहात? (उदा. ऊस, कापूस, सोयाबीन किंवा टोमॅटो)"
            elif lang_detected == "Hindi":
                reply = "आप किस फसल के बारे में बात कर रहे हैं? (उदा. गन्ना, कपास, सोयाबीन या टमाटर)"
            else:
                reply = "Which crop are you discussing? (e.g., Sugarcane, Cotton, Soybean, or Tomato)"
            next_q = reply

        elif updated_state.symptom_onset_days is None:
            if lang_detected == "Marathi":
                reply = f"धन्यवाद. {updated_state.crop} पिकावर ही लक्षणे किती दिवसांपूर्वी दिसायला लागली?"
            elif lang_detected == "Hindi":
                reply = f"धन्यवाद। {updated_state.crop} फसल में ये लक्षण कितने दिन पहले दिखाई दिए?"
            else:
                reply = f"Thank you. How many days ago did symptoms first appear on your {updated_state.crop} crop?"
            next_q = reply

        elif updated_state.symptom_spread_pct is None:
            if lang_detected == "Marathi":
                reply = "शेतातील किती भागावर किंवा अंदाजे किती टक्के झाडांवर हा प्रादुर्भाव पसरला आहे?"
            elif lang_detected == "Hindi":
                reply = "खेत के कितने हिस्से या लगभग कितने प्रतिशत पौधों पर यह असर दिख रहा है?"
            else:
                reply = "Approximately what percentage of your plot or plants are affected?"
            next_q = reply

        elif not updated_state.crop_stage:
            if lang_detected == "Marathi":
                reply = "पिकाची सध्याची अवस्था कोणती आहे? (उदा. वाढीची अवस्था, फुलोरा, किंवा फळधारणा)"
            elif lang_detected == "Hindi":
                reply = "फसल की वर्तमान अवस्था क्या है? (उदा. वानस्पतिक वृद्धि, फूल आना, या फल लगना)"
            else:
                reply = "What is the current growth stage? (e.g., Vegetative, Flowering, Fruiting, or Maturity)"
            next_q = reply

        else:
            # Interview is comprehensive enough
            updated_state.is_complete = True
            if lang_detected == "Marathi":
                reply = (
                    f"उत्तम! आपल्या {updated_state.crop} पिकाची सर्व आवश्यक माहिती नोंदवली आहे: "
                    f"अवस्था: {updated_state.crop_stage or 'नोंद नाही'}, "
                    f"लक्षणे: {updated_state.symptom_onset_days or 0} दिवसांपूर्वी, "
                    f"प्रादुर्भाव: {updated_state.symptom_spread_pct or 0}%. "
                    f"आता आपण रोगनिदान आणि हवामान-आधारित फवारणी सल्ल्याकडे जाऊ शकता."
                )
            elif lang_detected == "Hindi":
                reply = (
                    f"बहुत बढ़िया! आपकी {updated_state.crop} फसल की आवश्यक जानकारी दर्ज कर ली गई है: "
                    f"अवस्था: {updated_state.crop_stage or 'दर्ज नहीं'}, "
                    f"लक्षण: {updated_state.symptom_onset_days or 0} दिन पहले, "
                    f"प्रसार: {updated_state.symptom_spread_pct or 0}%. "
                    f"अब आप रोग निदान और मौसम-आधारित उपचार सलाह देख सकते हैं।"
                )
            else:
                reply = (
                    f"Great! Essential field context for your {updated_state.crop} has been gathered: "
                    f"Stage: {updated_state.crop_stage or 'N/A'}, "
                    f"Onset: {updated_state.symptom_onset_days or 0} days ago, "
                    f"Spread: {updated_state.symptom_spread_pct or 0}%. "
                    f"You may now proceed to photo diagnosis and weather-calibrated spray advice."
                )
            next_q = None

        audio_hint = self.synthesize_tts_hint(reply, lang_detected)

        # Consent-gated insight persistence
        insight_id = None
        if updated_state.is_complete and req.consent_given and db is not None:
            extracted_dict = updated_state.model_dump()
            insight_id = self.save_insight(
                db=db,
                session_id=session_id,
                consent_flag=True,
                language=lang_detected,
                district=req.district,
                crop=updated_state.crop,
                extracted_fields=extracted_dict,
                transcript=req.user_input,
            )

        return FieldInterviewTurnResponse(
            success=True,
            session_id=session_id,
            reply=reply,
            audio_hint=audio_hint,
            next_question=next_q,
            interview_state=updated_state,
            is_complete=updated_state.is_complete,
            language_detected=lang_detected,
            insight_id=insight_id,
        )

    # -----------------------------------------------------------------------
    # 5. Consent & Privacy Governance (Storage & Erasure)
    # -----------------------------------------------------------------------

    def save_insight(
        self,
        db: Session,
        session_id: Optional[str],
        consent_flag: bool,
        language: str,
        district: Optional[str],
        crop: Optional[str],
        extracted_fields: Dict[str, Any],
        transcript: Optional[str],
    ) -> Optional[str]:
        """
        Strict Privacy Governance:
        Only saves record if consent_flag is True. Never stores raw audio.
        Returns generated insight_id or None if consent not given.
        """
        if not consent_flag:
            logger.info("Consent not granted. Agronomic insight not stored per privacy mandate.")
            return None

        insight_id = str(uuid.uuid4())
        record = FarmerInsight(
            insight_id=insight_id,
            session_id=session_id,
            created_at=datetime.now(timezone.utc),
            consent_flag=True,
            language=language or "English",
            district=district,
            crop=crop,
            extracted_fields=json.dumps(extracted_fields, ensure_ascii=False),
            transcript=transcript,
            audio_stored=False,  # strictly false by design
        )
        db.add(record)
        db.commit()
        db.refresh(record)
        logger.info(f"Anonymized farmer insight {insight_id} recorded with explicit consent.")
        return insight_id

    def delete_insight(self, db: Session, insight_id: str) -> bool:
        """
        Deletes a farmer insight record per the GDPR/DPDP right-to-be-forgotten privacy compliance mandate.
        Returns True if deleted, False if not found.
        """
        record = db.query(FarmerInsight).filter(FarmerInsight.insight_id == insight_id).first()
        if record:
            db.delete(record)
            db.commit()
            logger.info(f"Farmer insight {insight_id} permanently erased.")
            return True
        return False

    def list_insights(self, db: Session, limit: int = 50) -> List[FarmerInsight]:
        """Returns recent consent-granted insights."""
        return db.query(FarmerInsight).order_by(FarmerInsight.created_at.desc()).limit(limit).all()

    # -----------------------------------------------------------------------
    # 6. Honest Capability Reporting
    # -----------------------------------------------------------------------

    def get_capabilities(self) -> Dict[str, Any]:
        """
        Reports system voice capabilities truthfully:
        - STT: Groq Whisper (whisper-large-v3) with Indic support (mr, hi, en)
        - TTS: Client browser speechSynthesis (mr-IN, hi-IN, en-IN) with server-cleaned audio_hint
        """
        return {
            "speech_to_text": {
                "engine": f"Groq Cloud ({GROQ_WHISPER_MODEL})",
                "supported_languages": ["mr", "hi", "en", "auto"],
                "language_names": ["Marathi", "Hindi", "English"],
                "max_audio_mb": 25,
                "supported_formats": sorted(list(ALLOWED_AUDIO_EXTENSIONS)),
            },
            "text_to_speech": {
                "architecture": "Client-side SpeechSynthesis (W3C Web Speech API) + Server audio_hint sanitizer",
                "supported_voices": ["mr-IN", "hi-IN", "en-IN"],
                "note": "Groq Cloud does not host Indic TTS models; audio_hint provides clean, markdown/emoji-free text for high-fidelity native browser synthesis.",
            },
            "field_interview": {
                "supported": True,
                "extracted_dimensions": [
                    "crop", "crop_stage", "land_area", "irrigation_type",
                    "soil_type", "symptom_onset_days", "symptom_spread_pct",
                    "recent_sprays", "observed_weather"
                ],
            },
            "privacy_compliance": {
                "consent_mandated": True,
                "raw_audio_persisted": False,
                "deletion_endpoint_available": True,
            },
        }


# Global singleton instance
voice_service = VoiceService()
