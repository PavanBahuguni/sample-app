import { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

interface Item {
  id: number
  name: string
  description: string
  tag: string | null
}

function App() {
  const [items, setItems] = useState<Item[]>([])
  const [name, setName] = useState('')
  const [description, setDescription] = useState('')
  const [tag, setTag] = useState('')
  const [loading, setLoading] = useState(false)

  // Fetch items from backend
  const fetchItems = async () => {
    try {
      const response = await axios.get('http://localhost:8000/items')
      setItems(response.data)
    } catch (error) {
      console.error('Error fetching items:', error)
    }
  }

  // Add new item
  const addItem = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!name.trim() || !description.trim() || !tag.trim()) return

    setLoading(true)
    try {
      await axios.post('http://localhost:8000/items', {
        name: name.trim(),
        description: description.trim(),
        tag: tag.trim()
      })
      setName('')
      setDescription('')
      setTag('')
      fetchItems() // Refresh the list
    } catch (error) {
      console.error('Error adding item:', error)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    fetchItems()
  }, [])

  return (
    <div className="app">
      <h1>Items Manager</h1>

      {/* Add Item Form */}
      <form onSubmit={addItem} className="add-form">
        <div className="form-group">
          <input
            type="text"
            placeholder="Item name"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
          />
        </div>
        <div className="form-group">
          <input
            type="text"
            placeholder="Item description"
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            required
          />
        </div>
        <div className="form-group">
          <input
            type="text"
            placeholder="Item tag"
            value={tag}
            onChange={(e) => setTag(e.target.value)}
            required
          />
        </div>
        <button type="submit" disabled={loading}>
          {loading ? 'Adding...' : 'Add Item'}
        </button>
      </form>

      {/* Items List */}
      <div className="items-list">
        <h2>Items ({items.length})</h2>
        {items.length === 0 ? (
          <p>No items yet. Add your first item above!</p>
        ) : (
          <div className="items-grid">
            {items.map((item) => (
              <div key={item.id} className="item-card">
                <h3>{item.name}</h3>
                <p>{item.description}</p>
                {item.tag && <span className="tag">{item.tag}</span>}
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default App