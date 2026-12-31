import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { ShieldCheck } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export function LoginPage() {
  const { login } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      await login(email, password)
      navigate('/dashboard')
    } catch (err) {
      setError(err.response?.data?.detail || 'Invalid email or password')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="mx-auto flex max-w-md flex-col px-4 py-14">
      <div className="rounded-2xl border border-saferent-sage/30 bg-white p-8 shadow-sm">
        <div className="flex items-center gap-2 text-saferent-dark">
          <ShieldCheck className="h-6 w-6 text-saferent-gold" />
          <h1 className="text-2xl font-bold">Sign in to SafeRent</h1>
        </div>
        <p className="mt-1 text-sm text-saferent-forest">Manage your rentals, listings, and calendar.</p>

        {error && (
          <div className="mt-4 rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Email</label>
            <input
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm focus:border-saferent-dark focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Password</label>
            <input
              type="password"
              required
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm focus:border-saferent-dark focus:outline-none"
            />
          </div>
          <button
            type="submit"
            disabled={busy}
            className="w-full rounded-xl bg-saferent-dark py-2.5 text-sm font-semibold text-saferent-cream hover:bg-saferent-forest disabled:opacity-60 transition"
          >
            {busy ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div className="mt-5 rounded-xl bg-saferent-cream p-3 text-xs text-saferent-forest">
          <p className="font-semibold text-saferent-dark">Demo Accounts:</p>
          <p>Borrower: borrower@saferent.local / Borrower@123</p>
          <p>Owner: owner@saferent.local / Owner@123</p>
          <p>Admin: admin@saferent.local / Admin@123</p>
        </div>

        <p className="mt-5 text-center text-sm text-saferent-forest">
          New here?{' '}
          <Link to="/register" className="font-semibold text-saferent-dark hover:underline">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  )
}

export function RegisterPage() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [form, setForm] = useState({
    full_name: '',
    email: '',
    password: '',
    location: 'Bengaluru',
    role: 'borrower',
  })
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setBusy(true)
    try {
      await register(form)
      navigate('/dashboard')
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not create account')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="mx-auto flex max-w-md flex-col px-4 py-12">
      <div className="rounded-2xl border border-saferent-sage/30 bg-white p-8 shadow-sm">
        <h1 className="text-2xl font-bold text-saferent-dark">Create your SafeRent account</h1>
        <p className="mt-1 text-sm text-saferent-forest">Join as a borrower or list your own items.</p>

        {error && (
          <div className="mt-4 rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Full Name</label>
            <input
              required
              value={form.full_name}
              onChange={(e) => setForm({ ...form, full_name: e.target.value })}
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm focus:border-saferent-dark focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Email</label>
            <input
              type="email"
              required
              value={form.email}
              onChange={(e) => setForm({ ...form, email: e.target.value })}
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm focus:border-saferent-dark focus:outline-none"
            />
          </div>
          <div>
            <label className="block text-sm font-medium text-saferent-dark">Password</label>
            <input
              type="password"
              required
              minLength={6}
              value={form.password}
              onChange={(e) => setForm({ ...form, password: e.target.value })}
              className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm focus:border-saferent-dark focus:outline-none"
            />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="block text-sm font-medium text-saferent-dark">Location</label>
              <input
                value={form.location}
                onChange={(e) => setForm({ ...form, location: e.target.value })}
                className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm focus:border-saferent-dark focus:outline-none"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-saferent-dark">Role</label>
              <select
                value={form.role}
                onChange={(e) => setForm({ ...form, role: e.target.value })}
                className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm focus:border-saferent-dark focus:outline-none"
              >
                <option value="borrower">Borrower</option>
                <option value="owner">Item Owner</option>
              </select>
            </div>
          </div>
          <button
            type="submit"
            disabled={busy}
            className="w-full rounded-xl bg-saferent-gold py-2.5 text-sm font-semibold text-saferent-dark hover:bg-saferent-gold/90 disabled:opacity-60 transition"
          >
            {busy ? 'Creating account...' : 'Create Account'}
          </button>
        </form>

        <p className="mt-5 text-center text-sm text-saferent-forest">
          Already have an account?{' '}
          <Link to="/login" className="font-semibold text-saferent-dark hover:underline">
            Sign in
          </Link>
        </p>
      </div>
    </div>
  )
}
