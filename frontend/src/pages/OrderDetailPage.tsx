import { useState, useEffect } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import axios from 'axios'
import './OrderDetailPage.css'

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

export default function OrderDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [order, setOrder] = useState<Order | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    const fetchOrder = async () => {
      setLoading(true)
      try {
        const response = await axios.get(`${API_BASE}/orders/${id}`)
        setOrder(response.data)
      } catch (error) {
        console.error('Error fetching order:', error)
        navigate('/orders')
      } finally {
        setLoading(false)
      }
    }
    if (id) {
      fetchOrder()
    }
  }, [id, navigate])

  if (loading) {
    return <div className="loading">Loading order details...</div>
  }

  if (!order) {
    return <div className="loading">Order not found</div>
  }

  return (
    <div className="order-detail-page">
      <Link to="/orders" className="back-link" data-testid="back-to-orders">
        ← Back to Orders
      </Link>

      <div className="order-detail-card">
        <div className="order-header">
          <h1>Order #{order.id}</h1>
          <span className={`status status-${order.status.toLowerCase()}`}>
            {order.status}
          </span>
        </div>

        <div className="order-info-section">
          <div className="info-group">
            <h3>Order Information</h3>
            <p><strong>Order ID:</strong> {order.id}</p>
            <p><strong>Status:</strong> {order.status}</p>
            <p><strong>Total Amount:</strong> ${order.total_amount.toFixed(2)}</p>
            <p><strong>Created:</strong> {new Date(order.created_at).toLocaleString()}</p>
          </div>
        </div>

        {order.order_items && order.order_items.length > 0 && (
          <div className="order-items-section">
            <h3>Order Items</h3>
            <table className="items-table">
              <thead>
                <tr>
                  <th>Product ID</th>
                  <th>Quantity</th>
                  <th>Price</th>
                  <th>Subtotal</th>
                </tr>
              </thead>
              <tbody>
                {order.order_items.map((item) => (
                  <tr key={item.id}>
                    <td>
                      <Link to={`/products/${item.product_id}`} className="product-link">
                        #{item.product_id}
                      </Link>
                    </td>
                    <td>{item.quantity}</td>
                    <td>${item.price.toFixed(2)}</td>
                    <td>${(item.quantity * item.price).toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
              <tfoot>
                <tr>
                  <td colSpan={3}><strong>Total</strong></td>
                  <td><strong>${order.total_amount.toFixed(2)}</strong></td>
                </tr>
              </tfoot>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
