# To-Do List Web App

A simple, secure, responsive multi-user to-do list web application built with
server-side persistence and user authentication.

- **Live URL:** `<https://todolist-web-3u72.onrender.com>`
- **Repository:** `<https://github.com/WALLACEMONIBIDOR1/To-Do-List-Personal-Productivity-Project>`

## What Was Built

- **Authentication:** Email/username sign-up, login, logout, persistent
  sessions across page refreshes, route protection that redirects signed-out
  users to `/login`, and clear validation errors for wrong credentials,
  duplicate accounts, and empty fields.
- **Lists:** Create, rename, and delete (with a confirmation step) personal
  lists. Each list shows its open-item count. Users only see their own lists.
- **Items:** Add, edit, toggle done/not done, and delete items. Done items
  move to a separate "Done" group with line-through text. Open counts update
  on the list page and the dashboard.
- **Security & Data Integrity:** Server-side database storage (same data in
  any browser or device), ownership checks on every query, hashed passwords
  (`bcrypt`), signed `HttpOnly` session cookies (`SameSite=Lax`, `Secure` in
  production), security headers, friendly 404/500 pages, and environment-based
  secrets. No `.env` file or database file is tracked in git.
- **Responsive UI:** Mobile- and desktop-friendly layout with touch targets of
  at least 44px. Pages are rendered on the server with Jinja2, styled with
  Tailwind CSS and HTMX from a CDN.

## Stack & Hosting

- **Backend:** Python 3.13, FastAPI, SQLAlchemy, `bcrypt`, `itsdangerous`
- **Frontend:** Jinja2 templates, HTMX, Tailwind CSS (CDN, no build step)
- **Database:** SQLite for local development, PostgreSQL for production
  (`psycopg2-binary` driver)
- **Hosting:** Render (Blueprint with `render.yaml`) or Railway
  (`Procfile`), with automatic HTTPS

## Run Locally

1. **Clone the repository**
   ```bash
   git clone https://github.com/WALLACEMONIBIDOR1/To-Do-List-Personal-Productivity-Project.git
   cd To-Do-List-Personal-Productivity-Project
   ```

2. **Create a virtual environment and install packages**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. **Create the local `.env` file**
   ```bash
   cp .env.example .env
   python -c "import secrets; print(secrets.token_urlsafe(48))"
   ```
   Put the generated value in `SECRET_KEY` in `.env`. Keep `ENV=development`
   and the default SQLite `DATABASE_URL`.

4. **Create the demo account**
   ```bash
   python -m app.seed
   ```
   This creates `demo@example.com` (username `demo`) with two lists:
   "Getting Started" and "Groceries", both with open and done items. It uses
   `DEMO_PASSWORD` from `.env` (or the development fallback `demo-password`
   when `DEMO_PASSWORD` is not set). It is safe to run again: a second run
   adds no duplicates.



5. **Start the app**
   ```bash
   uvicorn app.main:app --reload
   ```
   Open `http://127.0.0.1:8000` in a browser. Health check:
   `http://127.0.0.1:8000/health`.

## Environment Variables

| Name | Purpose | Notes |
| :--- | :--- | :--- |
| `ENV` | `development` or `production` | `production` enables `Secure` cookies and requires a strong `SECRET_KEY`. |
| `SECRET_KEY` | Signs the session cookie | At least 32 characters. Import fails in production if weak or missing. |
| `DATABASE_URL` | Database connection | `sqlite:///./todo.db` locally; `postgresql://...` in production. Legacy `postgres://` URLs are converted automatically. |
| `DEMO_EMAIL` | Demo account email | Default `demo@example.com`. |
| `DEMO_USERNAME` | Demo account username | Default `demo`. |
| `DEMO_PASSWORD` | Demo account password | Required when `ENV=production`. At least 8 characters. |

## Test Account (For Judges)

- **Email:** `demo@example.com`
- **Username:** `demo`
- **Password:** `<>123456789101`
- *Pre-populated with two lists ("Getting Started" and "Groceries"), each containing 3 open and 2 completed items.*

## Deploy on Render (Blueprint)

1. Push this repository to GitHub.
2. In Render, choose **New > Blueprint** and select the repository.
   `render.yaml` creates a free web service and a free PostgreSQL database.
3. Set `DEMO_PASSWORD` for the web service in the Render dashboard (it is
   marked `sync: false` in the Blueprint). Use a strong password and put the
   same value in the README test account section.
4. Deploy. Render sets `ENV=production`, generates a strong `SECRET_KEY`, and
   connects `DATABASE_URL` to the managed PostgreSQL database.
5. The start command runs `python -m app.seed` (creates tables and the demo
   account, safe to run every time) and then starts `uvicorn`.
6. Open the live HTTPS URL, check `/health`, and log in with the demo account.

Manual setup (without Blueprint) uses the same values:
- Build command: `pip install -r requirements.txt`
- Start command: `python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port $PORT`
- Health check path: `/health`

## Deploy on Railway

1. Push this repository to GitHub and create a new Railway project from it.
2. Add a PostgreSQL database. Set `DATABASE_URL` on the web service to the
   database connection string.
3. Set `ENV=production`, `SECRET_KEY` (long random value), `DEMO_EMAIL`,
   `DEMO_USERNAME`, and `DEMO_PASSWORD`.
4. Railway uses `Procfile`:
   `web: python -m app.seed && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}`
5. Open the live HTTPS URL, check `/health`, and log in with the demo account.

## Known Issues

- **Free-tier cold start (Render):** the free web service sleeps after about
  15 minutes without traffic. The first request after that can take 30–60
  seconds.
- **Free-tier PostgreSQL (Render):** the free database has a limited lifetime
  and storage size. If it expires, create a new one and set `DATABASE_URL`,
  then run `python -m app.seed` again.
- The demo password is stored as an environment variable, not in the code.
  The password shown in this README is only for the deployed demo account.
- The page load uses Tailwind CSS and HTMX from a CDN. The layout needs
  network access to that CDN.
- There are no automated browser tests. Features were checked with a live
  server and HTTP requests, not with clicks in a real browser.

- **Cold start:** Hosted on Render's free tier, so the app may take ~30–50 seconds to respond after a period of inactivity.
