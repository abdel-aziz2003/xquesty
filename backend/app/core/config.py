"""
app/core/config.py
==================
MVC ROLE: **MODEL** (backend, configuration/data layer). A typed Settings data
structure that loads and validates the app's environment configuration (DB URLs,
secrets, CORS origin). It is configuration *data*, consumed by the Model
(database.py) and the Controllers (main.py, security.py).

Central configuration for the whole backend.

Instead of scattering os.getenv(...) calls everywhere, we define ONE
typed Settings class. Pydantic reads the .env file, validates the
values, and converts types (e.g. "true" -> bool True) automatically.

Anywhere in the app you can then write:

    from app.core.config import settings
    settings.DATABASE_URL
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Absolute path to backend/.env (this file is backend/app/core/config.py, so
# two parents up is backend/). Using an absolute path means the config loads
# identically no matter which directory the process was started from.
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


class Settings(BaseSettings):
    """All environment-driven configuration, validated and typed."""

    # Tell pydantic WHERE to read variables from and how to behave.
    model_config = SettingsConfigDict(
        env_file=ENV_FILE,          # absolute path to backend/.env (see above)
        env_file_encoding="utf-8",
        extra="ignore",             # ignore unrelated env vars instead of crashing
    )

    # --- Application ---
    APP_NAME: str = "XQuesty API"
    APP_ENV: str = "development"
    DEBUG: bool = True

    # --- Database ---
    # Empty defaults so the Sprint 0 server (health endpoints only) can
    # boot WITHOUT a database. In Phase B / Sprint 1 you put the real
    # Supabase strings in backend/.env and the engine starts using them.
    DATABASE_URL: str = ""          # transaction pooler — used by the app
    DIRECT_URL: str = ""            # direct connection — used by Alembic

    # --- Security (used from Sprint 1) ---
    SECRET_KEY: str = "change-me"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # --- CORS ---
    FRONTEND_ORIGIN: str = "http://localhost:5173"


@lru_cache
def get_settings() -> Settings:
    """
    Build the Settings object ONCE and cache it.

    @lru_cache means the .env file is read a single time; every later
    call returns the same cached object instead of re-parsing the file.
    """
    return Settings()


# Import-ready singleton used across the codebase.
settings = get_settings()
