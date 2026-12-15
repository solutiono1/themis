"""Application settings loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for Themis backend and Bittensor subnet adapters."""

    themis_env: str = "development"
    themis_subnet_timeout_seconds: float = 15.0

    chutes_api_key: str = ""
    targon_api_key: str = ""
    bitmind_api_key: str = ""
    desearch_api_key: str = ""
    macrocosmos_api_key: str = ""
    alpharidge_api_key: str = ""
    bitts_api_key: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
