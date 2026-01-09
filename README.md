# Full-Stack App: FastAPI + React + PostgreSQL

This is a full-stack application with a FastAPI backend, React frontend, and PostgreSQL database.

## Project Structure

```
agentic-qa/
├── sample-app/             # Full-stack application
│   ├── backend/
│   │   ├── app/
│   │   │   ├── main.py         # FastAPI application with routes
│   │   │   ├── models.py       # SQLAlchemy models
│   │   │   ├── database.py     # Database connection
│   │   │   └── schemas.py      # Pydantic schemas
│   │   ├── alembic/            # Database migrations
│   │   ├── pyproject.toml      # Python project config
│   │   └── requirements.txt    # Python dependencies (uv)
│   └── frontend/               # React + Vite application
│       ├── src/
│       │   ├── App.tsx         # Main React component
│       │   ├── App.css         # Styles
│       │   └── main.tsx        # Application entry point
│       └── package.json        # Node dependencies
├── mapper/                 # Agentic QA discovery system
│   ├── discovery_mapper.py     # Main mapping script
│   ├── test_mapper.py          # Setup verification
│   ├── requirements.txt        # Dependencies
│   ├── pyproject.toml          # Project config
│   └── README.md              # Setup guide
├── pyproject.toml         # Root project config
├── run_mapper.py          # Convenience script
└── implementation-plan-*.md  # Documentation
```

## Setup Instructions

### Prerequisites

- Python 3.8+
- uv (Python package manager)
- Node.js 16+
- PostgreSQL database

### Backend Setup

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install Python dependencies with uv:
   ```bash
   uv sync
   ```
   
   This reads from `pyproject.toml` and creates/updates the virtual environment with all dependencies.

3. Set up environment variables:
   Create a `.env` file in the backend directory. For local PostgreSQL without password:
   ```
   DATABASE_URL=postgresql+asyncpg://postgres@localhost:5432/postgres
   ```

   If you have a password set up, use:
   ```
   DATABASE_URL=postgresql+asyncpg://postgres:your_password@localhost:5432/postgres
   ```

4. Start the FastAPI server:
   ```bash
   uv run uvicorn app.main:app --reload
   ```
   
   **Note:** Database migrations run automatically on startup. You'll see a success message when migrations complete. If you need to run them manually:
   ```bash
   uv run alembic upgrade head
   ```

The backend will be available at `http://localhost:8000`

**What happens on startup:**
- Database migrations are automatically applied
- You'll see `✅ Database migrations completed successfully` in the console
- If migrations fail, the app will still start with a warning (you can run them manually)

### Frontend Setup

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install Node dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm run dev
   ```

The frontend will be available at `http://localhost:5173`

## API Endpoints

- `GET /items` - Get all items
- `POST /items` - Create a new item

## Features

- ✅ FastAPI backend with async SQLAlchemy
- ✅ PostgreSQL database with Alembic migrations (asyncpg)
- ✅ Automatic database migrations on app startup
- ✅ uv for fast Python dependency management
- ✅ React frontend with TypeScript
- ✅ CORS enabled for frontend-backend communication
- ✅ Responsive UI with dark mode support
- ✅ Form validation and error handling