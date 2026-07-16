import os
from typing import List
from pydantic import AnyHttpUrl, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    API_V1_STR: str = "/api/v1"
    PROJECT_NAME: str = "Bharat Climate Twin AI"
    
    # Database Settings
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: str = "5432"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "bharat_climate_twin"
    SQLALCHEMY_DATABASE_URI: str | None = None

    @field_validator("SQLALCHEMY_DATABASE_URI", mode="before")
    @classmethod
    def assemble_db_connection(cls, v: str | None, values) -> str:
        if isinstance(v, str):
            return v
        data = values.data
        host = data.get("POSTGRES_HOST") or data.get("POSTGRES_SERVER") or "localhost"
        port = data.get("POSTGRES_PORT") or "5432"
        return f"postgresql://{data.get('POSTGRES_USER')}:{data.get('POSTGRES_PASSWORD')}@{host}:{port}/{data.get('POSTGRES_DB')}"

    # Security & CORS
    SECRET_KEY: str = "SUPER_SECRET_KEY_FOR_LOCAL_DEV_ONLY_CHANGE_IN_PROD"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 Days
    
    # CORS Origins (JSON list)
    BACKEND_CORS_ORIGINS: List[AnyHttpUrl] = []

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(cls, v: str | List[str]) -> List[str] | str:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    # Ingestion Directory Configurations
    DATA_DIR_RAW: str = "data/raw"
    DATA_DIR_PROCESSED: str = "data/processed"
    
    # Models weights path
    MODEL_WEIGHTS_PATH: str = "ai-engine/weights"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


# Instantiate the global settings configuration object
settings = Settings()
