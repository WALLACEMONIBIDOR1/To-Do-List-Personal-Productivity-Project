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
MAX_ITEM_TEXT = 280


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


def _get_owned_list(db: Session, user_id: int, list_id: int) -> TodoList:
    todo_list = db.scalar(
        select(TodoList).where(TodoList.id == list_id, TodoList.user_id == user_id)
    )
    if todo_list is None:
        raise HTTPException(status_code=404, detail="List not found.")
    return todo_list


def _get_owned_item(
    db: Session, user_id: int, list_id: int, item_id: int
) -> TodoItem:
    """Return an item only if it is in this list and this list is the user's."""
    item = db.scalar(
        select(TodoItem)
        .join(TodoList, TodoItem.list_id == TodoList.id)
        .where(
            TodoItem.id == item_id,
            TodoItem.list_id == list_id,
            TodoList.user_id == user_id,
        )
    )
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found.")
    return item


def _list_items(db: Session, user_id: int, list_id: int) -> list[TodoItem]:
    """Open items first, then done items, oldest first inside each group."""
    stmt = (
        select(TodoItem)
        .join(TodoList, TodoItem.list_id == TodoList.id)
        .where(TodoItem.list_id == list_id, TodoList.user_id == user_id)
        .order_by(TodoItem.is_done.asc(), TodoItem.created_at.asc(), TodoItem.id.asc())
    )
    return list(db.scalars(stmt).all())


def _clean_item_text(text: str) -> tuple[str, str | None]:
    clean = text.strip()
    if not clean:
        return "", "Item text is required."
    if len(clean) > MAX_ITEM_TEXT:
        return "", f"Item text must be {MAX_ITEM_TEXT} characters or less."
    return clean, None


def _render_detail(
    request: Request,
    user: User,
    db: Session,
    todo_list: TodoList,
    *,
    error: str | None = None,
    new_item_text: str = "",
    open_edit_id: int | None = None,
    edit_value: str | None = None,
    status_code: int = 200,
) -> Response:
    items = _list_items(db, user.id, todo_list.id)
    open_items = [item for item in items if not item.is_done]
    done_items = [item for item in items if item.is_done]
    return templates.TemplateResponse(
        request,
        "list_detail.html",
        {
            "user": user,
            "list": todo_list,
            "open_items": open_items,
            "done_items": done_items,
            "open_count": len(open_items),
            "total_count": len(items),
            "error": error,
            "new_item_text": new_item_text,
            "open_edit_id": open_edit_id,
            "edit_value": edit_value,
        },
        status_code=status_code,
    )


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
    return _render_detail(request, user, db, todo_list)


@router.post("/lists/{list_id}/items")
def create_item(
    list_id: int,
    request: Request,
    text: str = Form(""),
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
) -> Response:
    todo_list = _get_owned_list(db, user.id, list_id)
    clean, error = _clean_item_text(text)
    if error:
        return _render_detail(
            request, user, db, todo_list,
            error=error, new_item_text=text, status_code=400,
        )
    db.add(TodoItem(list_id=todo_list.id, text=clean, is_done=False))
    db.commit()
    return RedirectResponse(f"/lists/{todo_list.id}", status_code=303)


@router.post("/lists/{list_id}/items/{item_id}/edit")
def edit_item(
    list_id: int,
    item_id: int,
    request: Request,
    text: str = Form(""),
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
) -> Response:
    todo_list = _get_owned_list(db, user.id, list_id)
    item = _get_owned_item(db, user.id, list_id, item_id)
    clean, error = _clean_item_text(text)
    if error:
        return _render_detail(
            request, user, db, todo_list,
            error=error, open_edit_id=item_id, edit_value=text, status_code=400,
        )
    item.text = clean
    db.commit()
    return RedirectResponse(f"/lists/{todo_list.id}", status_code=303)


@router.post("/lists/{list_id}/items/{item_id}/toggle")
def toggle_item(
    list_id: int,
    item_id: int,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
) -> Response:
    todo_list = _get_owned_list(db, user.id, list_id)
    item = _get_owned_item(db, user.id, list_id, item_id)
    item.is_done = not item.is_done
    db.commit()
    return RedirectResponse(f"/lists/{todo_list.id}", status_code=303)


@router.post("/lists/{list_id}/items/{item_id}/delete")
def delete_item(
    list_id: int,
    item_id: int,
    user: User = Depends(require_user),
    db: Session = Depends(get_db),
) -> Response:
    todo_list = _get_owned_list(db, user.id, list_id)
    item = _get_owned_item(db, user.id, list_id, item_id)
    db.delete(item)
    db.commit()
    return RedirectResponse(f"/lists/{todo_list.id}", status_code=303)
