import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { CheckCircle2, XCircle, PackageCheck, RotateCcw, PlusCircle } from 'lucide-react'
import api from '../api'
import { useAuth } from '../context/AuthContext'

export default function DashboardPage() {
  const { user } = useAuth()
  const [bookings, setBookings] = useState([])
  const [stats, setStats] = useState(null)
  const [error, setError] = useState('')

  const load = () => {
    api.get('/bookings').then((r) => setBookings(r.data)).catch(() => {})
    if (user?.role === 'admin') {
      api.get('/admin/stats').then((r) => setStats(r.data)).catch(() => {})
    }
  }

  useEffect(() => {
    load()
  }, [user])

  const updateStatus = async (bookingId, status) => {
    setError('')
    try {
      await api.patch(`/bookings/${bookingId}/status`, { status })
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not update booking.')
    }
  }

  const badgeColor = (status) => {
    switch (status) {
      case 'approved':
        return 'bg-emerald-100 text-emerald-800'
      case 'picked_up':
        return 'bg-blue-100 text-blue-800'
      case 'returned':
        return 'bg-saferent-sage/30 text-saferent-dark'
      case 'rejected':
      case 'cancelled':
        return 'bg-red-100 text-red-700'
      default:
        return 'bg-amber-100 text-amber-800'
    }
  }

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-3xl font-bold text-saferent-dark">Dashboard</h1>
          <p className="mt-1 text-saferent-forest">
            Signed in as <span className="font-semibold">{user?.full_name}</span> ({user?.role})
          </p>
        </div>
        {(user?.role === 'owner' || user?.role === 'admin') && (
          <Link
            to="/owner/new"
            className="inline-flex items-center gap-2 rounded-xl bg-saferent-dark px-4 py-2.5 text-sm font-semibold text-saferent-cream hover:bg-saferent-forest transition"
          >
            <PlusCircle className="h-4 w-4" /> New Listing
          </Link>
        )}
      </div>

      {stats && (
        <div className="mt-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          {[
            { label: 'Total Users', value: stats.total_users ?? stats.users ?? 0 },
            { label: 'Total Listings', value: stats.total_products ?? stats.products ?? 0 },
            { label: 'Total Bookings', value: stats.total_bookings ?? stats.bookings ?? 0 },
            { label: 'Damage Reports', value: stats.open_damage_reports ?? stats.damage_reports ?? 0 },
          ].map((s) => (
            <div key={s.label} className="rounded-2xl border border-saferent-sage/30 bg-white p-5">
              <p className="text-xs font-semibold uppercase tracking-wide text-saferent-forest">{s.label}</p>
              <p className="mt-2 text-3xl font-bold text-saferent-dark">{s.value}</p>
            </div>
          ))}
        </div>
      )}

      {error && (
        <div className="mt-6 rounded-xl bg-red-50 px-4 py-3 text-sm text-red-700">{error}</div>
      )}

      <div className="mt-8 rounded-2xl border border-saferent-sage/30 bg-white p-6">
        <h2 className="text-xl font-bold text-saferent-dark">Rental Bookings</h2>
        {bookings.length === 0 ? (
          <p className="mt-4 text-sm text-saferent-forest">
            No bookings yet.{' '}
            <Link to="/browse" className="font-semibold text-saferent-dark underline">
              Browse available rentals
            </Link>
          </p>
        ) : (
          <div className="mt-4 overflow-x-auto">
            <table className="w-full text-left text-sm">
              <thead className="border-b border-saferent-sage/30 text-xs uppercase text-saferent-forest">
                <tr>
                  <th className="py-3 pr-4">Item</th>
                  <th className="py-3 pr-4">Dates</th>
                  <th className="py-3 pr-4">Total</th>
                  <th className="py-3 pr-4">Status</th>
                  <th className="py-3">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-saferent-sage/20">
                {bookings.map((b) => (
                  <tr key={b.id}>
                    <td className="py-3 pr-4 font-medium text-saferent-dark">
                      {b.product_title || `Item #${b.product_id}`}
                    </td>
                    <td className="py-3 pr-4 text-saferent-forest">
                      {b.start_date} → {b.end_date}
                    </td>
                    <td className="py-3 pr-4 font-semibold text-saferent-dark">₹{b.total_amount ?? b.rental_fee ?? 0}</td>
                    <td className="py-3 pr-4">
                      <span className={`rounded-full px-2.5 py-1 text-xs font-semibold ${badgeColor(b.status)}`}>
                        {b.status}
                      </span>
                    </td>
                    <td className="py-3">
                      <div className="flex flex-wrap gap-2">
                        {(user?.role === 'owner' || user?.role === 'admin') && b.status === 'pending' && (
                          <>
                            <button
                              onClick={() => updateStatus(b.id, 'approved')}
                              className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-2.5 py-1 text-xs font-semibold text-white hover:bg-emerald-700"
                            >
                              <CheckCircle2 className="h-3.5 w-3.5" /> Approve
                            </button>
                            <button
                              onClick={() => updateStatus(b.id, 'rejected')}
                              className="inline-flex items-center gap-1 rounded-lg bg-red-600 px-2.5 py-1 text-xs font-semibold text-white hover:bg-red-700"
                            >
                              <XCircle className="h-3.5 w-3.5" /> Reject
                            </button>
                          </>
                        )}
                        {(user?.role === 'owner' || user?.role === 'admin') && b.status === 'approved' && (
                          <button
                            onClick={() => updateStatus(b.id, 'picked_up')}
                            className="inline-flex items-center gap-1 rounded-lg bg-blue-600 px-2.5 py-1 text-xs font-semibold text-white hover:bg-blue-700"
                          >
                            <PackageCheck className="h-3.5 w-3.5" /> Mark Picked Up
                          </button>
                        )}
                        {(user?.role === 'owner' || user?.role === 'admin') && b.status === 'picked_up' && (
                          <button
                            onClick={() => updateStatus(b.id, 'returned')}
                            className="inline-flex items-center gap-1 rounded-lg bg-saferent-dark px-2.5 py-1 text-xs font-semibold text-white hover:bg-saferent-forest"
                          >
                            <RotateCcw className="h-3.5 w-3.5" /> Mark Returned
                          </button>
                        )}
                        {user?.role === 'borrower' && b.status === 'pending' && (
                          <button
                            onClick={() => updateStatus(b.id, 'cancelled')}
                            className="inline-flex items-center gap-1 rounded-lg border border-red-300 px-2.5 py-1 text-xs font-semibold text-red-700 hover:bg-red-50"
                          >
                            Cancel
                          </button>
                        )}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  )
}
