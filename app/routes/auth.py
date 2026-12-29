"""Auth routes: signup, login, logout."""

from fastapi import APIRouter, Depends, Form, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy import func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.auth import (
    clear_session_cookie,
    get_current_user_optional,
    hash_password,
    set_session_cookie,
    verify_password,
)
from app.db import get_db
from app.models import User
from app.templating import templates

router = APIRouter()


def _render(request: Request, template: str, **context) -> Response:
    return templates.TemplateResponse(request, template, context)


@router.get("/signup")
def signup_page(
    request: Request,
    user: User | None = Depends(get_current_user_optional),
) -> Response:
    if user is not None:
        return RedirectResponse("/", status_code=303)
    return _render(request, "signup.html", email="", username="", errors=[])


@router.post("/signup")
def signup_submit(
    request: Request,
    email: str = Form(""),
    username: str = Form(""),
    password: str = Form(""),
    db: Session = Depends(get_db),
) -> Response:
    email_clean = email.strip().lower()
    username_clean = username.strip()
    password_clean = password.strip()
    errors: list[str] = []

    if not email_clean:
        errors.append("Email is required.")
    if not username_clean:
        errors.append("Username is required.")
    if not password_clean:
        errors.append("Password is required.")

    if not errors:
        existing_email = db.scalar(select(User).where(User.email == email_clean))
        if existing_email is not None:
            errors.append("An account with this email already exists.")
        existing_username = db.scalar(
            select(User).where(func.lower(User.username) == username_clean.lower())
        )
        if existing_username is not None:
            errors.append("This username is already taken.")

    if errors:
        return _render(
            request,
            "signup.html",
            email=email_clean,
            username=username_clean,
            errors=errors,
        )

    user = User(
        email=email_clean,
        username=username_clean,
        password_hash=hash_password(password_clean),
    )
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return _render(
            request,
            "signup.html",
            email=email_clean,
            username=username_clean,
            errors=["An account with this email or username already exists."],
        )
    db.refresh(user)

    response = RedirectResponse("/", status_code=303)
    set_session_cookie(response, user.id)
    return response


@router.get("/login")
def login_page(
    request: Request,
    user: User | None = Depends(get_current_user_optional),
) -> Response:
    if user is not None:
        return RedirectResponse("/", status_code=303)
    return _render(request, "login.html", identifier="", errors=[])


@router.post("/login")
def login_submit(
    request: Request,
    identifier: str = Form(""),
    password: str = Form(""),
    db: Session = Depends(get_db),
) -> Response:
    identifier_clean = identifier.strip()
    password_clean = password.strip()
    errors: list[str] = []

    if not identifier_clean:
        errors.append("Email or username is required.")
    if not password_clean:
        errors.append("Password is required.")

    user = None
    if not errors:
        user = db.scalar(
            select(User).where(
                or_(
                    User.email == identifier_clean.lower(),
                    func.lower(User.username) == identifier_clean.lower(),
                )
            )
        )
        if user is None or not verify_password(password_clean, user.password_hash):
            user = None
            errors.append("Invalid credentials.")

    if user is None:
        return _render(
            request,
            "login.html",
            identifier=identifier_clean,
            errors=errors,
        )

    response = RedirectResponse("/", status_code=303)
    set_session_cookie(response, user.id)
    return response


@router.post("/logout")
def logout() -> Response:
    response = RedirectResponse("/login", status_code=303)
    clear_session_cookie(response)
    return response
