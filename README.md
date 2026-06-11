# Banking System

A modern, async-first Python banking application built with FastAPI and Gradio.

## Tech Stack
- **Backend**: FastAPI, Pydantic (v2), SQLAlchemy (Async), asyncpg, Alembic
- **Frontend**: Gradio
- **Database/Cache**: PostgreSQL, Redis
- **Tooling**: Poetry, Pytest, Ruff, Docker

---

## 🛠 Developer Setup Guide

To develop, run tests, and get auto-completion in your code editor, you need to set up your local environment.

### Prerequisites
1. **Python 3.13** installed on your machine.
2. **Poetry** installed (`pip install poetry`).
3. **Docker Desktop** installed (to run the databases).

### 1. Start the Databases (Docker)
We use Docker to spin up PostgreSQL and Redis without polluting your local machine.
```bash
# From the root directory, start only the databases in the background:
docker compose up -d postgres_db redis_cache
```

### 2. Set Up Environment Variables
Copy the sample environment file to create your local `.env`.
```bash
cp .env.sample .env
```
**Important:** Open `.env` and change the database hosts so your local code connects to the exposed Docker ports:
```env
POSTGRES_HOST=localhost
REDIS_HOST=localhost
```

### 3. Setup the Backend
Initialize the virtual environment and install all dependencies (including dev tools like Pytest and Ruff).
```bash
cd backend
poetry install
```

### 4. Setup the Frontend
Do the same for the frontend environment.
```bash
cd frontend
poetry install
```

---

## 🚀 Running the App Locally

Open two separate terminal tabs to run both services.

**Terminal 1 (Backend):**
```bash
cd backend
poetry run uvicorn app.main:app --reload --port 3001
```

**Terminal 2 (Frontend):**
```bash
cd frontend
poetry run python app.py
```
*The frontend UI will now be accessible at `http://localhost:3000`.*

---

## 🧪 Testing & Code Quality

You must run these commands from inside the `backend/` or `frontend/` directory where the `pyproject.toml` is located.

**Run Unit Tests:**
```bash
poetry run pytest
```

**Check for Bugs & Style Issues (Linting):**
```bash
poetry run ruff check .
```

**Auto-Format Code:**
```bash
poetry run ruff format .
```

---

## 🐳 Full Production Run (Docker Only)
If you just want to run the entire stack (Frontend, Backend, Nginx, Redis, Postgres) in completely isolated containers without installing Python locally:
```bash
docker compose up --build
```
*(Note: If you do this, ensure `POSTGRES_HOST` and `REDIS_HOST` in your `.env` are set back to their Docker service names: `postgres_db` and `redis_cache`)*
