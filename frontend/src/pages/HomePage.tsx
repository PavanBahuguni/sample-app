import { Link } from 'react-router-dom'
import './HomePage.css'

export default function HomePage() {
  return (
    <div className="home-page">
      <h1>Welcome to Order Management System</h1>
      <p className="subtitle">Manage your products, orders, and inventory all in one place</p>
      
      <div className="quick-actions">
        <Link to="/products" className="action-card" data-testid="quick-action-products">
          <h3>Browse Products</h3>
          <p>View and manage your product catalog</p>
        </Link>
        <Link to="/cart" className="action-card" data-testid="quick-action-cart">
          <h3>Shopping Cart</h3>
          <p>Review items in your cart</p>
        </Link>
        <Link to="/orders" className="action-card" data-testid="quick-action-orders">
          <h3>Order History</h3>
          <p>View all your past orders</p>
        </Link>
      </div>

      <div className="stats-section">
        <h2>System Overview</h2>
        <div className="stats-grid">
          <div className="stat-card">
            <h4>Products</h4>
            <p>Manage your inventory</p>
          </div>
          <div className="stat-card">
            <h4>Orders</h4>
            <p>Track order status</p>
          </div>
          <div className="stat-card">
            <h4>Cart</h4>
            <p>Quick checkout</p>
          </div>
        </div>
      </div>
    </div>
  )
}
