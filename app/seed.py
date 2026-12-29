"""Seed the judge demo account.

Run with:  python -m app.seed

Safe to run many times. It never duplicates the user, the lists, or the items:

- The demo user is created only if the email does not exist yet.
- Demo lists and items are created only if the user has no lists.

Environment variables:
- DEMO_EMAIL     (default: demo@example.com)
- DEMO_USERNAME  (default: demo)
- DEMO_PASSWORD  (required when ENV=production; development fallback exists)
"""

import os
import sys

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.auth import hash_password
from app.config import IS_PRODUCTION
from app.db import Base, SessionLocal, engine
from app.models import TodoItem, TodoList, User

DEFAULT_DEMO_EMAIL = "demo@example.com"
DEFAULT_DEMO_USERNAME = "demo"
DEV_DEMO_PASSWORD = "demo-password"
MIN_DEMO_PASSWORD_LENGTH = 8

# name -> [(text, is_done), ...]
DEMO_LISTS: dict[str, list[tuple[str, bool]]] = {
    "Getting Started": [
        ("Create an account and log in", True),
        ("Make your first list", True),
        ("Add an item to a list", False),
        ("Tick an item to mark it done", False),
        ("Rename or delete a list", False),
    ],
    "Groceries": [
        ("Buy bread", True),
        ("Order coffee beans", True),
        ("Buy milk", False),
        ("Buy eggs", False),
        ("Buy fruit", False),
    ],
}


def _demo_settings() -> tuple[str, str, str]:
    email = (os.getenv("DEMO_EMAIL") or DEFAULT_DEMO_EMAIL).strip().lower()
    username = (os.getenv("DEMO_USERNAME") or DEFAULT_DEMO_USERNAME).strip()
    password = (os.getenv("DEMO_PASSWORD") or "").strip()
    if not password:
        if IS_PRODUCTION:
            print(
                "ERROR: DEMO_PASSWORD must be set when ENV=production.",
                file=sys.stderr,
            )
            raise SystemExit(1)
        password = DEV_DEMO_PASSWORD
        print(
            "WARNING: DEMO_PASSWORD is not set. Using the development "
            f"fallback password ({DEV_DEMO_PASSWORD!r})."
        )
    if len(password) < MIN_DEMO_PASSWORD_LENGTH:
        print(
            "ERROR: DEMO_PASSWORD must be at least "
            f"{MIN_DEMO_PASSWORD_LENGTH} characters.",
            file=sys.stderr,
        )
        raise SystemExit(1)
    return email, username, password


def _seed_lists(db: Session, user: User) -> tuple[int, int]:
    list_count = 0
    item_count = 0
    for name, items in DEMO_LISTS.items():
        todo_list = TodoList(user_id=user.id, name=name)
        db.add(todo_list)
        db.flush()
        list_count += 1
        for text, is_done in items:
            db.add(TodoItem(list_id=todo_list.id, text=text, is_done=is_done))
            item_count += 1
    return list_count, item_count


def seed() -> None:
    email, username, password = _demo_settings()

    # Works on a fresh database (for example a new PostgreSQL instance).
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        user = db.scalar(select(User).where(User.email == email))

        if user is None:
            name_taken = db.scalar(
                select(User).where(func.lower(User.username) == username.lower())
            )
            if name_taken is not None:
                print(
                    f"ERROR: Username {username!r} is already used by another "
                    f"account ({name_taken.email}). Set DEMO_USERNAME to a "
                    "different name.",
                    file=sys.stderr,
                )
                raise SystemExit(1)
            user = User(
                email=email,
                username=username,
                password_hash=hash_password(password),
            )
            db.add(user)
            db.commit()
            db.refresh(user)
            print(f"Created demo user: {email} (username: {username})")
        else:
            print(f"Demo user already exists: {email} (username: {user.username})")

        has_lists = db.scalar(
            select(func.count(TodoList.id)).where(TodoList.user_id == user.id)
        )
        if has_lists:
            print(
                "Demo user already has lists. No lists or items added. "
                "Total lists: "
                f"{has_lists}"
            )
            return

        list_count, item_count = _seed_lists(db, user)
        db.commit()

    print(f"Created {list_count} demo lists and {item_count} demo items.")


if __name__ == "__main__":
    seed()
