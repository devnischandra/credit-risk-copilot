from pydantic_settings import BaseSettings, SettingsConfigDict

# app setting's blueprint
class Settings(BaseSettings):
    APP_NAME: str = "AI Financial & Credit Risk Copilot"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

settings = Settings()