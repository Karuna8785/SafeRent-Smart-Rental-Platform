import { useState } from 'react'
import api from '../api'
import { useAuth } from '../context/AuthContext'

export default function ProfilePage() {
  const { user, refreshUser } = useAuth()
  const [form, setForm] = useState({
    full_name: user?.full_name || '',
    phone: user?.phone || '',
    location: user?.location || '',
    bio: user?.bio || '',
  })
  const [message, setMessage] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setMessage('')
    await api.put('/users/me', form)
    await refreshUser()
    setMessage('Profile updated successfully.')
  }

  return (
    <div className="mx-auto max-w-xl px-4 py-10 sm:px-6">
      <div className="rounded-2xl border border-saferent-sage/30 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-bold text-saferent-dark">Your Profile</h1>
        <p className="mt-1 text-sm text-saferent-forest">{user?.email}</p>

        {message && (
          <div className="mt-4 rounded-xl bg-emerald-50 px-3 py-2 text-sm text-emerald-800">{message}</div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Full Name</label>
            <input
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Phone</label>
            <input
              value={form.phone}
              onChange={(e) => setForm({ ...form, phone: e.target.value })}
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Location</label>
            <input
              value={form.location}
              onChange={(e) => setForm({ ...form, location: e.target.value })}
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Bio</label>
            <textarea
              rows={3}
              value={form.bio}
              onChange={(e) => setForm({ ...form, bio: e.target.value })}
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
            />
          </div>
          <button
            type="submit"
            className="w-full rounded-xl bg-saferent-dark py-2.5 text-sm font-semibold text-saferent-cream hover:bg-saferent-forest transition"
          >
            Save Changes
          </button>
        </form>
      </div>
    </div>
  )
}
