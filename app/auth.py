"""Password hashing, signed session cookies and auth dependencies."""

from typing import Optional

import bcrypt
from fastapi import Depends, HTTPException, Request, Response
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from sqlalchemy.orm import Session

from app.config import (
    IS_PRODUCTION,
    SECRET_KEY,
    SESSION_COOKIE_NAME,
    SESSION_MAX_AGE,
)
from app.db import get_db
from app.models import User

_serializer = URLSafeTimedSerializer(SECRET_KEY, salt="session")


class AuthRedirect(Exception):
    """Raised by require_user when a page request must go to /login."""


# --- Passwords -------------------------------------------------------------


def hash_password(password: str) -> str:
    """Return a bcrypt hash of the password (never store plaintext)."""
    return bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def verify_password(password: str, password_hash: str) -> bool:
    """Check a plaintext password against a stored bcrypt hash."""
    try:
        return bcrypt.checkpw(password.encode("utf-8"), password_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False


# --- Session cookie --------------------------------------------------------


def _is_secure_cookie() -> bool:
    return IS_PRODUCTION


def set_session_cookie(response: Response, user_id: int) -> None:
    token = _serializer.dumps({"uid": user_id})
    response.set_cookie(
        key=SESSION_COOKIE_NAME,
        value=token,
        max_age=SESSION_MAX_AGE,
        httponly=True,
        samesite="lax",
        secure=_is_secure_cookie(),
        path="/",
    )


def clear_session_cookie(response: Response) -> None:
    response.delete_cookie(
        key=SESSION_COOKIE_NAME,
        httponly=True,
        samesite="lax",
        secure=_is_secure_cookie(),
        path="/",
    )


def _read_user_id(request: Request) -> Optional[int]:
    token = request.cookies.get(SESSION_COOKIE_NAME)
    if not token:
        return None
    try:
        data = _serializer.loads(token, max_age=SESSION_MAX_AGE)
    except (BadSignature, SignatureExpired, Exception):
        return None
    if not isinstance(data, dict):
        return None
    uid = data.get("uid")
    return uid if isinstance(uid, int) else None


# --- Dependencies ----------------------------------------------------------


def get_current_user_optional(
    request: Request, db: Session = Depends(get_db)
) -> Optional[User]:
    """Return the logged-in user, or None for missing/invalid/stale cookies."""
    user_id = _read_user_id(request)
    if user_id is None:
        return None
    return db.get(User, user_id)


def _wants_html(request: Request) -> bool:
    """True for browser page requests (including curl's default */*)."""
    accept = request.headers.get("accept", "")
    if not accept:
        return True
    accept = accept.lower()
    return "text/html" in accept or "*/*" in accept


def require_user(request: Request, db: Session = Depends(get_db)) -> User:
    """Return the logged-in user, or block the request.

    Page requests are sent to /login with 303. HTMX and non-HTML requests
    get a 401.
    """
    user = get_current_user_optional(request, db)
    if user is not None:
        return user
    if request.headers.get("hx-request", "").lower() == "true" or not _wants_html(request):
        raise HTTPException(status_code=401, detail="Not authenticated")
    raise AuthRedirect()
