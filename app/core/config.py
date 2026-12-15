from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Application metadata
    APP_NAME: str = "Credit Risk Copilot"
    APP_ENV: str = "development"
    DEBUG: bool = False
    API_V1_PREFIX: str = "/api/v1"

    # Database connection string
    DATABASE_URL: str

    # Security secret
    SECRET_KEY: str

    # jwt
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Tell pydantic-settings where to load variables from
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

@lru_cache
def get_settings() -> Settings:
    """
    Cached settings loader so .env is parsed once per process
    rather than re-reading disk on every request.
    """
    return Settings()


settings = get_settings()
