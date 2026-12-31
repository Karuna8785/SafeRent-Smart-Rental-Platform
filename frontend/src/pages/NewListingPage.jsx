import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api'

export default function NewListingPage() {
  const navigate = useNavigate()
  const [categories, setCategories] = useState([])
  const [form, setForm] = useState({
    title: '',
    description: '',
    category_id: '',
    daily_rate: 250,
    deposit_amount: 1000,
    location: 'Bengaluru',
    image_url: '',
  })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    api.get('/categories').then((r) => {
      setCategories(r.data)
      if (r.data.length > 0) {
        setForm((prev) => ({ ...prev, category_id: String(r.data[0].id) }))
      }
    }).catch(() => {})
  }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      const res = await api.post('/products', {
        ...form,
        category_id: Number(form.category_id),
        daily_rate: Number(form.daily_rate),
        deposit_amount: Number(form.deposit_amount),
      })
      navigate(`/products/${res.data.id}`)
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not create listing.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="mx-auto max-w-2xl px-4 py-10 sm:px-6">
      <div className="rounded-2xl border border-saferent-sage/30 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-bold text-saferent-dark">List a New Item</h1>
        <p className="mt-1 text-sm text-saferent-forest">Share your equipment safely with local borrowers.</p>

        {error && (
          <div className="mt-4 rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Title</label>
            <input
              required
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
              placeholder="e.g., Canon EOS M50 Mirrorless Camera"
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Description</label>
            <textarea
              rows={3}
              required
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
            />
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-saferent-dark">Category</label>
              <select
                required
                value={form.category_id}
                onChange={(e) => setForm({ ...form, category_id: e.target.value })}
                className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
              >
                {categories.map((c) => (
                  <option key={c.id} value={c.id}>{c.name}</option>
                ))}
              </select>
            </div>
            <div>
              <label className="block text-sm font-medium text-saferent-dark">Location</label>
              <input
                required
                value={form.location}
                onChange={(e) => setForm({ ...form, location: e.target.value })}
                className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
              />
            </div>
          </div>
          <div className="grid gap-4 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-medium text-saferent-dark">Daily Rate (₹)</label>
              <input
                type="number"
                min={1}
                required
                value={form.daily_rate}
                onChange={(e) => setForm({ ...form, daily_rate: e.target.value })}
                className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-saferent-dark">Security Deposit (₹)</label>
              <input
                type="number"
                min={0}
                required
                value={form.deposit_amount}
                onChange={(e) => setForm({ ...form, deposit_amount: e.target.value })}
                className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
              />
            </div>
          </div>
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Image URL (optional)</label>
            <input
              value={form.image_url}
              onChange={(e) => setForm({ ...form, image_url: e.target.value })}
              placeholder="https://..."
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
            />
          </div>
          <button
            type="submit"
            disabled={busy}
            className="w-full rounded-xl bg-saferent-gold py-2.5 text-sm font-bold text-saferent-dark hover:bg-saferent-gold/90 disabled:opacity-60 transition"
          >
            {busy ? 'Publishing...' : 'Publish Listing'}
          </button>
        </form>
      </div>
    </div>
  )
}
