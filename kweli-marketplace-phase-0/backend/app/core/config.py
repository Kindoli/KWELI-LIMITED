"""Settings, read from environment variables. Nothing secret is written in the code."""

from functools import lru_cache
from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """A field without a default is required. The API refuses to start if one is missing."""

    app_env: Literal["development", "test", "staging", "production"]
    site_url: str
    database_url: SecretStr  # SecretStr hides the value if the settings are ever printed

    @property
    def show_api_docs(self) -> bool:
        return self.app_env != "production"


@lru_cache
def get_settings() -> Settings:
    """Read the settings once and reuse them."""
    return Settings()  # values come from the environment
