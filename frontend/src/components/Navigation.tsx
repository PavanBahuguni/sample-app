import { Link, useLocation } from 'react-router-dom'
import './Navigation.css'

export default function Navigation() {
  const location = useLocation()

  const isActive = (path: string) => location.pathname === path

  return (
    <nav className="navigation">
      <div className="nav-brand">
        <Link to="/">Order Management</Link>
      </div>
      <div className="nav-links">
        <Link 
          to="/" 
          className={isActive('/') ? 'active' : ''}
          data-testid="nav-home"
        >
          Home
        </Link>
        <Link 
          to="/products" 
          className={isActive('/products') ? 'active' : ''}
          data-testid="nav-products"
        >
          Products
        </Link>
        <Link 
          to="/cart" 
          className={isActive('/cart') ? 'active' : ''}
          data-testid="nav-cart"
        >
          Cart
        </Link>
        <Link 
          to="/orders" 
          className={isActive('/orders') ? 'active' : ''}
          data-testid="nav-orders"
        >
          Orders
        </Link>
        <Link 
          to="/settings" 
          className={isActive('/settings') ? 'active' : ''}
          data-testid="nav-settings"
        >
          Settings
        </Link>
      </div>
    </nav>
  )
}
