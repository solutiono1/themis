"""Application settings loaded from environment variables."""

from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime configuration for Themis backend and Bittensor subnet adapters."""

    themis_env: str = "development"
    themis_subnet_timeout_seconds: float = 25.0
    # SN13 does not answer quickly when no post matches, so it gets a shorter limit
    themis_sn13_timeout_seconds: float = 18.0
    database_url: str = ""
    # Extra CA file for a Postgres host whose certificate is not publicly trusted
    database_ssl_root_cert: str = ""
    # Skips the server certificate check. Only for emergencies.
    database_ssl_insecure: bool = False
    cors_origins: str = (
        "http://localhost:3000,http://127.0.0.1:3000,"
        "http://localhost:3001,http://127.0.0.1:3001"
    )

    cors_origin_regex: str = r"https://themis-[a-z0-9-]+\.vercel\.app"

    # Abuse limits. The hourly total caps what the live subnet keys can spend.
    themis_requests_per_minute: int = 120
    themis_audits_per_minute: int = 10
    themis_total_audits_per_hour: int = 300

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

    # Signing and vault keys as JSON, from `python -m app.pqc.keygen`. Keep this secret.
    themis_keys_json: SecretStr = SecretStr("")
    # Or a key file on a persistent volume
    themis_key_file: str = ""
    # Set by Railway on every deployment
    railway_environment_id: str = ""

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

    @property
    def is_deployed(self) -> bool:
        """True on a hosted server, where the local disk is wiped on every deploy."""
        return self.themis_env.lower() == "production" or bool(self.railway_environment_id)


settings = Settings()
