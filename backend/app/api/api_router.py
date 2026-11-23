from fastapi import APIRouter
from app.api.routes.auth import router as auth_router
from app.api.routes.diagnosis import router as diagnosis_router
from app.api.routes.risk import router as risk_router
from app.api.routes.recommendations import router as recommendations_router
from app.api.routes.marketplace import marketplace_router
from app.api.routes.experts import router as experts_router
from app.api.routes.chatbot import router as chatbot_router
from app.api.routes.treatment import router as treatment_router
from app.api.routes.treatment_review import router as treatment_review_router
from app.api.routes.voice import router as voice_router
from app.api.routes.regions import router as regions_router
from app.api.routes.mandi import router as mandi_router
from app.api.routes.weather import router as weather_router

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(diagnosis_router)
api_router.include_router(risk_router)
api_router.include_router(recommendations_router)
api_router.include_router(marketplace_router)
api_router.include_router(experts_router)
api_router.include_router(chatbot_router)
api_router.include_router(treatment_router)
api_router.include_router(treatment_review_router)
api_router.include_router(voice_router)
api_router.include_router(regions_router)
api_router.include_router(mandi_router)
api_router.include_router(weather_router)

__all__ = ["api_router"]


