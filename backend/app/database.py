import logging
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from pathlib import Path
from dotenv import load_dotenv
import os

logger = logging.getLogger(__name__)

# Load .env file from backend directory
backend_dir = Path(__file__).parent.parent
env_file = backend_dir / ".env"
if env_file.exists():
    load_dotenv(env_file)
    logger.info(f"Loaded .env file from {env_file}")
else:
    logger.warning(f".env file not found at {env_file}")

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://postgres@localhost:5432/postgres")
logger.info(f"Database URL: {DATABASE_URL.replace('://', '://***@') if '@' in DATABASE_URL else DATABASE_URL}")

try:
    engine = create_async_engine(DATABASE_URL, echo=True)
    logger.info("Database engine created successfully")
except Exception as e:
    logger.error(f"Failed to create database engine: {e}")
    raise

async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
logger.info("Async session maker created successfully")


class Base(DeclarativeBase):
    pass


async def get_db():
    logger.debug("Creating database session")
    try:
        async with async_session() as session:
            logger.debug("Database session created")
            yield session
            logger.debug("Database session closed")
    except Exception as e:
        logger.error(f"Error in get_db: {e}")
        raise