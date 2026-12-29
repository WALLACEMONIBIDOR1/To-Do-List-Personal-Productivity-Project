"""FastAPI application entry point."""

from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Request
from fastapi.responses import RedirectResponse, Response

from app import models  # noqa: F401  (register models with Base.metadata)
from app.auth import AuthRedirect, require_user
from app.db import Base, engine
from app.models import User
from app.routes import auth as auth_routes
from app.templating import templates


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="To-Do List Web App", lifespan=lifespan)

app.include_router(auth_routes.router)


@app.exception_handler(AuthRedirect)
async def auth_redirect_handler(request: Request, exc: AuthRedirect) -> Response:
    return RedirectResponse("/login", status_code=303)


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
def dashboard(request: Request, user: User = Depends(require_user)) -> Response:
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {"user": user},
    )
