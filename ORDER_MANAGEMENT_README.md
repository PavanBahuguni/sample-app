# Order Management System

## Overview

A full-stack Order Management System built with FastAPI, React, and PostgreSQL. This system demonstrates the Agentic QA capabilities with clear semantic components, multi-layer verification, and PR-diff traceability.

## Features

### Backend (FastAPI)
- **Products Management**
  - Create, read products
  - Track stock levels
  - Price management

- **Order Management**
  - Create orders from cart items
  - Order status workflow (PENDING → PROCESSING → SHIPPED → DELIVERED)
  - Automatic stock deduction
  - Order history

- **Database Schema**
  - Uses `order_management` PostgreSQL schema
  - Products, Orders, OrderItems tables
  - Proper relationships and constraints

### Frontend (React + TypeScript)
- **Product Catalog**
  - Browse all products
  - View prices and stock
  - Add to cart functionality

- **Shopping Cart**
  - Add/remove items
  - Update quantities
  - View cart total
  - Checkout to create order

- **Order History**
  - View all orders
  - Order status display
  - Order details with items

## Database Schema

```
order_management/
├── products
│   ├── id (PK)
│   ├── name
│   ├── description
│   ├── price
│   ├── stock
│   └── created_at
│
├── orders
│   ├── id (PK)
│   ├── status (ENUM: PENDING, PROCESSING, SHIPPED, DELIVERED, CANCELLED)
│   ├── total_amount
│   ├── created_at
│   └── updated_at
│
└── order_items
    ├── id (PK)
    ├── order_id (FK → orders.id)
    ├── product_id (FK → products.id)
    ├── quantity
    └── price (snapshot at order time)
```

## API Endpoints

### Products
- `GET /products` - Get all products
- `GET /products/{id}` - Get single product
- `POST /products` - Create product

### Orders
- `GET /orders` - Get all orders
- `GET /orders/{id}` - Get single order
- `POST /orders` - Create order from cart
- `PUT /orders/{id}/status` - Update order status

### Health
- `GET /health` - Health check

## Setup

### Backend
```bash
cd backend
uv sync
# Ensure DATABASE_URL is set in .env
uv run uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Usage

1. **Add Products**: Use the Products tab to view/add products
2. **Add to Cart**: Click "Add to Cart" on any product
3. **Review Cart**: Go to Cart tab to review items
4. **Checkout**: Click "Checkout" to create an order
5. **View Orders**: Check Orders tab for order history

## Semantic Components (for Agentic QA)

The UI has clear semantic components that the mapper can identify:

- **Product Catalog**: `products_grid`, `product_card`, `add_to_cart_button`
- **Shopping Cart**: `cart_items`, `cart_item`, `checkout_button`
- **Order History**: `orders_list`, `order_card`, `order_status_badge`

## Triple-Check Verification Points

1. **Database**: Verify order created in `orders` table, items in `order_items` table, stock updated in `products` table
2. **API**: Verify `POST /orders` called with correct payload, `GET /orders` returns new order
3. **UI**: Verify order appears in Orders tab, status displayed correctly, items shown

## Next Steps for Demo

1. **Add Shipping Address**: New PR to add address field to orders
2. **Add Discount Codes**: New PR to add discount calculation
3. **Add Order Status Transitions**: New PR to add status update UI
4. **Add Product Search**: New PR to add search functionality

Each PR will demonstrate:
- PR diff analysis extracting changes
- Semantic mapper discovering new components
- Triple-check executor verifying changes across all layers
