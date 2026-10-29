"""
Services package for Smart Agriculture AI Assistant.
Lazy loaded via PEP 562 to prevent heavy cold-start latency and GPU initialization stalls.
"""

def __getattr__(name: str):
    if name == "diagnosis_service":
        from app.services.diagnosis_service import diagnosis_service
        return diagnosis_service
    elif name == "risk_service":
        from app.services.risk_service import risk_service
        return risk_service
    elif name == "recommendation_service":
        from app.services.recommendation_service import recommendation_service
        return recommendation_service
    elif name == "marketplace_service":
        from app.services.marketplace_service import marketplace_service
        return marketplace_service
    elif name == "expert_service":
        from app.services.expert_service import expert_service
        return expert_service
    elif name == "nasa_power_service":
        from app.services.nasa_service import nasa_power_service
        return nasa_power_service
    elif name == "weather_service":
        from app.services.weather_service import weather_service
        return weather_service
    elif name == "rag_service":
        from app.services.rag_knowledge_service import rag_service
        return rag_service
    elif name == "gemini_service":
        from app.services.gemini_service import gemini_service
        return gemini_service
    elif name == "ai_treatment_service":
        from app.services.ai_treatment_service import ai_treatment_service
        return ai_treatment_service
    elif name == "chat_service":
        from app.services.chat_service import chat_service
        return chat_service
    elif name == "voice_service":
        from app.services.voice_service import voice_service
        return voice_service
    elif name == "region_service":
        from app.services.region_service import region_service
        return region_service
    raise AttributeError(f"module '{__name__}' has no attribute '{name}'")


__all__ = [
    "diagnosis_service",
    "risk_service",
    "recommendation_service",
    "marketplace_service",
    "expert_service",
    "nasa_power_service",
    "weather_service",
    "rag_service",
    "gemini_service",
    "ai_treatment_service",
    "chat_service",
    "voice_service",
    "region_service",
]

