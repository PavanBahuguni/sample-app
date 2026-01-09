This implementation plan is designed to be executed using **Cursor** (with Grok or any high-tier model). It uses a modern "Full-Stack Lite" stack: **Vite (React/TS)**, **FastAPI (Python)**, **Alembic** for migrations, and **PostgreSQL**.

---

## 🏗️ 1. Project Structure

Create a root folder and set up this skeleton.

```text
/my-fullstack-app
├── backend/
│   ├── alembic/            # Migration scripts
│   ├── app/
│   │   ├── main.py         # Entry point & CORS
│   │   ├── models.py       # SQLAlchemy Models
│   │   ├── database.py     # Connection setup
│   │   └── schemas.py      # Pydantic models
│   ├── alembic.ini         # Migration config
│   └── requirements.txt
└── frontend/               # Vite React project

```

---

## 🚀 2. Backend Setup (FastAPI & Postgres)

### Step 2.1: Dependencies

In `/backend/requirements.txt`:

```text
fastapi
uvicorn
sqlalchemy
psycopg2-binary
alembic
pydantic
pydantic-settings
python-dotenv

```

### Step 2.2: The Implementation Plan for Cursor

Paste this into Cursor's Composer (`Ctrl + I`) or Chat:

> "Help me set up a FastAPI backend in `/backend`.
> 1. Create `database.py` with SQLAlchemy async engine for Postgres.
> 2. Create `models.py` with a simple `Item` table (id, name, description).
> 3. Create `schemas.py` for Pydantic validation.
> 4. In `main.py`, create a GET `/items` route that fetches all records and a POST `/items` route to add new ones.
> 5. **Crucial:** Add CORS middleware to allow requests from `http://localhost:5173` (Vite)."
> 
> 

---

## 🔄 3. Database Migrations (Alembic)

This is the "DB Version Control" you requested.

### Step 3.1: Initialize

In your terminal (inside `/backend`):

```bash
pip install -r requirements.txt
alembic init alembic

```

### Step 3.2: Configure for Autogenerate

Cursor can handle the "plumbing" of `env.py`. Open `/backend/alembic/env.py` and ask Cursor:

> "Update this Alembic `env.py` file to:
> 1. Import my `Base` from `app.models`.
> 2. Set `target_metadata = Base.metadata`.
> 3. Read the database URL from an environment variable."
> 
> 

### Step 3.3: Run Migration

```bash
# Generate the first migration script
alembic revision --autogenerate -m "create items table"

# Apply it to the DB
alembic upgrade head

```

---

## 🎨 4. Frontend Setup (React + Vite)

### Step 4.1: Scaffolding

In the root directory:

```bash
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
npm install axios

```

### Step 4.2: Implementation Plan for Cursor

Open the `/frontend` folder in Cursor and prompt:

> "In `App.tsx`, I want to display a list of items fetched from `http://localhost:8000/items`.
> 1. Use `useEffect` and `axios` for fetching.
> 2. Display the data in a clean HTML table or list.
> 3. Add a simple form at the top with an input and 'Add' button to POST a new item to the backend.
> 4. Add basic CSS for layout."
> 
> 

---

## 🛠️ 5. Detailed Execution Checklist for Cursor

| Step | Action | Why? |
| --- | --- | --- |
| **Connection String** | Ensure `DATABASE_URL` is `postgresql://user:pass@localhost:5432/dbname`. | Standard Postgres format. |
| **CORS** | Check `app.add_middleware(CORSMiddleware, ...)` in `main.py`. | Prevents browser "Blocked by CORS" errors. |
| **Migrations** | Check the `/backend/alembic/versions` folder. | Verifies the migration file was actually created. |
| **Frontend Proxy** | (Optional) Add `server.proxy` in `vite.config.ts`. | Avoids hardcoding `http://localhost:8000` in every Axios call. |

---

## 💡 The "Grok/Cursor" Secret Sauce

When using the model in Cursor, if it gives you an error about a missing module (like `psycopg2`), simply **highlight the error** and click "Fix with AI." Grok is excellent at identifying that you missed a library in your virtual environment.

### Would you like me to generate the **exact SQL schema** or the **Docker Compose file** so you can spin up the Postgres DB with a single command?