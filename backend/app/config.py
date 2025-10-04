"""Application configuration module."""
from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import List

from pydantic import Field
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Centralised environment configuration."""

    app_name: str = "TDMS Platform"
    api_prefix: str = "/v1"
    database_url: str = Field(default="sqlite:///./tdms.db", alias="TDMS_DATABASE_URL")
    alembic_ini: str = Field(default="backend/alembic.ini", alias="TDMS_ALEMBIC_INI")
    allowed_origins: List[str] = Field(default_factory=lambda: ["*"])
    enable_cors: bool = Field(default=True, alias="TDMS_ENABLE_CORS")

    storage_dir: Path = Field(default=Path("storage"), alias="TDMS_STORAGE_DIR")
    plot_dir: Path = Field(default=Path("storage/plots"), alias="TDMS_PLOT_DIR")
    ingest_dir: Path = Field(default=Path("storage/ingest"), alias="TDMS_INGEST_DIR")

    plugin_dir: Path = Field(default=Path("plugins"), alias="TDMS_PLUGIN_DIR")
    enable_plugins: bool = Field(default=True, alias="TDMS_ENABLE_PLUGINS")

    auth_oidc_issuer: str = Field(default="", alias="TDMS_OIDC_ISSUER")
    auth_oidc_client_id: str = Field(default="", alias="TDMS_OIDC_CLIENT_ID")
    auth_oidc_client_secret: str = Field(default="", alias="TDMS_OIDC_CLIENT_SECRET")

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Return cached application settings."""

    settings = Settings()
    for directory in (settings.storage_dir, settings.plot_dir, settings.ingest_dir, settings.plugin_dir):
        directory.mkdir(parents=True, exist_ok=True)
    return settings
