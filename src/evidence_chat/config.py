"""Application settings, read from environment variables and the .env file."""

from pathlib import Path

from pydantic import Field, SecretStr, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"


class ConfigError(Exception):
    """A setting is missing or invalid."""


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file_encoding="utf-8",
        extra="ignore",
        str_strip_whitespace=True,
        # Without this, a validation error could print the values it was given.
        hide_input_in_errors=True,
    )

    # SecretStr shows ********** when printed. Use .get_secret_value() to read it.
    groq_api_key: SecretStr = Field(min_length=1)
    llm_base_url: str = "https://api.groq.com/openai/v1"
    chat_model: str = "openai/gpt-oss-120b"
    embedding_model: str = "BAAI/bge-small-en-v1.5"


def load_settings(env_file: Path | None = ENV_FILE) -> Settings:
    """Load settings, or raise ConfigError naming the settings to fix."""
    try:
        return Settings(_env_file=env_file)
    except ValidationError as error:
        names = ", ".join(str(item["loc"][0]).upper() for item in error.errors())
        raise ConfigError(
            f"Missing or invalid setting: {names}. Check {ENV_FILE}"
        ) from None
