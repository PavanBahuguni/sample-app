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
from sqlalchemy.orm import selectinload
import time
from alembic.config import Config
from alembic import command
from . import models, schemas, database
from .models import OrderStatus

# Configure logging with better formatting
# Force reconfiguration to override Alembic's logging config
root_logger = logging.getLogger()
if root_logger.handlers:
    root_logger.handlers.clear()

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s | %(levelname)-8s | %(message)s',
    datefmt='%H:%M:%S',
    force=True  # Override any existing configuration
)
logger = logging.getLogger(__name__)

# Reduce SQLAlchemy engine logging verbosity
logging.getLogger('sqlalchemy.engine').setLevel(logging.WARNING)
logging.getLogger('sqlalchemy.pool').setLevel(logging.WARNING)
logging.getLogger('sqlalchemy.dialects').setLevel(logging.WARNING)

# Reduce Alembic logging verbosity
logging.getLogger('alembic').setLevel(logging.WARNING)

# Ensure our app logger is at INFO level
logging.getLogger('app').setLevel(logging.INFO)
logging.getLogger('app.main').setLevel(logging.INFO)
logging.getLogger('app.database').setLevel(logging.INFO)


def run_migrations():
    """Run database migrations on startup."""
    logger.info("🔄 Starting database migrations...")
    try:
        # Load .env file from backend directory
        backend_dir = Path(__file__).parent.parent
        env_file = backend_dir / ".env"
        if env_file.exists():
            load_dotenv(env_file)
            logger.debug(f"Loaded .env file from {env_file}")
        else:
            logger.warning(f".env file not found at {env_file}")
        
        alembic_cfg = Config("alembic.ini")
        # Set database URL from environment if available
        database_url = os.getenv("DATABASE_URL")
        if not database_url:
            error_msg = "DATABASE_URL not found in environment. Make sure .env file exists."
            logger.error(error_msg)
            raise ValueError(error_msg)
        
        logger.debug(f"Database URL found: {database_url.replace('://', '://***@') if '@' in database_url else database_url}")
        
        # Convert asyncpg URL to psycopg2 for Alembic (migrations run synchronously)
        if database_url.startswith("postgresql+asyncpg://"):
            database_url = database_url.replace("postgresql+asyncpg://", "postgresql://")
            logger.debug("Converted asyncpg URL to psycopg2 for migrations")
        
        alembic_cfg.set_main_option("sqlalchemy.url", database_url)
        logger.debug("Running Alembic upgrade to head...")
        
        # Temporarily reduce Alembic logging during migrations
        alembic_logger = logging.getLogger('alembic')
        old_level = alembic_logger.level
        alembic_logger.setLevel(logging.WARNING)
        
        try:
            command.upgrade(alembic_cfg, "head")
            logger.info("✅ Database migrations completed successfully")
        finally:
            alembic_logger.setLevel(old_level)
            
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


app = FastAPI(lifespan=lifespan, title="Order Management API")


# Request logging middleware
class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        start_time = time.time()
        
        # Log incoming request with query params if present
        query_string = f"?{request.url.query}" if request.url.query else ""
        logger.info(f"📥 {request.method} {request.url.path}{query_string}")
        
        try:
            response = await call_next(request)
            process_time = time.time() - start_time
            
            # Log response
            status_emoji = "✅" if 200 <= response.status_code < 300 else "⚠️" if 300 <= response.status_code < 400 else "❌"
            logger.info(f"{status_emoji} {request.method} {request.url.path} → {response.status_code} ({process_time:.3f}s)")
            
            return response
        except Exception as e:
            process_time = time.time() - start_time
            logger.error(f"❌ {request.method} {request.url.path} → ERROR ({process_time:.3f}s): {type(e).__name__}: {e}")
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
        
        # Check if products table exists
        result = await db.execute(text("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'order_management' AND table_name = 'products'
            )
        """))
        table_exists = result.scalar()
        logger.info(f"Products table exists: {table_exists}")
        
        return {
            "status": "healthy",
            "database": "connected",
            "order_management_schema_exists": table_exists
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


# ==================== PRODUCT ENDPOINTS ====================

@app.get("/products", response_model=list[schemas.Product])
async def get_products(db: AsyncSession = Depends(database.get_db)):
    """Get all products."""
    try:
        logger.info("📋 Fetching all products...")
        result = await db.execute(select(models.Product))
        products = result.scalars().all()
        logger.info(f"✅ Retrieved {len(products)} products")
        return products
    except Exception as e:
        logger.error(f"❌ Error fetching products: {type(e).__name__}: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Failed to fetch products: {str(e)}")


@app.get("/products/{product_id}", response_model=schemas.Product)
async def get_product(product_id: int, db: AsyncSession = Depends(database.get_db)):
    """Get a single product by ID."""
    try:
        logger.info(f"🔍 Fetching product ID={product_id}...")
        result = await db.execute(select(models.Product).where(models.Product.id == product_id))
        product = result.scalar_one_or_none()
        if not product:
            logger.warning(f"⚠️  Product {product_id} not found")
            raise HTTPException(status_code=404, detail=f"Product {product_id} not found")
        logger.info(f"✅ Product found: '{product.name}' (${product.price:.2f})")
        return product
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error fetching product: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch product: {str(e)}")


@app.post("/products", response_model=schemas.Product)
async def create_product(product: schemas.ProductCreate, db: AsyncSession = Depends(database.get_db)):
    """Create a new product."""
    try:
        logger.info(f"📦 Creating product: '{product.name}' (${product.price:.2f}, stock: {product.stock}, category: {product.category})")
        db_product = models.Product(
            name=product.name,
            description=product.description,
            price=product.price,
            stock=product.stock,
            category=product.category
        )
        db.add(db_product)
        await db.commit()
        await db.refresh(db_product)
        logger.info(f"✅ Product created successfully: ID={db_product.id}, Name='{db_product.name}'")
        return db_product
    except Exception as e:
        logger.error(f"❌ Error creating product: {type(e).__name__}: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create product: {str(e)}")


# ==================== ORDER ENDPOINTS ====================

@app.get("/orders", response_model=list[schemas.Order])
async def get_orders(db: AsyncSession = Depends(database.get_db)):
    """Get all orders."""
    try:
        logger.info("📋 Fetching all orders...")
        # Eagerly load order_items relationship to avoid MissingGreenlet error
        result = await db.execute(
            select(models.Order)
            .options(selectinload(models.Order.order_items))
            .order_by(models.Order.created_at.desc())
        )
        orders = result.scalars().all()
        logger.info(f"✅ Retrieved {len(orders)} order(s)")
        return orders
    except Exception as e:
        logger.error(f"❌ Error fetching orders: {type(e).__name__}: {e}")
        logger.error(traceback.format_exc())
        raise HTTPException(status_code=500, detail=f"Failed to fetch orders: {str(e)}")


@app.get("/orders/{order_id}", response_model=schemas.Order)
async def get_order(order_id: int, db: AsyncSession = Depends(database.get_db)):
    """Get a single order by ID."""
    try:
        logger.info(f"🔍 Fetching order ID={order_id}...")
        # Eagerly load order_items relationship
        result = await db.execute(
            select(models.Order)
            .options(selectinload(models.Order.order_items))
            .where(models.Order.id == order_id)
        )
        order = result.scalar_one_or_none()
        if not order:
            logger.warning(f"⚠️  Order {order_id} not found")
            raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
        logger.info(f"✅ Order found: ID={order.id}, Status={order.status.value}, Total=${order.total_amount:.2f}")
        return order
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error fetching order: {type(e).__name__}: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to fetch order: {str(e)}")


@app.post("/orders", response_model=schemas.Order)
async def create_order(order_data: schemas.OrderCreate, db: AsyncSession = Depends(database.get_db)):
    """Create a new order from cart items."""
    try:
        logger.info(f"🛒 Creating order with {len(order_data.items)} item(s)...")
        
        # Calculate total and validate products
        total_amount = 0.0
        order_items_data = []
        
        for item in order_data.items:
            logger.debug(f"   Processing item: Product ID={item.product_id}, Qty={item.quantity}, Price=${item.price:.2f}")
            
            # Get product and validate stock
            product_result = await db.execute(
                select(models.Product).where(models.Product.id == item.product_id)
            )
            product = product_result.scalar_one_or_none()
            
            if not product:
                logger.warning(f"⚠️  Product {item.product_id} not found")
                raise HTTPException(status_code=404, detail=f"Product {item.product_id} not found")
            
            if product.stock < item.quantity:
                logger.warning(f"⚠️  Insufficient stock for {product.name}: Available={product.stock}, Requested={item.quantity}")
                raise HTTPException(
                    status_code=400,
                    detail=f"Insufficient stock for product {product.name}. Available: {product.stock}, Requested: {item.quantity}"
                )
            
            item_total = item.price * item.quantity
            total_amount += item_total
            logger.debug(f"   Item subtotal: ${item_total:.2f}")
            
            order_items_data.append({
                "product_id": item.product_id,
                "quantity": item.quantity,
                "price": item.price
            })
        
        logger.info(f"💰 Order total: ${total_amount:.2f}")
        
        # Create order
        db_order = models.Order(
            status=OrderStatus.PENDING,
            total_amount=total_amount
        )
        db.add(db_order)
        await db.flush()  # Get order ID
        logger.debug(f"   Order ID assigned: {db_order.id}")
        
        # Create order items and update stock
        for item_data in order_items_data:
            order_item = models.OrderItem(
                order_id=db_order.id,
                product_id=item_data["product_id"],
                quantity=item_data["quantity"],
                price=item_data["price"]
            )
            db.add(order_item)
            
            # Update product stock
            product_result = await db.execute(
                select(models.Product).where(models.Product.id == item_data["product_id"])
            )
            product = product_result.scalar_one()
            old_stock = product.stock
            product.stock -= item_data["quantity"]
            logger.debug(f"   Updated stock for Product {item_data['product_id']}: {old_stock} → {product.stock}")
        
        await db.commit()
        # Refresh and eagerly load order_items
        await db.refresh(db_order, ["order_items"])
        logger.info(f"✅ Order created successfully: Order ID={db_order.id}, Total=${total_amount:.2f}, Status={db_order.status.value}")
        return db_order
        
    except HTTPException:
        await db.rollback()
        raise
    except Exception as e:
        logger.error(f"❌ Error creating order: {type(e).__name__}: {e}")
        logger.error(traceback.format_exc())
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to create order: {str(e)}")


@app.put("/orders/{order_id}/status", response_model=schemas.Order)
async def update_order_status(
    order_id: int,
    status: OrderStatus,
    db: AsyncSession = Depends(database.get_db)
):
    """Update order status."""
    try:
        logger.info(f"🔄 Updating order {order_id} status to {status.value}...")
        result = await db.execute(select(models.Order).where(models.Order.id == order_id))
        order = result.scalar_one_or_none()
        
        if not order:
            logger.warning(f"⚠️  Order {order_id} not found")
            raise HTTPException(status_code=404, detail=f"Order {order_id} not found")
        
        old_status = order.status.value
        order.status = status
        await db.commit()
        await db.refresh(order)
        logger.info(f"✅ Order {order_id} status updated: {old_status} → {status.value}")
        return order
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"❌ Error updating order status: {type(e).__name__}: {e}")
        await db.rollback()
        raise HTTPException(status_code=500, detail=f"Failed to update order status: {str(e)}")
