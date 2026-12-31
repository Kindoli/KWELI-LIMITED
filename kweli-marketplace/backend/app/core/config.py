"""Settings, read from environment variables. Nothing secret is written in the code."""

from functools import lru_cache
from typing import Literal, Self

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """A field without a default is required. The API refuses to start if one is missing."""

    # Without this, the message about a wrong setting would print all of them, passwords included
    model_config = SettingsConfigDict(hide_input_in_errors=True)

    app_env: Literal["development", "test", "staging", "production"]
    site_url: str
    database_url: SecretStr  # SecretStr hides the value if the settings are ever printed
    field_encryption_key: SecretStr = Field(min_length=32)

    # Files. The browser reaches the storage at another address than the API does inside Docker.
    storage_connection_string: SecretStr
    storage_public_url: str

    # Email goes through SMTP, which Mailpit and real providers both accept
    smtp_host: str = "mail"
    smtp_port: int = 1025
    smtp_username: str = ""
    smtp_password: SecretStr = SecretStr("")
    email_from: str = "KWELI <no-reply@kweli.example>"

    # "log" prints the code in the API's messages. A real provider is added before launch.
    sms_provider: Literal["log"] = "log"

    @property
    def is_local(self) -> bool:
        return self.app_env in ("development", "test")

    @property
    def show_api_docs(self) -> bool:
        return self.app_env != "production"

    @model_validator(mode="after")
    def refuse_example_secrets(self) -> Self:
        if not self.is_local:
            if self.field_encryption_key.get_secret_value().startswith("change-me"):
                raise ValueError("FIELD_ENCRYPTION_KEY still has the example value")
            if not self.site_url.startswith("https://"):
                raise ValueError("SITE_URL must start with https://")
        return self


@lru_cache
def get_settings() -> Settings:
    """Read the settings once and reuse them."""
    return Settings()  # values come from the environment
