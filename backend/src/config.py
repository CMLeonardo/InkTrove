from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application configuration, loaded from environment variables (.env).

    No security-relevant value (cookie attributes, session TTL, rate-limit
    thresholds) is ever hardcoded elsewhere in the codebase — see plan.md
    § Cookie de sessão and § Constraints.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "postgresql+asyncpg://inktrove:inktrove@localhost:5432/inktrove"

    session_cookie_name: str = "inktrove_session"
    session_cookie_secure: bool = False
    session_cookie_samesite: str = "lax"
    session_ttl_minutes: int = 120

    login_max_attempts: int = 5
    login_lockout_minutes: int = 10

    frontend_origin: str = "http://localhost:3000"


@lru_cache
def get_settings() -> Settings:
    return Settings()
