from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # App
    app_name: str = "ApplyAI"
    environment: str = "development"
    log_level: str = "INFO"
    secret_key: str = "CHANGE_ME"
    backend_cors_origins: list[str] = ["http://localhost:3000"]

    # Anthropic
    anthropic_api_key: str

    # Google  [YOUR GOOGLE API KEY IS WIRED IN FROM .env]
    google_api_key: str = ""        # Set GOOGLE_API_KEY in .env
    google_cse_id: str = ""         # Set GOOGLE_CSE_ID in .env

    # Database
    database_url: str = "sqlite+aiosqlite:///./applyai.db"

    # MinIO / S3
    minio_endpoint: str = "localhost:9000"
    minio_access_key: str = "applyai_minio"
    minio_secret_key: str = "applyai_minio_secret"
    minio_bucket_cvs: str = "cvs"
    minio_bucket_pdfs: str = "pdfs"
    minio_use_ssl: bool = False

    # LaTeX
    pdflatex_path: str = "pdflatex"
    latex_compile_timeout: int = 30


@lru_cache
def get_settings() -> Settings:
    return Settings()
