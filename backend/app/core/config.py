import json
from typing import Annotated

from pydantic import field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "Scrapper API"
    DATABASE_URL: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/scrapper"
    TELEGRAM_BOT_TOKEN: str = ""
    TELEGRAM_CHAT_ID: str = ""
    CORS_ORIGINS: Annotated[list[str], NoDecode] = [
        "http://localhost:3000",
        "http://localhost:5173",
        "https://scrapper-five-snowy.vercel.app",
    ]
    RSS_FEEDS: list[str] = []
    PIPELINE_SECRET_KEY: str = ""

    @field_validator("CORS_ORIGINS", mode="before")
    @classmethod
    def parse_cors_origins(cls, value: str | list[str]) -> list[str]:
        if isinstance(value, str):
            try:
                origins = json.loads(value)
            except json.JSONDecodeError:
                origins = value.split(",")
        else:
            origins = value
        return [origin.strip().rstrip("/") for origin in origins if origin.strip()]

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
    )


settings = Settings()
