"""App settings, read from environment variables or a .env file."""

from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Job Tracker Pro"
    database_url: str = "postgresql+psycopg://tracker:tracker@localhost:5432/job_tracker"


@lru_cache
def get_settings() -> Settings:
    return Settings()
