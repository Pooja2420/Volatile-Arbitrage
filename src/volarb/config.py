"""
Central settings, loaded from environment variables / a .env file.
Never hardcode secrets: SECRET_KEY, WRDS_USERNAME, etc. all come from env.
"""
from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    secret_key: str = "CHANGE_ME_INSECURE_DEV_ONLY"  # override via SECRET_KEY env var in any real deployment
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    # demo credentials for the single-user auth flow (see api/auth.py) —
    # override via env vars; a real deployment would back this with a
    # proper user store + hashed passwords per user, not a single pair.
    demo_username: str = "analyst"
    demo_password_hash: str = ""  # set via DEMO_PASSWORD_HASH env var (bcrypt hash)

    cors_origins: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    default_data_provider: str = "yfinance"  # "yfinance" | "csv" | "wrds"
    csv_data_dir: str = "./data"


settings = Settings()
