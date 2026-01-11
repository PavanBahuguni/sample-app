import { useState, useEffect } from 'react'
import { useParams, Link, useNavigate } from 'react-router-dom'
import axios from 'axios'
import './ProductDetailPage.css'

const API_BASE = 'http://localhost:8000'

interface Product {
  id: number
  name: string
  description: string | null
  price: number
  stock: number
  created_at: string
}

interface CartItem {
  product_id: number
  product_name: string
  quantity: number
  price: number
  subtotal: number
}

export default function ProductDetailPage() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const [product, setProduct] = useState<Product | null>(null)
  const [cart, setCart] = useState<CartItem[]>([])
  const [quantity, setQuantity] = useState(1)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    const savedCart = localStorage.getItem('cart')
    if (savedCart) {
      setCart(JSON.parse(savedCart))
    }
  }, [])

  useEffect(() => {
    localStorage.setItem('cart', JSON.stringify(cart))
  }, [cart])

  useEffect(() => {
    const fetchProduct = async () => {
      try {
        const response = await axios.get(`${API_BASE}/products/${id}`)
        setProduct(response.data)
      } catch (error) {
        console.error('Error fetching product:', error)
        navigate('/products')
      }
    }
    if (id) {
      fetchProduct()
    }
  }, [id, navigate])

  const addToCart = () => {
    if (!product) return

    const existingItem = cart.find(item => item.product_id === product.id)
    
    if (existingItem) {
      setCart(cart.map(item =>
        item.product_id === product.id
          ? { ...item, quantity: item.quantity + quantity, subtotal: (item.quantity + quantity) * item.price }
          : item
      ))
    } else {
      setCart([...cart, {
        product_id: product.id,
        product_name: product.name,
        quantity: quantity,
        price: product.price,
        subtotal: product.price * quantity
      }])
    }
    alert('Added to cart!')
  }

  if (!product) {
    return <div className="loading">Loading...</div>
  }

  return (
    <div className="product-detail-page">
      <Link to="/products" className="back-link" data-testid="back-to-products">
        ← Back to Products
      </Link>

      <div className="product-detail-card">
        <div className="product-header">
          <h1>{product.name}</h1>
          <span className={`stock-badge ${product.stock === 0 ? 'out-of-stock' : ''}`}>
            {product.stock === 0 ? 'Out of Stock' : `In Stock: ${product.stock}`}
          </span>
        </div>

        {product.description && (
          <p className="product-description">{product.description}</p>
        )}

        <div className="product-price-section">
          <span className="price-large">${product.price.toFixed(2)}</span>
        </div>

        <div className="product-actions">
          <div className="quantity-selector">
            <label htmlFor="quantity">Quantity:</label>
            <input
              type="number"
              id="quantity"
              name="quantity"
              min="1"
              max={product.stock}
              value={quantity}
              onChange={(e) => setQuantity(Math.max(1, Math.min(product.stock, parseInt(e.target.value) || 1)))}
              disabled={product.stock === 0}
            />
          </div>

          <button
            onClick={addToCart}
            disabled={product.stock === 0 || loading}
            className="add-to-cart-btn-large"
            data-testid="add-to-cart-detail"
          >
            {product.stock === 0 ? 'Out of Stock' : `Add ${quantity} to Cart`}
          </button>
        </div>

        <div className="product-meta">
          <p><strong>Product ID:</strong> {product.id}</p>
          <p><strong>Created:</strong> {new Date(product.created_at).toLocaleDateString()}</p>
        </div>
      </div>
    </div>
  )
}
