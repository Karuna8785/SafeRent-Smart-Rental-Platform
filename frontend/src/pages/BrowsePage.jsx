import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Search } from 'lucide-react'
import api from '../api'
import ProductCard from '../components/ProductCard'

export default function BrowsePage() {
  const [searchParams, setSearchParams] = useSearchParams()
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])
  const [query, setQuery] = useState(searchParams.get('q') || '')
  const [categoryId, setCategoryId] = useState(searchParams.get('category') || '')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get('/categories').then((r) => setCategories(r.data)).catch(() => {})
  }, [])

  useEffect(() => {
    setLoading(true)
    const params = {}
    if (query) params.q = query
    if (categoryId) params.category_id = categoryId
    api
      .get('/products', { params })
      .then((r) => setProducts(r.data))
      .catch(() => setProducts([]))
      .finally(() => setLoading(false))
  }, [query, categoryId])

  const handleCategoryChange = (val) => {
    setCategoryId(val)
    const next = new URLSearchParams(searchParams)
    if (val) next.set('category', val)
    else next.delete('category')
    setSearchParams(next)
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <h1 className="text-3xl font-bold text-saferent-dark">Browse Rentals</h1>
          <p className="mt-1 text-saferent-forest">
            Search verified cameras, laptops, calculators, books, tools, and project gear.
          </p>
        </div>
        <div className="flex flex-col gap-2 sm:flex-row">
          <div className="relative">
            <Search className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-saferent-forest" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search items..."
              className="w-full rounded-xl border border-saferent-sage/50 bg-white py-2 pl-9 pr-3 text-sm focus:border-saferent-dark focus:outline-none sm:w-64"
            />
          </div>
          <select
            value={categoryId}
            onChange={(e) => handleCategoryChange(e.target.value)}
            className="rounded-xl border border-saferent-sage/50 bg-white px-3 py-2 text-sm focus:border-saferent-dark focus:outline-none"
          >
            <option value="">All Categories</option>
            {categories.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>
        </div>
      </div>

      {loading ? (
        <div className="mt-12 text-center text-saferent-forest">Loading listings...</div>
      ) : products.length === 0 ? (
        <div className="mt-12 rounded-2xl border border-saferent-sage/30 bg-white p-10 text-center text-saferent-forest">
          No rentals match your filter. Try clearing the search or choosing another category.
        </div>
      ) : (
        <div className="mt-8 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {products.map((p) => (
            <ProductCard key={p.id} product={p} />
          ))}
        </div>
      )}
    </div>
  )
}
