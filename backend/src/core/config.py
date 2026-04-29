"""
ASMS Fail-Fast Configuration.

Validates all required environment variables at startup.
Refuses to boot if critical configuration is missing.
"""

from enum import Enum
from functools import lru_cache
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class AppEnvironment(str, Enum):
    DEVELOPMENT = "development"
    PRODUCTION = "production"
    TESTING = "testing"


class Settings(BaseSettings):
    """
    Central configuration with fail-fast validation.

    NFR-005: Server MUST validate all environment variables on startup
    and refuse to boot if critical configuration is missing.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Application ──────────────────────────────────────────────
    app_name: str = Field(default="asms-backend", min_length=1)
    app_env: AppEnvironment = Field(default=AppEnvironment.DEVELOPMENT)
    debug: bool = Field(default=False)
    secret_key: str = Field(..., min_length=32)

    # ── Database (PostgreSQL) ────────────────────────────────────
    database_url: str = Field(..., min_length=1)
    db_pool_size: int = Field(default=20, ge=1, le=100)
    db_max_overflow: int = Field(default=10, ge=0)
    db_pool_recycle: int = Field(default=3600, ge=60)

    @field_validator("database_url")
    @classmethod
    def validate_database_url(cls, v: str) -> str:
        if not v.startswith(("postgresql+asyncpg://", "postgresql://")):
            raise ValueError(
                "DATABASE_URL must use PostgreSQL driver "
                "(postgresql+asyncpg:// or postgresql://)"
            )
        return v

    # ── Redis ────────────────────────────────────────────────────
    redis_url: str = Field(..., min_length=1)

    @field_validator("redis_url")
    @classmethod
    def validate_redis_url(cls, v: str) -> str:
        if not v.startswith("redis://"):
            raise ValueError("REDIS_URL must start with redis://")
        return v

    # ── JWT Authentication ───────────────────────────────────────
    jwt_secret: str = Field(..., min_length=32)
    jwt_algorithm: str = Field(default="HS256")
    jwt_access_token_expire_minutes: int = Field(default=30, ge=1)
    jwt_refresh_token_expire_days: int = Field(default=7, ge=1)

    # ── Qdrant (Vector DB) ───────────────────────────────────────
    qdrant_host: str = Field(default="localhost", min_length=1)
    qdrant_port: int = Field(default=6333, ge=1, le=65535)
    qdrant_collection: str = Field(default="knowledge_context", min_length=1)

    # ── LLM (Gemini) ─────────────────────────────────────────────
    gemini_api_key: Optional[str] = Field(default=None, min_length=1)
    gemini_model: str = Field(default="gemini-2.5-flash", min_length=1)

    # ── Langfuse (Observability) ─────────────────────────────────
    langfuse_host: Optional[str] = Field(default=None, min_length=1)
    langfuse_public_key: Optional[str] = Field(default=None, min_length=1)
    langfuse_secret_key: Optional[str] = Field(default=None, min_length=1)

    # ── CORS ─────────────────────────────────────────────────────
    cors_origins: list[str] = Field(
        default=["http://localhost:3000", "http://localhost:3001", "http://127.0.0.1:3000", "http://127.0.0.1:3001"],
        description="List of allowed CORS origins for the frontend application.",
    )

    # ── Computed Properties ──────────────────────────────────────
    @property
    def is_production(self) -> bool:
        return self.app_env == AppEnvironment.PRODUCTION

    @property
    def has_llm(self) -> bool:
        return bool(self.gemini_api_key)

    @property
    def has_observability(self) -> bool:
        return bool(self.langfuse_public_key and self.langfuse_secret_key)


class ConfigValidationError(Exception):
    """Raised when critical configuration is missing at startup."""


@lru_cache
def get_settings() -> Settings:
    """
    Cached singleton for application settings.

    Fails fast on import if required env vars are missing,
    preventing the server from booting in a misconfigured state.
    """
    try:
        settings = Settings()
        # Production guard: require LLM + observability + specific CORS
        if settings.is_production:
            if not settings.has_llm:
                raise ConfigValidationError(
                    "GEMINI_API_KEY is required in production mode"
                )
            if not settings.has_observability:
                raise ConfigValidationError(
                    "LANGFUSE credentials are required in production mode"
                )
            if not settings.cors_origins or settings.cors_origins == ["*"]: # Ensure specific origins in production
                raise ConfigValidationError(
                    "CORS_ORIGINS must be explicitly set and not include '*' in production mode for security"
                )
        return settings
    except Exception as e:
        raise ConfigValidationError(
            f"Configuration validation failed: {e}\n\n"
            "Copy .env.example to .env and fill in all required values."
        ) from e
