
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "NEXUS AI"
    APP_VERSION: str = "0.1.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    DATABASE_URL: str
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )
    DOCUMENT_STORAGE_DIR: str = "storage/documents"
    MAX_DOCUMENT_SIZE_MB: int = 10
    ALLOWED_DOCUMENT_EXTENSIONS: list[str] = [
        ".pdf",
        ".docx",
        ".txt",
    ]


settings = Settings()
