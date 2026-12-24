import os
from typing import List, Union
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # App Settings
    APP_NAME: str = "Smart Agriculture AI Assistant"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    API_V1_STR: str = "/api/v1"

    # JWT Authentication & Security
    JWT_SECRET_KEY: str = "smart-agriculture-secret-key-super-secure-change-in-prod"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24  # 24 hours

    # CORS Settings
    BACKEND_CORS_ORIGINS: Union[List[str], str] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
    ]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    def assemble_cors_origins(cls, v: Union[str, List[str]]) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",") if i.strip()]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # Database Connection Settings (PostgreSQL via DATABASE_URL recommended; MySQL fallback fields)
    DB_HOST: str = "localhost"
    DB_PORT: int = 3306
    DB_USER: str = "root"
    DB_PASSWORD: str = "root"
    DB_NAME: str = "smart_agriculture"
    DATABASE_URL: Union[str, None] = None

    @property
    def sqlalchemy_database_uri(self) -> str:
        if self.DATABASE_URL:
            uri = self.DATABASE_URL.strip()
            # Normalize standard PostgreSQL schemes for SQLAlchemy 2.0 + psycopg2
            if uri.startswith("postgres://"):
                return "postgresql+psycopg2://" + uri[len("postgres://"):]
            if uri.startswith("postgresql://"):
                return "postgresql+psycopg2://" + uri[len("postgresql://"):]
            return uri
        return f"mysql+pymysql://{self.DB_USER}:{self.DB_PASSWORD}@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}?charset=utf8mb4"

    # NASA POWER API Settings
    NASA_POWER_BASE_URL: str = "https://power.larc.nasa.gov/api/temporal/daily/point"
    NASA_POWER_API_KEY: str = ""

    # Botanical Species & Disease APIs (PlantNet, Perenual, Plant.id)
    PLANTNET_API_KEY: str = ""
    PLANTNET_BASE_URL: str = "https://my-api.plantnet.org/v2/identify"
    PERENUAL_API_KEY: str = ""
    PERENUAL_BASE_URL: str = "https://perenual.com/api"
    PLANT_ID_API_KEY: str = ""
    PLANT_ID_BASE_URL: str = "https://plant.id/api/v3"
    CROP_HEALTH_API_KEY: str = ""
    CROP_HEALTH_BASE_URL: str = "https://crop.kindwise.com/api/v1"

    # Multimodal & LLM Cloud Engines (Gemini & Groq)
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-3-flash-preview"
    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = "openai/gpt-oss-120b"
    WEATHER_API_KEY: str = ""

    # Open Government Data & Mandi API Settings
    DATA_GOV_IN_API_KEY: str = ""
    MANDI_API_KEY: str = ""
    RAPIDAPI_KEY: str = ""
    RAPIDAPI_HOST: str = ""


    # ML Model Checkpoint Paths
    MODELS_DIR: str = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../models"))
    CNN_MODEL_PATH: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../models/cnn/best_model.pt")
    )
    CNN_CLASS_MAP_PATH: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../models/cnn/class_to_idx.json")
    )
    YOLO_MODEL_PATH: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../../models/yolo/yolo_severity_detector.pt")
    )
    XGBOOST_MODEL_PATH: str = os.path.abspath(
        os.path.join(os.path.dirname(__file__), "../../../models/risk/xgboost_risk_model.json")
    )
    DEVICE: str = "cuda"

    # Model Execution Modes (Granular per-model flags with master fallback)
    USE_MOCK_MODELS: bool = False
    USE_MOCK_CNN: bool = False
    USE_MOCK_YOLO: bool = False
    USE_MOCK_RISK: bool = False

    # Confidence Threshold for Expert Escalation (default 0.70)
    CONFIDENCE_THRESHOLD: float = 0.70
    DIAGNOSIS_CONFIDENCE_THRESHOLD: float = 0.70  # backward-compatible alias

    # Feature Toggles (SMS disabled until Phase 6 with explicit consent)
    FEATURE_SMS: bool = False

    # Upload constraints
    MAX_IMAGE_SIZE_BYTES: int = 15 * 1024 * 1024  # 15MB limit

    @field_validator("CNN_MODEL_PATH", "CNN_CLASS_MAP_PATH", "YOLO_MODEL_PATH", "XGBOOST_MODEL_PATH", mode="before")
    def resolve_model_path(cls, v: str) -> str:
        if isinstance(v, str) and v and not os.path.isabs(v):
            backend_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "../.."))
            candidate = os.path.abspath(os.path.join(backend_dir, v))
            if os.path.exists(candidate):
                return candidate
            repo_candidate = os.path.abspath(os.path.join(backend_dir, "..", v))
            if os.path.exists(repo_candidate):
                return repo_candidate
            return candidate
        return v

    model_config = SettingsConfigDict(
        env_file=("backend/.env", ".env"),
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )


settings = Settings()
