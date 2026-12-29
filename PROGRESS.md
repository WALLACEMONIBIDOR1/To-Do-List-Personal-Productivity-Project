# PROGRESS — To-Do List Web App

**Working mode:** Incremental slices via Freebuff + VS Code terminal.  
**Rule:** Do not start a new slice until the current slice is verified locally and committed.  
**Priority:** Core requirements first, live deployment early, stretch goals only after all required features work on the live URL.

---

## Slice Overview

| Slice | Goal | Status |
| :--- | :--- | :--- |
| **Slice 1** | Repo scaffold, FastAPI app, DB models, config, `/health` | `[x] Done` |
| **Slice 2** | Auth (signup, login, logout, persistent cookie session, guards, error messages) | `[x] Done` |
| **Slice 3** | Lists CRUD (create, rename, delete w/ confirmation, strict user scoping) | `[x] Done` |
| **Slice 4** | Items CRUD (add, edit, toggle done/open, delete, open-item counter, distinct done style) | `[x] Done` |
| **Slice 5** | UI polish, responsiveness (phone + desktop), security audit & cross-user access test | `[x] Done` |
| **Slice 6** | Seed script, production config, live HTTPS deploy, full live smoke test & submission | `[~] Local prep done; deploy pending` |
| **Slice 7** | *(Optional)* Stretch goals (only after Slice 6 is verified live) | `[ ] Deferred` |

---

## Detailed Checklist

### Slice 1 — Scaffold & Database Foundation
- [x] Folder structure: `app/` (`__init__.py`, `main.py`, `config.py`, `db.py`, `models.py`, `routes/__init__.py`, `templates/base.html`), `requirements.txt`, `.env.example`, `.gitignore` (`auth.py` and `static/` arrive in Slice 2 / UI slices)
- [x] `.gitignore` excludes `.env`, `*.db`, `__pycache__/`, `.venv/`
- [x] SQLAlchemy models: `User`, `TodoList`, `TodoItem` with foreign keys and cascade deletes
- [x] `GET /health` returns `200 OK`
- [x] Verified locally with `uvicorn app.main:app --reload`

### Slice 2 — Authentication & Session Security
- [x] Password hashing with `bcrypt` (never store plaintext)
- [x] Signed session cookie (`HttpOnly`, `SameSite=Lax`, `Secure` when `ENV=production`)
- [x] `GET/POST /signup`: validates non-empty fields, rejects duplicate email/username with clear error
- [x] `GET/POST /login`: validates non-empty fields, rejects wrong credentials with clear error
- [x] `POST /logout`: clears session cookie and redirects to `/login`
- [x] Session persists across page refreshes until logout or expiry
- [x] Signed-out visitors cannot access `/` or any list/item endpoints (redirected to `/login` for pages, `401` for HTMX/API)

### Slice 3 — Lists CRUD (Server-Side & Scoped)
- [x] Dashboard `/` displays only the logged-in user's lists with each list's open-item count
- [x] Create a new list with a non-empty name
- [x] Rename an existing list
- [x] Delete a list with an explicit confirmation step
- [x] Ownership check on every list query (`TodoList.user_id == current_user.id`); return `404`/`403` on unauthorized ID tampering

### Slice 4 — Items CRUD
- [x] List detail view `/lists/{list_id}` (verifies ownership)
- [x] Add an item (rejects empty text)
- [x] Edit an item's text
- [x] Toggle item done / not done (done items visibly distinct: struck through and/or grouped at bottom)
- [x] Delete an item
- [x] Open-item count updates accurately on both list detail and dashboard

### Slice 5 — Security Audit, Responsiveness & Cross-Device Check
- [x] Test with two separate users (`userA` and `userB`): verify `userA` cannot read, edit, or delete `userB`'s lists or items by manipulating URLs or form payloads
- [x] Confirm data persists in server DB (log in from a second browser/incognito window and see identical lists/items)
- [x] Test layout at mobile viewport (`375px`) and desktop viewport (`1280px+`) — checked by markup/CSS review only, not in a real browser
- [x] Verify first-time UX clarity (sign up → create list → add item → tick off item with zero instructions) — checked by copy/flow review, not clicked through in a browser
- [x] Verify no secrets, tokens, or `.env` files are tracked in git

### Slice 6 — Production Deployment & Final Deliverables
- [x] Add `app/seed.py` (idempotent) to create demo account with 1+ list and a mix of open and done items
- [x] Add production start command / `Procfile` or `render.yaml`
- [x] Local prep: normalize `postgres://` URLs in `app/db.py`, add `psycopg2-binary` to `requirements.txt`, add `render.yaml` and `Procfile`, update `.env.example` with `DEMO_*` values
- [ ] Set live `DEMO_PASSWORD` and update the README test account password
- [ ] Deploy to public HTTPS URL (`ENV=production`, strong `SECRET_KEY`, managed Postgres if free-tier ephemeral disk)
- [ ] Smoke-test every required feature directly on the **live URL** (a feature broken on live counts as missing)
- [ ] Update `README.md` with live URL, repo link, demo account credentials, and known issues
- [ ] Final submission check:
  - [ ] Live HTTPS URL
  - [ ] Repository link (accessible to judges)
  - [ ] Complete `README.md`
  - [ ] Test account credentials (with mixed done/open items)
  - [ ] *(Optional)* Demo video (≤ 3 minutes)

### Slice 7 — Optional Stretch Goals (Only After Core App Is Live)
- [ ] Filter items by All / Open / Done + "Clear completed" button
- [ ] Due dates on items with overdue highlighting
- [ ] Drag-and-drop item reordering
- [ ] Automated CI tests on push
- [ ] Full keyboard accessibility & ARIA labels
- [ ] Dark mode

---

## Session Log
- **2026-12-29:** Initialized `README.md` and `PROGRESS.md`. Ready for Slice 1.
- **2026-12-29:** Slice 1 done. Created app scaffold, config, DB layer (SQLite `check_same_thread=False` only for `sqlite` URLs, plus `PRAGMA foreign_keys=ON`), models (`User`, `TodoList`, `TodoItem` with cascade deletes), `GET /health`, base template, `.gitignore`, `.env.example`, pinned `requirements.txt`. Verified: imports OK, `GET /health` → `200 {"status":"ok"}`, tables `users`, `todo_lists`, `todo_items` created on startup. Ready for Slice 2.
- **2026-12-29:** Slice 2 done. Added `app/auth.py` (bcrypt hash/verify, `URLSafeTimedSerializer` session cookie with `HttpOnly` + `SameSite=Lax` + `Secure` only in production, `get_current_user_optional`, `require_user`), `app/routes/auth.py` (`/signup`, `/login`, `/logout`), `app/templating.py`, and templates `signup.html`, `login.html`, `dashboard.html`. `GET /` is protected and shows the dashboard placeholder. No new packages needed. Verified against a live uvicorn on a temporary DB: all 36 curl checks passed (redirect when signed out, 401 for HTMX/JSON, empty-field errors, duplicate email/username rejected with fields kept, login by email or username, generic invalid-credentials message, bcrypt hash in DB, HttpOnly cookie, persistence across requests, logout clears cookie, tampered/stale cookies treated as signed out). Temp DB and files removed. Templates were not checked in a browser.
- **2026-12-29:** Slice 3 done. Added `app/routes/lists.py` (registered in `app/main.py`, dashboard `/` moved there): `GET /`, `POST /lists`, `POST /lists/{id}/rename`, `POST /lists/{id}/delete`, `GET /lists/{id}`. All routes use `require_user`. All list queries filter by `TodoList.user_id == user.id`; a missing list or another user's list returns `404`. Names are stripped and must be 1–120 characters; bad input re-renders the dashboard with a `role="alert"` error banner and status `400`. Dashboard shows each list's open-item count (items with `is_done == False`) via one outer-join count query, newest first. Rebuilt `dashboard.html` (new list form, empty state, open badge, clickable name, toggleable Rename form via `<details>`, Delete with `confirm(...)`, Logout) and added `list_detail.html` (name, open count, Back to lists link, Slice 4 placeholder). No new packages. Verified on a temporary DB with a live uvicorn and two users (`alice`, `bob`): 52 curl checks passed, no server errors (signed-out redirects/401, create/rename/delete, empty-name errors without saving, open-item counts, bob gets 404 on alice's list for view/rename/delete and alice's list stays intact, bob's dashboard hides alice's lists, delete cascades to items). Temp DB, cookie jars and script removed. Templates were not checked in a browser.
- **2026-12-29:** Slice 4 done. Added item routes to `app/routes/lists.py`: `POST /lists/{id}/items`, `POST /lists/{id}/items/{item_id}/edit`, `POST /lists/{id}/items/{item_id}/toggle`, `POST /lists/{id}/items/{item_id}/delete`, and rebuilt `GET /lists/{id}` to show the real list. All routes use `require_user`. Helpers `_get_owned_list` (list must belong to the user), `_get_owned_item` (item must belong to the list and the list to the user), and `_list_items` (joins `TodoList` and filters by `user_id`) make cross-user and cross-list IDs return `404`. Item text is stripped, must be 1–280 characters; bad input re-renders `list_detail.html` with status `400` and a `role="alert"` banner, and edit errors keep the edit box open with the typed text. Rewrote `list_detail.html`: header with Back link, name, open badge, total count, Logout; Add item form; empty state; open items first and done items in a separate "Done (N)" group below with line-through and muted color; round toggle button, `<details>` Edit form, Delete with `confirm('Delete this item?')`. Dashboard open count needed no change (list.html query counts open items on every request). No new packages. Verified on a temporary DB with a live uvicorn and two users (`alice`, `bob`): 82 of 84 scripted curl checks passed; the 2 reported failures were mistakes in my check script (it looked for the item Edit form and Delete confirm in the dashboard HTML instead of the detail HTML). The same checks against the detail page (immediately after) passed. No server errors. Confirmed: signed-out redirects/401 for all item endpoints, add/edit/toggle/delete, empty and too-long text on add and edit save nothing, done items move below the Done heading and get line-through, counts match on detail and dashboard, bob gets 404 on all item actions on alice's list, alice's list B ID with list A item ID returns 404, alice's items stay intact. Temp DB, cookie jars and script removed. Templates were not checked in a browser.
- **2026-12-29:** Slice 6 local prep done (deploy + live smoke test still open). Added `app/seed.py`: reads `DEMO_EMAIL` (default `demo@example.com`), `DEMO_USERNAME` (default `demo`), and `DEMO_PASSWORD` (required when `ENV=production`, minimum 8 characters, development fallback `demo-password` with a warning). The script calls `Base.metadata.create_all` so it works on a fresh database. It creates the demo user only if the email is missing, and creates the lists "Getting Started" and "Groceries" (5 items each, mix of open and done) only if the user has no lists. `app/db.py` now converts legacy `postgres://` URLs to `postgresql://`. Added `psycopg2-binary==2.9.10` to `requirements.txt`. Added `render.yaml` (free web service + free PostgreSQL, `ENV=production`, generated `SECRET_KEY`, `DEMO_PASSWORD` set in dashboard, start command runs seed then uvicorn, health check `/health`) and `Procfile`. Updated `.env.example` with `DEMO_*` values and `README.md` with stack, local run steps, environment variables, test account, Render/Railway deploy steps, and known issues (live URL, repo link, and live demo password are still placeholders). No new app features. Verified locally with a temporary SQLite DB and live uvicorn: compileall and imports OK; first `python -m app.seed` created 1 user, 2 lists, 10 items (4 done, 6 open); second run created zero rows; login as `demo` worked; `/` showed 2 lists with open counts 3 and 3; each `/lists/{id}` showed 3 open and 5 total, with done items in the Done group; production seed without `DEMO_PASSWORD` refuses to run (exit 1); `postgres://` URL conversion unit check passed; 404/401 checks on signed-out access passed. Temp DB, cookie jar and script removed. Pages were not viewed in a real browser.
- **2026-12-29:** Slice 5 done. Security audit: no `| safe` in templates (Jinja2 auto-escapes list names, item text, usernames), no raw SQL string interpolation (only SQLAlchemy query builder plus the fixed `PRAGMA foreign_keys=ON`), no hardcoded passwords, no secrets tracked. Git repo is present: `git ls-files` has no `.env` and no `*.db`; `.env` exists on disk with a 64-character `SECRET_KEY` and is ignored. Fixes made: (1) `app/main.py` — middleware adds `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, `Referrer-Policy: same-origin` to every response and catches unexpected exceptions to show a clean 500 page (details go to the server log only); custom `StarletteHTTPException` handler shows a friendly `404` page (`app/templates/error.html`, extends `base.html`, link back to `/`) for HTML requests and JSON for others. (2) `app/config.py` — `ENV=production` now also refuses a `SECRET_KEY` shorter than 32 characters or equal to the development default. (3) Template polish: list names wrap instead of truncating (`break-words`), header wraps on small screens, username truncates, all buttons and `<summary>` controls are at least 44px tall, inputs are 44px tall and use `text-base` on phones, toggle buttons keep a 28px circle inside a 44px tap area. No new packages. Verified on temporary DBs with live uvicorn: 95 of 98 scripted checks passed, and the 3 reported failures were mistakes in my check script, confirmed correct on recheck (the `.env` regex matched `.env.example`, which is a tracked placeholder file with no secret; the aria-label escaping check used a wrong expected string — the rendered value is `Mark &quot;&#34;&gt;&lt;script&gt;alert(2)&lt;/script&gt;&quot; as done` with no attribute break-out; uvicorn without `SECRET_KEY` in production exits with code 1 and a RuntimeError, not 3). Also confirmed: headers on `/health`, `/login`, 404 and 500 pages; XSS payloads in list name, item text, and username render escaped; friendly 404 for bob on alice's list and on unknown paths; 500 page has no traceback or SQL text; garbage, wrong-secret, and missing-user cookies redirect to `/login`; two separate cookie jars for the same user see identical lists/items and each other's add/edit/toggle/delete at once; bob gets 404 on all alice list/item routes and alice's data is unchanged; all state-changing routes return 405 for GET; production mode sets the `Secure` cookie flag with `HttpOnly` and `SameSite=lax`. Temp DBs, cookie jars, logs, and script removed. Layout and touch targets were checked in the HTML markup only; I did not look at the pages in a real browser at 375px or 1280px.
