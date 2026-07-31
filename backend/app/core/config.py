import os
from functools import lru_cache
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AI Assistant Backend"
    database_url: str = Field("postgresql+asyncpg://user:password@localhost:5432/ai_assistant")
    secret_key: str = Field("supersecretkey")
    openai_api_key: str = Field("")
    allowed_origins: list[str] = ["*"]
    encryption_key: str = Field("")
    provider_timeout_seconds: int = 15
    provider_retries: int = 2
    provider_fallback: bool = True

    model_config = SettingsConfigDict(
        env_file=os.path.join(os.path.dirname(__file__), "..", ".env"),
        env_file_encoding="utf-8",
    )


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
