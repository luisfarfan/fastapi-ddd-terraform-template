"""Application configuration."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings.

    These settings can be configured via environment variables.
    """

    # API Settings
    api_title: str = "myproject API"
    api_version: str = "1.0.0"  # Semantic versioning (updated via releases)
    debug: bool = False

    # Server Settings
    host: str = "0.0.0.0"
    port: int = 8000
    reload: bool = True

    # CORS Settings
    cors_origins: list[str] = ["*"]

    # Security
    secret_key: str = "your-secret-key-change-this-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@127.0.0.1:5433/myproject"

    # OpenAI
    openai_api_key: str = "sk-your-openai-api-key-here"  # Configure in .env
    openai_model: str = "gpt-4o-mini"  # or 'gpt-4o', 'gpt-4-turbo'
    whisper_model: str = "whisper-1"

    # Redis
    redis_url: str = "redis://localhost:6379/0"
    redis_cache_ttl: int = 3600  # Cache TTL in seconds (1 hour)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )


settings = Settings()

