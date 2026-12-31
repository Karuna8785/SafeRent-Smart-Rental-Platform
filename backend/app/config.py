import os
from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "SafeRent – Smart Rental & Borrowing Platform"
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./saferent.db")
    jwt_secret: str = os.getenv("JWT_SECRET", "saferent-super-secret-dev-key-change-in-production")
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 1440

    cloudinary_cloud_name: str = ""
    cloudinary_api_key: str = ""
    cloudinary_api_secret: str = ""

    upload_dir: str = os.path.join(os.path.dirname(os.path.dirname(__file__)), "uploads")
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
