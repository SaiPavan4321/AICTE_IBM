"""
BlueprintAI – Centralized Configuration
All application settings are loaded from environment variables.
Modify .env to change behavior without touching code.
"""
import os
import sys
from pathlib import Path
from dotenv import load_dotenv

# Always resolve .env relative to this file's directory (blueprintai/)
# so the app works regardless of the working directory it is launched from.
_ENV_PATH = Path(__file__).parent / ".env"
load_dotenv(dotenv_path=_ENV_PATH, override=False)


class Config:
    # ── Flask ──────────────────────────────────────────────────────
    SECRET_KEY: str = os.getenv("FLASK_SECRET_KEY", "blueprintai-dev-secret-2024")
    DEBUG: bool = os.getenv("FLASK_DEBUG", "False").lower() == "true"
    PORT: int = int(os.getenv("FLASK_PORT", 5000))

    # ── IBM watsonx.ai ─────────────────────────────────────────────
    IBM_API_KEY: str = os.getenv("IBM_API_KEY", "")
    IBM_PROJECT_ID: str = os.getenv("IBM_PROJECT_ID", "")
    IBM_WATSONX_URL: str = os.getenv(
        "IBM_WATSONX_URL", "https://us-south.ml.cloud.ibm.com"
    )

    # ── Granite Model ──────────────────────────────────────────────
    GRANITE_MODEL_ID: str = os.getenv(
        "GRANITE_MODEL_ID", "ibm/granite-4-h-small"
    )

    # ── Generation Parameters ──────────────────────────────────────
    MAX_NEW_TOKENS: int = int(os.getenv("MAX_NEW_TOKENS", 4096))
    TEMPERATURE: float = float(os.getenv("TEMPERATURE", 0.7))
    TOP_P: float = float(os.getenv("TOP_P", 0.9))
    REPETITION_PENALTY: float = float(os.getenv("REPETITION_PENALTY", 1.1))

    # ── Application ────────────────────────────────────────────────
    APP_LANGUAGE: str = os.getenv("APP_LANGUAGE", "English")
    APP_COUNTRY: str = os.getenv("APP_COUNTRY", "India")
    APP_CURRENCY: str = os.getenv("APP_CURRENCY", "INR")
    APP_THEME: str = os.getenv("APP_THEME", "dark")

    # ── Export ─────────────────────────────────────────────────────
    EXPORT_DIR: str = os.getenv("EXPORT_DIR", "exports")

    # ── Request Timeouts ───────────────────────────────────────────
    REQUEST_TIMEOUT: int = int(os.getenv("REQUEST_TIMEOUT", 120))
    MAX_RETRIES: int = int(os.getenv("MAX_RETRIES", 2))

    @classmethod
    def validate(cls) -> list[str]:
        """
        Validate required IBM credentials.
        Returns a list of human-readable error strings (empty = all OK).
        """
        errors: list[str] = []
        if not cls.IBM_API_KEY:
            errors.append(
                "IBM_API_KEY is missing. "
                "Set it in blueprintai/.env (see .env.example)."
            )
        if not cls.IBM_PROJECT_ID:
            errors.append(
                "IBM_PROJECT_ID is missing. "
                "Set it in blueprintai/.env (see .env.example)."
            )
        if not cls.IBM_WATSONX_URL.startswith("https://"):
            errors.append(
                f"IBM_WATSONX_URL looks invalid: '{cls.IBM_WATSONX_URL}'. "
                "Expected format: https://<region>.ml.cloud.ibm.com"
            )
        if not cls.GRANITE_MODEL_ID:
            errors.append(
                "GRANITE_MODEL_ID is missing. "
                "Default: ibm/granite-3-3-8b-instruct"
            )
        return errors

    @classmethod
    def to_dict(cls) -> dict:
        """Return safe (non-secret) config as dict for frontend use."""
        return {
            "granite_model_id": cls.GRANITE_MODEL_ID,
            "max_new_tokens": cls.MAX_NEW_TOKENS,
            "temperature": cls.TEMPERATURE,
            "top_p": cls.TOP_P,
            "app_language": cls.APP_LANGUAGE,
            "app_country": cls.APP_COUNTRY,
            "app_currency": cls.APP_CURRENCY,
            "app_theme": cls.APP_THEME,
        }
