"""Application settings loaded from environment variables."""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for Themis backend and Bittensor subnet adapters."""

    themis_env: str = "development"
    themis_subnet_timeout_seconds: float = 25.0
    database_url: str = ""
    cors_origins: str = (
        "http://localhost:3000,http://127.0.0.1:3000,"
        "http://localhost:3001,http://127.0.0.1:3001"
    )

    # Live Bittensor Subnet Config
    saygm_api_key: str = ""
    saygm_base_url: str = "https://api.saygm.com/v1"
    saygm_model: str = "gpt-6-luna"

    macrocosmos_api_key: str = ""

    targon_api_key: str = ""
    targon_base_url: str = "https://api.targon.com/tha/v3"

    desearch_api_key: str = ""
    chutes_api_key: str = ""
    blockmachine_rpc_url: str = "https://rpc.blockmachine.io"

    alpharidge_api_key: str = ""
    bitts_api_key: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
