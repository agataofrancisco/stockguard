"""Configuração centralizada com Pydantic Settings."""

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    demo_mode: bool = Field(default=True)
    database_url: str = Field(
        default="postgresql+psycopg://stockguard:stockguard@localhost:5432/stockguard",
    )
    log_level: str = Field(default="INFO")


settings = Settings()
