import os
import logging
import traceback
from contextlib import asynccontextmanager
from pathlib import Path
from dotenv import load_dotenv
from fastapi import FastAPI, Depends, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import text
import time
from alembic.config import Config
from alembic import command
from . import models, schemas, database

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def run_migrations():
    """Run database migrations on startup."""
    logger.info("Starting database migrations...")
    try:
        # Load .env file from backend directory
        backend_dir = Path(__file__).parent.parent
        env_file = backend_dir / ".env"
        if env_file.exists():
            load_dotenv(env_file)
            logger.info(f"Loaded .env file from {env_file}")
        else:
            logger.warning(f".env file not found at {env_file}")
        
        alembic_cfg = Config("alembic.ini")
        # Set database URL from environment if available
        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            error_msg = "DATABASE_URL not found in environment. Make sure .env file exists."
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.info(f"Database URL found: {database_url.replace('://', '://***@') if '@' in database_url else database_url}")
        
        # Convert asyncpg URL to psycopg2 for Alembic (migrations run synchronously)
        if database_url.startswith("postgresql+asyncpg://"):
            database_url = database_url.replace("postgresql+asyncpg://", "postgresql://")
            logger.info("Converted asyncpg URL to psycopg2 for migrations")
        
        alembic_cfg.set_main_option("sqlalchemy.url", database_url)
        logger.info("Running Alembic upgrade to head...")
        command.upgrade(alembic_cfg, "head")
        logger.info("✅ Database migrations completed successfully")
    except Exception as e:
        logger.error(f"⚠️  Warning: Could not run migrations: {type(e).__name__}: {e}")
        logger.error(traceback.format_exc())
        logger.warning("   You may need to run 'alembic upgrade head' manually")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Run migrations
    run_migrations()
    yield
    # Shutdown: cleanup if needed
    pass


app = FastAPI(lifespan=lifespan)


# Request logging middleware
class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        logger.info(f"→ {request.method} {request.url.path}")
        try:
            response = await call_next(request)
            process_time = time.time() - start_time
            logger.info(f"← {request.method} {request.url.path} - {response.status_code} ({process_time:.3f}s)")
            return response
        except Exception as e:
            process_time = time.time() - start_time
            logger.error(f"✗ {request.method} {request.url.path} - ERROR ({process_time:.3f}s): {e}")
            raise


app.add_middleware(LoggingMiddleware)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],  # Vite's default port
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {type(exc).__name__}: {exc}")
    logger.error(f"Request URL: {request.url}")
    logger.error(f"Request method: {request.method}")
    logger.error("Full traceback:")
    logger.error(traceback.format_exc())
    return JSONResponse(
        status_code=500,
        content={
            "detail": str(exc),
            "type": type(exc).__name__,
            "message": "Internal server error. Check server logs for details."
        }
    )


@app.get("/health")
async def health_check(db: AsyncSession = Depends(database.get_db)):
    """Health check endpoint to verify database connection."""
    try:
        logger.info("Health check requested")
        # Test database connection
        result = await db.execute(text("SELECT 1"))
        result.scalar()
        logger.info("Database connection successful")
        
        # Check if items table exists
        result = await db.execute(text("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_name = 'items'
            )
        """))
        table_exists = result.scalar()
        logger.info(f"Items table exists: {table_exists}")
        
        return {
            "status": "healthy",
            "database": "connected",
            "items_table_exists": table_exists
        }
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        logger.error(traceback.format_exc())
        return JSONResponse(
            status_code=503,
            content={
                "status": "unhealthy",
                "database": "disconnected",
                "error": str(e),
                "type": type(e).__name__
            }
        )


@app.get("/items", response_model=list[schemas.Item])
async def read_items(db: AsyncSession = Depends(database.get_db)):
    try:
        logger.info("Fetching all items")
        result = await db.execute(select(models.Item))
        items = result.scalars().all()
        logger.info(f"Successfully fetched {len(items)} items")
        return items
    except Exception as e:
        logger.error(f"Error fetching items: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Failed to fetch items: {str(e)}")


@app.post("/items", response_model=schemas.Item)
async def create_item(item: schemas.ItemCreate, db: AsyncSession = Depends(database.get_db)):
    logger.info(f"Creating new item: name='{item.name}', description='{item.description}'")
    try:
        logger.info("Creating Item model instance")
        db_item = models.Item(name=item.name, description=item.description, tag=item.tag)
        logger.info("Adding item to session")
        db.add(db_item)
        logger.info("Committing transaction")
        await db.commit()
        logger.info("Refreshing item from database")
        await db.refresh(db_item)
        logger.info(f"Successfully created item with id={db_item.id}")
        return db_item
    except Exception as e:
        logger.error(f"Error creating item: {type(e).__name__}: {e}")
        logger.error("Full traceback:")
        logger.error(traceback.format_exc())
        try:
            await db.rollback()
            logger.info("Transaction rolled back")
        except Exception as rollback_error:
            logger.error(f"Error during rollback: {rollback_error}")
        raise HTTPException(status_code=500, detail=f"Failed to create item: {str(e)}")