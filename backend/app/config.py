"""Application settings loaded from environment variables."""

from typing import Literal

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

    cors_origin_regex: str = r"https://themis-[a-z0-9-]+\.vercel\.app"

    # Supabase Auth: used to check access tokens from signed-in users
    supabase_url: str = ""
    supabase_publishable_key: str = ""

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

    # Comma-separated IDs of retired signing keys whose dossiers should still verify
    themis_trusted_key_ids: str = ""

    # Metered endpoint payments: "disabled" (default), "sandbox" (no money moves) or "x402"
    themis_payments_mode: Literal["disabled", "sandbox", "x402"] = "disabled"
    themis_public_base_url: str = ""
    x402_facilitator_url: str = ""
    x402_facilitator_api_key: str = ""
    x402_pay_to: str = ""
    x402_network: str = "base"
    x402_asset: str = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"

    alpharidge_api_key: str = ""
    bitts_api_key: str = ""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
