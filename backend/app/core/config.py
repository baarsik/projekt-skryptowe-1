from __future__ import annotations

import os

from db.config import load_local_dotenv

load_local_dotenv()


def _get_required_env(name: str) -> str:
    value = os.getenv(name)
    if not value or not value.strip():
        raise RuntimeError(
            f"Missing required environment variable: {name}. "
            "Configure it in the environment before starting the application."
        )
    return value


# JWT configuration
JWT_SECRET_KEY = _get_required_env("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))

# Cookie configuration
COOKIE_NAME = os.getenv("COOKIE_NAME", "access_token")
_default_cookie_secure = "true" if os.getenv("APP_ENV") == "azure" else "false"
COOKIE_SECURE = os.getenv("COOKIE_SECURE", _default_cookie_secure).lower() == "true"
COOKIE_SAMESITE = os.getenv("COOKIE_SAMESITE", "lax")
COOKIE_HTTPONLY = os.getenv("COOKIE_HTTPONLY", "true").lower() == "true"

# Password reset configuration
PASSWORD_RESET_TOKEN_EXPIRE_HOURS = int(
    os.getenv("PASSWORD_RESET_TOKEN_EXPIRE_HOURS", "1")
)
