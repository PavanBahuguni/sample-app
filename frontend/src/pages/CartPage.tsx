import { useState, useEffect } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import axios from 'axios'
import './CartPage.css'

const API_BASE = 'http://localhost:8000'

interface CartItem {
  product_id: number
  product_name: string
  quantity: number
  price: number
  subtotal: number
}

export default function CartPage() {
  const [cart, setCart] = useState<CartItem[]>([])
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    const savedCart = localStorage.getItem('cart')
    if (savedCart) {
      setCart(JSON.parse(savedCart))
    }
  }, [])

  useEffect(() => {
    localStorage.setItem('cart', JSON.stringify(cart))
  }, [cart])

  const updateCartQuantity = (productId: number, quantity: number) => {
    if (quantity <= 0) {
      removeFromCart(productId)
      return
    }
    
    setCart(cart.map(item =>
      item.product_id === productId
        ? { ...item, quantity, subtotal: quantity * item.price }
        : item
    ))
  }

  const removeFromCart = (productId: number) => {
    setCart(cart.filter(item => item.product_id !== productId))
  }

  const cartTotal = cart.reduce((sum, item) => sum + item.subtotal, 0)

  const createOrder = async () => {
    if (cart.length === 0) {
      alert('Cart is empty!')
      return
    }

    setLoading(true)
    try {
      const orderData = {
        items: cart.map(item => ({
          product_id: item.product_id,
          quantity: item.quantity,
          price: item.price
        }))
      }

      await axios.post(`${API_BASE}/orders`, orderData)
      setCart([])
      localStorage.removeItem('cart')
      alert('Order created successfully!')
      navigate('/orders')
    } catch (error: any) {
      console.error('Error creating order:', error)
      alert(error.response?.data?.detail || 'Failed to create order')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="cart-page">
      <h2>Shopping Cart</h2>
      
      {cart.length === 0 ? (
        <div className="empty-cart">
          <p>Your cart is empty. Add some products!</p>
          <Link to="/products" className="browse-products-btn" data-testid="browse-products">
            Browse Products
          </Link>
        </div>
      ) : (
        <>
          <div className="cart-items">
            {cart.map((item) => (
              <div key={item.product_id} className="cart-item">
                <div className="cart-item-info">
                  <Link to={`/products/${item.product_id}`} className="item-name-link">
                    <h4>{item.product_name}</h4>
                  </Link>
                  <span className="item-price">${item.price.toFixed(2)} each</span>
                </div>
                <div className="cart-item-controls">
                  <button 
                    onClick={() => updateCartQuantity(item.product_id, item.quantity - 1)}
                    data-testid={`decrease-${item.product_id}`}
                  >
                    -
                  </button>
                  <span className="quantity">{item.quantity}</span>
                  <button 
                    onClick={() => updateCartQuantity(item.product_id, item.quantity + 1)}
                    data-testid={`increase-${item.product_id}`}
                  >
                    +
                  </button>
                  <span className="subtotal">${item.subtotal.toFixed(2)}</span>
                  <button
                    onClick={() => removeFromCart(item.product_id)}
                    className="remove-btn"
                    data-testid={`remove-${item.product_id}`}
                  >
                    Remove
                  </button>
                </div>
              </div>
            ))}
          </div>
          <div className="cart-summary">
            <div className="total">
              <strong>Total: ${cartTotal.toFixed(2)}</strong>
            </div>
            <button
              onClick={createOrder}
              disabled={loading || cart.length === 0}
              className="checkout-btn"
              data-testid="checkout-button"
            >
              {loading ? 'Processing...' : 'Checkout'}
            </button>
          </div>
        </>
      )}
    </div>
  )
}
