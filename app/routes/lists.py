"""List routes: dashboard, create, rename, delete and detail.

Every route requires a logged-in user. Every list query is scoped to
TodoList.user_id == current_user.id, and a list that is missing or owned
by another user returns 404 (so IDs cannot be probed).
"""

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import RedirectResponse, Response
from sqlalchemy import and_, func, select
from sqlalchemy.orm import Session

from app.auth import require_user
from app.db import get_db
from app.models import TodoItem, TodoList, User
from app.templating import templates

router = APIRouter()

MAX_LIST_NAME = 120


def _user_lists(db: Session, user_id: int):
    """Return (TodoList, open_count) rows for one user, newest first."""
    stmt = (
        select(TodoList, func.count(TodoItem.id).label("open_count"))
        .outerjoin(
            TodoItem,
            and_(TodoItem.list_id == TodoList.id, TodoItem.is_done.is_(False)),
        )
        .where(TodoList.user_id == user_id)
        .group_by(TodoList.id)
        .order_by(TodoList.created_at.desc(), TodoList.id.desc())
    )
    return db.execute(stmt).all()


def _open_item_count(db: Session, list_id: int) -> int:
    return (
        db.scalar(
            select(func.count(TodoItem.id)).where(
                TodoItem.list_id == list_id,
                TodoItem.is_done.is_(False),
            )
        )
        or 0
    )


def _get_owned_list(db: Session, user_id: int, list_id: int) -> TodoList:
    todo_list = db.scalar(
        select(TodoList).where(TodoList.id == list_id, TodoList.user_id == user_id)
    )
    if todo_list is None:
        raise HTTPException(status_code=404, detail="List not found.")
    return todo_list


def _clean_name(name: str) -> tuple[str, str | None]:
    clean = name.strip()
    if not clean:
        return "", "List name is required."
    if len(clean) > MAX_LIST_NAME:
        return "", f"List name must be {MAX_LIST_NAME} characters or less."
    return clean, None


def _render_dashboard(
    request: Request,
    user: User,
    db: Session,
    *,
    error: str | None = None,
    new_list_name: str = "",
    open_rename_id: int | None = None,
    rename_value: str | None = None,
    status_code: int = 200,
) -> Response:
    return templates.TemplateResponse(
        request,
        "dashboard.html",
        {
            "user": user,
            "lists": _user_lists(db, user.id),
            "error": error,
            "new_list_name": new_list_name,
            "open_rename_id": open_rename_id,
            "rename_value": rename_value,
        },
        status_code=status_code,
    )


@router.get("/")
def dashboard(
    request: Request,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
) -> Response:
    return _render_dashboard(request, user, db)


@router.post("/lists")
def create_list(
    request: Request,
    name: str = Form(""),
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
) -> Response:
    clean, error = _clean_name(name)
    if error:
        return _render_dashboard(
            request, user, db, error=error, new_list_name=name, status_code=400
        )
    todo_list = TodoList(user_id=user.id, name=clean)
    db.add(todo_list)
    db.commit()
    return RedirectResponse("/", status_code=303)


@router.post("/lists/{list_id}/rename")
def rename_list(
    list_id: int,
    request: Request,
    name: str = Form(""),
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
) -> Response:
    todo_list = _get_owned_list(db, user.id, list_id)
    clean, error = _clean_name(name)
    if error:
        return _render_dashboard(
            request,
            user,
            db,
            error=error,
            open_rename_id=list_id,
            rename_value=name,
            status_code=400,
        )
    todo_list.name = clean
    db.commit()
    return RedirectResponse("/", status_code=303)


@router.post("/lists/{list_id}/delete")
def delete_list(
    list_id: int,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
) -> Response:
    todo_list = _get_owned_list(db, user.id, list_id)
    db.delete(todo_list)
    db.commit()
    return RedirectResponse("/", status_code=303)


@router.get("/lists/{list_id}")
def list_detail(
    list_id: int,
    request: Request,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
) -> Response:
    todo_list = _get_owned_list(db, user.id, list_id)
    return templates.TemplateResponse(
        request,
        "list_detail.html",
        {
            "user": user,
            "list": todo_list,
            "open_count": _open_item_count(db, todo_list.id),
        },
    )
