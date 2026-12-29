"""FastAPI application entry point."""

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, RedirectResponse, Response
from starlette.exceptions import HTTPException as StarletteHTTPException

from app import models  # noqa: F401  (register models with Base.metadata)
from app.auth import AuthRedirect
from app.db import Base, engine
from app.routes import auth as auth_routes
from app.routes import lists as lists_routes
from app.templating import templates

logger = logging.getLogger("app")


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="To-Do List Web App", lifespan=lifespan)

app.include_router(auth_routes.router)
app.include_router(lists_routes.router)


def _wants_html(request: Request) -> bool:
    """True for browser page requests (including curl's default */*)."""
    accept = request.headers.get("accept", "")
    if not accept:
        return True
    accept = accept.lower()
    return "text/html" in accept or "*/*" in accept


def _error_page(
    request: Request, status_code: int, title: str, message: str
) -> Response:
    return templates.TemplateResponse(
        request,
        "error.html",
        {"status_code": status_code, "title": title, "message": message},
        status_code=status_code,
    )


@app.middleware("http")
async def security_headers(request: Request, call_next):
    """Add security headers to every response and hide unexpected errors."""
    try:
        response = await call_next(request)
    except Exception:
        logger.exception(
            "Unhandled error on %s %s", request.method, request.url.path
        )
        response = _error_page(
            request,
            500,
            "Something went wrong",
            "An unexpected error occurred. Please try again.",
        )
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "same-origin")
    return response


@app.exception_handler(AuthRedirect)
async def auth_redirect_handler(request: Request, exc: AuthRedirect) -> Response:
    return RedirectResponse("/login", status_code=303)


@app.exception_handler(StarletteHTTPException)
async def http_exception_handler(
    request: Request, exc: StarletteHTTPException
) -> Response:
    if exc.status_code == 404 and _wants_html(request):
        return _error_page(
            request,
            404,
            "Page not found",
            "The page or item you asked for does not exist, or it is not yours.",
        )
    return JSONResponse(
        {"detail": exc.detail}, status_code=exc.status_code, headers=exc.headers
    )


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
