from __future__ import annotations

from functools import lru_cache
from typing import List

from pydantic import AnyHttpUrl, Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "HealthPulse AI Backend"
    app_env: str = "development"
    app_debug: bool = False
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    host: str = "0.0.0.0"
    port: int = 8000
    cors_origins: str = "http://localhost:5173,http://localhost:3000"

    supabase_url: str = ""
    supabase_anon_key: str = ""
    supabase_service_role_key: str = ""
    supabase_jwt_secret: str = ""
    supabase_jwt_aud: str = "authenticated"
    supabase_jwt_issuer: str = ""
    supabase_jwks_url: str = ""

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/healthpulse"
    database_pool_size: int = 5
    database_max_overflow: int = 10

    supabase_storage_bucket: str = "datasets"
    max_upload_size_mb: int = 25

    rate_limit_per_minute: int = 120
    trusted_proxy_headers: bool = False

    demo_mode: bool = False
    allow_synthetic_predictions: bool = False
    model_registry_path: str = "./artifacts/models"

    @field_validator("cors_origins")
    @classmethod
    def validate_cors(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("CORS_ORIGINS must not be empty")
        return v

    @property
    def cors_origin_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"


@lru_cache
def get_settings() -> Settings:
    return Settings()
