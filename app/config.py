"""Application configuration loaded from environment variables / .env."""

import os

from dotenv import load_dotenv

load_dotenv()

ENV: str = os.getenv("ENV", "development").strip().lower()
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./todo.db").strip()
SECRET_KEY: str = os.getenv("SECRET_KEY", "").strip()

IS_PRODUCTION: bool = ENV == "production"

# Development-only fallback so local startup works without a .env file.
DEV_SECRET_KEY = "dev-insecure-secret-key-change-me"
MIN_SECRET_KEY_LENGTH = 32

if IS_PRODUCTION:
    if not SECRET_KEY:
        raise RuntimeError("SECRET_KEY must be set when ENV=production")
    if len(SECRET_KEY) < MIN_SECRET_KEY_LENGTH or SECRET_KEY == DEV_SECRET_KEY:
        raise RuntimeError(
            f"SECRET_KEY must be at least {MIN_SECRET_KEY_LENGTH} characters "
            "and must not be the development default when ENV=production"
        )
elif not SECRET_KEY:
    SECRET_KEY = DEV_SECRET_KEY

SESSION_COOKIE_NAME: str = "session"
SESSION_MAX_AGE: int = 60 * 60 * 24 * 14  # 14 days
