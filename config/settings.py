from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    bot_token: str = ""
    database_url: str = "postgresql+asyncpg://postgres:postgres@db:5432/gac_voyage"
    admin_host: str = "0.0.0.0"
    admin_port: int = 8000
    app_host: str = "0.0.0.0"
    app_port: int = 8080
    media_dir: str = "./generated"
    contract_company_name: str = "GAC Voyage"


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()
