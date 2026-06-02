"""Application configuration — loaded from environment variables with sensible defaults."""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # ---- App ----
    APP_NAME: str = "dxx-api"
    APP_ENV: str = "development"
    DEBUG: bool = True
    API_V1_PREFIX: str = "/api/v1"
    SECRET_KEY: str = "change-me-in-production-use-aws-secrets-manager"

    # ---- Database ----
    DATABASE_URL: str = "postgresql+asyncpg://dxx:dxx@localhost:5432/dxx"
    DATABASE_URL_SYNC: str = "postgresql://dxx:dxx@localhost:5432/dxx"
    MONGO_URI: str = "mongodb://localhost:27017"

    # ---- Redis ----
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_URL: str = "redis://localhost:6379/1"

    # ---- JWT ----
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # ---- AI Providers ----
    LLM_PROVIDER: str = "claude"        # claude | openai | deepseek
    STT_PROVIDER: str = "deepgram"      # deepgram | azure | whisper
    TTS_PROVIDER: str = "elevenlabs"    # elevenlabs | azure | openai

    ANTHROPIC_API_KEY: str = ""
    OPENAI_API_KEY: str = ""
    DEEPGRAM_API_KEY: str = ""
    ELEVENLABS_API_KEY: str = ""
    AZURE_SPEECH_KEY: str = ""
    AZURE_SPEECH_REGION: str = ""

    # ---- AI Tuning ----
    LLM_MODEL: str = "claude-sonnet-4-6"
    LLM_MAX_TOKENS: int = 1024
    LLM_TEMPERATURE: float = 0.7
    MAX_DIALOGUE_CONTEXT: int = 10  # rounds

    # ---- S3 ----
    S3_ENDPOINT: str = ""
    S3_BUCKET: str = "dxx-audio"
    S3_REGION: str = "us-east-1"
    S3_ACCESS_KEY: str = ""
    S3_SECRET_KEY: str = ""

    # ---- CORS ----
    CORS_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # ---- Rate Limiting ----
    RATE_LIMIT_PER_MIN: int = 60
    RATE_LIMIT_PER_MIN_AI: int = 20

    # ---- Kafka (optional) ----
    KAFKA_BOOTSTRAP_SERVERS: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()
