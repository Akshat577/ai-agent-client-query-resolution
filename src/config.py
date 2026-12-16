import os
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""

    APP_NAME: str = "AI Client Query Resolution Engine"
    APP_ENV: str = "development"
    PORT: int = 8000
    HOST: str = "0.0.0.0"
    LOG_LEVEL: str = "INFO"

    # LLM Settings
    OPENAI_API_KEY: str = ""
    LLM_MODEL: str = "gpt-4o"
    LLM_TEMPERATURE: float = 0.0

    # Database
    DATABASE_URL: str = "sqlite+aiosqlite:///./data/client_queries.db"

    # MCP Server Settings
    MCP_INTERNAL_API_SERVER_ENABLED: bool = True
    MCP_DB_SERVER_ENABLED: bool = True
    MCP_SERVER_TIMEOUT_SECONDS: int = 15

    # RAG Settings
    RAG_TOP_K: int = 4
    GROUNDING_CONFIDENCE_THRESHOLD: float = 0.75
    MAX_AGENT_TURNS: int = 8

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


@lru_cache()
def get_settings() -> Settings:
    """Return cached application settings instance."""
    return Settings()
