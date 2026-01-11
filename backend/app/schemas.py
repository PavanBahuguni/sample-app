from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from .models import OrderStatus


# Product Schemas
class ProductBase(BaseModel):
    name: str
    description: Optional[str] = None
    price: float = Field(gt=0, description="Price must be greater than 0")
    stock: int = Field(ge=0, description="Stock must be non-negative")
    category: Optional[str] = None  # New category field


class ProductCreate(ProductBase):
    pass


class Product(ProductBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Order Item Schemas
class OrderItemBase(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, description="Quantity must be greater than 0")
    price: float = Field(gt=0, description="Price must be greater than 0")


class OrderItemCreate(OrderItemBase):
    pass


class OrderItem(OrderItemBase):
    id: int
    order_id: int

    class Config:
        from_attributes = True


# Order Schemas
class OrderBase(BaseModel):
    status: OrderStatus = OrderStatus.PENDING


class OrderCreate(BaseModel):
    items: List[OrderItemCreate] = Field(..., min_items=1, description="At least one item required")


class Order(OrderBase):
    id: int
    total_amount: float
    created_at: datetime
    updated_at: Optional[datetime] = None
    order_items: List[OrderItem] = []

    class Config:
        from_attributes = True


# Cart Schemas (for frontend state management)
class CartItem(BaseModel):
    product_id: int
    product_name: str
    quantity: int
    price: float
    subtotal: float


class Cart(BaseModel):
    items: List[CartItem] = []
    total: float = 0.0
