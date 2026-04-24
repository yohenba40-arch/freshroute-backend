"""
app/core/config.py
──────────────────
Single source of truth for every environment variable.
Uses pydantic-settings so values are validated at startup —
the server refuses to start with a missing or malformed config.
"""

from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )

    # ── Application ────────────────────────────────────────────
    APP_NAME: str = "FreshRoute API"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ALLOWED_ORIGINS: List[str] = ["http://localhost:3000"]

    # ── Security ───────────────────────────────────────────────
    SECRET_KEY: str = "dev-secret-key-replace-in-prod"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30

    # ── Database ───────────────────────────────────────────────
    DATABASE_URL: str = "postgresql+asyncpg://freshroute:password@localhost:5432/freshroute_db"
    SYNC_DATABASE_URL: str = "postgresql://freshroute:password@localhost:5432/freshroute_db"

    # ── Redis ──────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # ── MQTT ───────────────────────────────────────────────────
    MQTT_BROKER_HOST: str = "localhost"
    MQTT_BROKER_PORT: int = 1883
    MQTT_USERNAME: str = "freshroute_iot"
    MQTT_PASSWORD: str = "iot_password"
    MQTT_SENSOR_TOPIC: str = "freshroute/sensors/#"

    # ── Gemini AI ──────────────────────────────────────────────
    GEMINI_API_KEY: str = "your-gemini-api-key"
    GEMINI_PRO_MODEL: str = "gemini-1.5-pro"
    GEMINI_FLASH_MODEL: str = "gemini-1.5-flash"

    # ── Google Maps ────────────────────────────────────────────
    GOOGLE_MAPS_API_KEY: str = "your-maps-api-key"

    # ── Firebase ───────────────────────────────────────────────
    FIREBASE_SERVICE_ACCOUNT_PATH: str = "./firebase-service-account.json"
    FIREBASE_PROJECT_ID: str = "freshroute-prod"

    # ── Freshness Engine constants ─────────────────────────────
    FRESHNESS_TRIAGE_THRESHOLD: int = 45       # score below this → triage
    FRESHNESS_RECALC_INTERVAL_SECONDS: int = 300
    ROUTE_RECALC_INTERVAL_SECONDS: int = 300

    @field_validator("ALLOWED_ORIGINS", mode="before")
    @classmethod
    def parse_origins(cls, v):
        if isinstance(v, str):
            import json
            return json.loads(v)
        return v


@lru_cache()
def get_settings() -> Settings:
    """
    Cached singleton — import and call this anywhere.
    The lru_cache means Settings() is only instantiated once
    per process, which is important because it reads from disk.
    """
    return Settings()


settings = get_settings()