"""Application configuration loaded from environment variables / .env."""

import os

from dotenv import load_dotenv

load_dotenv()

ENV: str = os.getenv("ENV", "development").strip().lower()
DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./todo.db").strip()
SECRET_KEY: str = os.getenv("SECRET_KEY", "").strip()

IS_PRODUCTION: bool = ENV == "production"

if not SECRET_KEY:
    if IS_PRODUCTION:
        raise RuntimeError("SECRET_KEY must be set when ENV=production")
    # Development-only fallback so local startup works without a .env file.
    SECRET_KEY = "dev-insecure-secret-key-change-me"

SESSION_COOKIE_NAME: str = "session"
SESSION_MAX_AGE: int = 60 * 60 * 24 * 14  # 14 days
