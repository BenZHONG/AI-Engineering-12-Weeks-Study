import os
from functools import lru_cache

from dotenv import load_dotenv
from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()


class Settings(BaseSettings):
    """Loads settings from environment variables and .env."""

    app_name: str = "AI-Engineering-12-Weeks-Study"  # The application’s display name.
    app_env: str = (
        "development"  # Identifies the environment, such as development or production.
    )

    openai_api_key: SecretStr | None = SecretStr(
        os.getenv("OPENAI_API_KEY", "")
    )  # Holds the API key if one is configured.
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    openai_embeddings_model: str = os.getenv(
        "OPENAI_EMBEDDINGS_MODEL", "text-embedding-3-small"
    )

    database_path: str = "./data/ai_engineering.db"  # Specifies where the SQLite database will be stored.

    # Configures how settings are loaded.
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


# The @lru_cache decorator is useful
# because the application generally needs one consistent configuration object during its lifetime.
@lru_cache  # Reuses the settings object instead of creating it repeatedly.
def get_settings() -> Settings:
    return Settings()
