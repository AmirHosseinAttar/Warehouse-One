"""Application configuration loaded from environment variables."""

from dataclasses import dataclass
import os

import streamlit as st
from dotenv import load_dotenv

load_dotenv()


def _setting(name: str, default: str | None = None) -> str | None:
    """Read local environment variables first, then Streamlit Cloud secrets."""
    value = os.getenv(name)
    if value:
        return value
    try:
        return st.secrets.get(name, default)
    except Exception:
        # Streamlit raises when no local/cloud secrets file is configured.
        return default


@dataclass(frozen=True)
class Settings:
    openai_api_key: str | None = _setting("OPENAI_API_KEY")
    openai_model: str = _setting("OPENAI_MODEL", "gpt-4o-mini") or "gpt-4o-mini"
    nvidia_api_key: str | None = _setting("NVIDIA_API_KEY")
    nvidia_model: str = _setting("NVIDIA_MODEL", "nvidia/nemotron-3.5-lightning-30b-a3b") or "nvidia/nemotron-3.5-lightning-30b-a3b"
    nvidia_base_url: str = _setting("NVIDIA_BASE_URL", "https://integrate.api.nvidia.com/v1") or "https://integrate.api.nvidia.com/v1"
    app_environment: str = _setting("APP_ENVIRONMENT", "demo") or "demo"


settings = Settings()
