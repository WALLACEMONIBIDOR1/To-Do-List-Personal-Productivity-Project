# To-Do List Web App

A simple, secure, responsive multi-user to-do list web application built with server-side persistence and user authentication.

- **Live URL:** `<PASTE_LIVE_HTTPS_URL>`
- **Repository:** `<PASTE_REPO_URL>`
- **Demo Video (Optional):** `<PASTE_VIDEO_URL_OR_REMOVE>`

## What Was Built

- **Authentication:** Email/username sign-up, login, logout, persistent sessions across page refreshes, route protection redirecting signed-out users to `/login`, and clear validation errors for wrong credentials, duplicate accounts, and empty fields.
- **Lists:** Create, rename, and delete (with confirmation step) personal lists; users only ever see their own lists.
- **Items:** Add, edit, toggle done/not done (with distinct visual styling), and delete items; live count of open items per list.
- **Security & Data Integrity:** Server-side database storage (syncs across browsers/devices), strict per-user ownership checks on every query and route, hashed passwords (never plaintext), environment-based secrets, and HTTPS in production.
- **Responsive UI:** Mobile- and desktop-friendly layout.

## Test Account (For Judges)

- **Email:** `demo@example.com`
- **Password:** `<SET_STRONG_DEMO_PASSWORD>`
- *Pre-populated with at least one list containing a mix of open and completed items.*

## Stack & Hosting

- **Backend:** Python 3.11+, FastAPI, SQLAlchemy, Passlib (`bcrypt`), `itsdangerous` signed `HttpOnly` cookies
- **Frontend:** Jinja2 templates, HTMX, Tailwind CSS (responsive, no heavy build step)
- **Database:** SQLite (local development) / PostgreSQL (production)
- **Hosting:** Render (or Railway / Fly.io) with automatic HTTPS

## Run Locally

1. **Clone the repository**
   ```bash
   git clone <PASTE_REPO_URL>
   cd <REPO_FOLDER>
