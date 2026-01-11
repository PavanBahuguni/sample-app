import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import axios from 'axios'
import './OrdersPage.css'

const API_BASE = 'http://localhost:8000'

interface Order {
  id: number
  status: 'PENDING' | 'PROCESSING' | 'SHIPPED' | 'DELIVERED' | 'CANCELLED'
  total_amount: number
  created_at: string
  order_items: Array<{
    id: number
    product_id: number
    quantity: number
    price: number
  }>
}

export default function OrdersPage() {
  const [orders, setOrders] = useState<Order[]>([])
  const [loading, setLoading] = useState(false)

  const fetchOrders = async () => {
    setLoading(true)
    try {
      const response = await axios.get(`${API_BASE}/orders`)
      setOrders(response.data)
    } catch (error) {
      console.error('Error fetching orders:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchOrders()
  }, [])

  if (loading) {
    return <div className="loading">Loading orders...</div>
  }

  return (
    <div className="orders-page">
      <div className="page-header">
        <h2>Order History</h2>
        <button onClick={fetchOrders} className="refresh-btn" data-testid="refresh-orders">
          Refresh
        </button>
      </div>

      {orders.length === 0 ? (
        <div className="empty-orders">
          <p>No orders yet. Create your first order!</p>
          <Link to="/products" className="browse-products-btn" data-testid="browse-products-from-orders">
            Browse Products
          </Link>
        </div>
      ) : (
        <div className="orders-list">
          {orders.map((order) => (
            <div key={order.id} className="order-card">
              <div className="order-header">
                <Link to={`/orders/${order.id}`} className="order-link">
                  <h3>Order #{order.id}</h3>
                </Link>
                <span className={`status status-${order.status.toLowerCase()}`}>
                  {order.status}
                </span>
              </div>
              <div className="order-details">
                <p><strong>Total:</strong> ${order.total_amount.toFixed(2)}</p>
                <p><strong>Items:</strong> {order.order_items?.length || 0}</p>
                <p><strong>Created:</strong> {new Date(order.created_at).toLocaleString()}</p>
              </div>
              {order.order_items && order.order_items.length > 0 && (
                <div className="order-items-preview">
                  <h4>Items:</h4>
                  <ul>
                    {order.order_items.slice(0, 3).map((item) => (
                      <li key={item.id}>
                        Product #{item.product_id} - Qty: {item.quantity} @ ${item.price.toFixed(2)}
                      </li>
                    ))}
                    {order.order_items.length > 3 && (
                      <li className="more-items">+ {order.order_items.length - 3} more items</li>
                    )}
                  </ul>
                </div>
              )}
              <Link to={`/orders/${order.id}`} className="view-details-link" data-testid={`view-order-${order.id}`}>
                View Details →
              </Link>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
