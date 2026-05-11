"""Application configuration loaded from environment variables."""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Runtime settings for the API process."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore", env_ignore_empty=True)

    env: str = "local"
    mock_auth: bool = True
    mock_tools: bool = True
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    memory_backend: str = "local"
    local_memory_path: str = ".local_memory"
    aws_region: str = "ap-south-1"
    langfuse_enabled: bool = False


def get_settings() -> Settings:
    return Settings()
