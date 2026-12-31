import { useEffect, useState } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import FullCalendar from '@fullcalendar/react'
import dayGridPlugin from '@fullcalendar/daygrid'
import interactionPlugin from '@fullcalendar/interaction'
import { MapPin, Shield, Star, Calendar } from 'lucide-react'
import api from '../api'
import { useAuth } from '../context/AuthContext'

export default function ProductDetailPage() {
  const { id } = useParams()
  const { user } = useAuth()
  const navigate = useNavigate()
  const [product, setProduct] = useState(null)
  const [availability, setAvailability] = useState([])
  const [reviews, setReviews] = useState([])
  const [startDate, setStartDate] = useState('')
  const [endDate, setEndDate] = useState('')
  const [notes, setNotes] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [rating, setRating] = useState(5)
  const [comment, setComment] = useState('')

  const load = () => {
    api.get(`/products/${id}`).then((r) => setProduct(r.data)).catch(() => {})
    api.get(`/availability/product/${id}`).then((r) => setAvailability(r.data)).catch(() => {})
    api.get(`/reviews/product/${id}`).then((r) => setReviews(r.data)).catch(() => {})
  }

  useEffect(() => {
    load()
  }, [id])

  if (!product) {
    return <div className="mx-auto max-w-5xl px-4 py-16 text-center text-saferent-forest">Loading item...</div>
  }

  const events = availability.map((slot) => ({
    title: slot.status === 'booked' ? 'Booked' : slot.status === 'pending' ? 'Pending' : 'Blocked',
    start: slot.start_date,
    end: slot.end_date,
    backgroundColor: slot.status === 'booked' ? '#12372A' : slot.status === 'pending' ? '#E9B44C' : '#6b7280',
    borderColor: 'transparent',
  }))

  const handleBook = async (e) => {
    e.preventDefault()
    if (!user) {
      navigate('/login')
      return
    }
    setMessage('')
    setError('')
    try {
      await api.post('/bookings', {
        product_id: Number(id),
        start_date: startDate,
        end_date: endDate,
        notes,
      })
      setMessage('Booking request submitted! Check your dashboard for updates.')
      setStartDate('')
      setEndDate('')
      setNotes('')
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not create booking.')
    }
  }

  const handleReview = async (e) => {
    e.preventDefault()
    try {
      await api.post('/reviews', { product_id: Number(id), rating: Number(rating), comment })
      setComment('')
      load()
    } catch (err) {
      setError(err.response?.data?.detail || 'Could not submit review.')
    }
  }

  const image = product.image_url || 'https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=1000&q=80'

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6">
      <div className="grid gap-8 lg:grid-cols-3">
        <div className="lg:col-span-2 space-y-6">
          <div className="overflow-hidden rounded-2xl border border-saferent-sage/30 bg-white">
            <img src={image} alt={product.title} className="h-80 w-full object-cover sm:h-96" />
            <div className="p-6">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <span className="rounded-full bg-saferent-cream px-3 py-1 text-xs font-semibold text-saferent-dark">
                  {product.category_name || 'Rental'}
                </span>
                {product.average_rating > 0 && (
                  <span className="flex items-center gap-1 text-sm font-semibold text-saferent-dark">
                    <Star className="h-4 w-4 fill-saferent-gold text-saferent-gold" />
                    {Number(product.average_rating).toFixed(1)} ({reviews.length} reviews)
                  </span>
                )}
              </div>
              <h1 className="mt-3 text-3xl font-bold text-saferent-dark">{product.title}</h1>
              <p className="mt-1 flex items-center gap-1.5 text-sm text-saferent-forest">
                <MapPin className="h-4 w-4" />
                {product.location || 'Local Pickup'}
              </p>
              <p className="mt-4 text-saferent-dark/80 leading-relaxed">{product.description}</p>
            </div>
          </div>

          <div className="rounded-2xl border border-saferent-sage/30 bg-white p-6">
            <h2 className="mb-4 flex items-center gap-2 text-lg font-bold text-saferent-dark">
              <Calendar className="h-5 w-5 text-saferent-forest" /> Availability Calendar
            </h2>
            <FullCalendar
              plugins={[dayGridPlugin, interactionPlugin]}
              initialView="dayGridMonth"
              events={events}
              height="auto"
              headerToolbar={{ left: 'prev,next today', center: 'title', right: '' }}
            />
          </div>

          <div className="rounded-2xl border border-saferent-sage/30 bg-white p-6">
            <h2 className="text-lg font-bold text-saferent-dark">Reviews ({reviews.length})</h2>
            {reviews.length === 0 ? (
              <p className="mt-3 text-sm text-saferent-forest">No reviews yet. Be the first to review!</p>
            ) : (
              <div className="mt-4 space-y-4">
                {reviews.map((rev) => (
                  <div key={rev.id} className="rounded-xl bg-saferent-cream p-4">
                    <div className="flex items-center justify-between">
                      <span className="font-semibold text-saferent-dark">{rev.reviewer_name || 'User'}</span>
                      <span className="flex items-center gap-1 text-xs font-semibold text-saferent-dark">
                        <Star className="h-3.5 w-3.5 fill-saferent-gold text-saferent-gold" /> {rev.rating}/5
                      </span>
                    </div>
                    {rev.comment && <p className="mt-1.5 text-sm text-saferent-forest">{rev.comment}</p>}
                  </div>
                ))}
              </div>
            )}

            {user && (
              <form onSubmit={handleReview} className="mt-6 border-t border-saferent-sage/20 pt-4 space-y-3">
                <h3 className="text-sm font-semibold text-saferent-dark">Leave a Review</h3>
                <div className="flex gap-3">
                  <select
                    value={rating}
                    onChange={(e) => setRating(e.target.value)}
                    className="rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
                  >
                    {[5, 4, 3, 2, 1].map((n) => (
                      <option key={n} value={n}>{n} Stars</option>
                    ))}
                  </select>
                  <input
                    value={comment}
                    onChange={(e) => setComment(e.target.value)}
                    placeholder="Share your experience..."
                    className="flex-1 rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
                  />
                  <button
                    type="submit"
                    className="rounded-xl bg-saferent-forest px-4 py-2 text-sm font-semibold text-white hover:bg-saferent-dark"
                  >
                    Post
                  </button>
                </div>
              </form>
            )}
          </div>
        </div>

        <div className="space-y-6">
          <div className="sticky top-20 rounded-2xl border border-saferent-sage/30 bg-white p-6 shadow-sm">
            <div className="flex items-baseline justify-between">
              <div>
                <span className="text-3xl font-bold text-saferent-dark">₹{product.daily_rate}</span>
                <span className="text-sm text-saferent-forest"> / day</span>
              </div>
              <span className="flex items-center gap-1 text-xs font-semibold text-saferent-forest">
                <Shield className="h-4 w-4 text-saferent-gold" /> Deposit ₹{product.deposit_amount}
              </span>
            </div>

            {message && (
              <div className="mt-4 rounded-xl bg-emerald-50 px-3 py-2 text-sm text-emerald-800">{message}</div>
            )}
            {error && (
              <div className="mt-4 rounded-xl bg-red-50 px-3 py-2 text-sm text-red-700">{error}</div>
            )}

            <form onSubmit={handleBook} className="mt-5 space-y-4">
              <div>
                <label className="block text-xs font-semibold text-saferent-dark">Start Date</label>
                <input
                  type="date"
                  required
                  value={startDate}
                  onChange={(e) => setStartDate(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-saferent-dark">End Date</label>
                <input
                  type="date"
                  required
                  value={endDate}
                  onChange={(e) => setEndDate(e.target.value)}
                  className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-saferent-dark">Notes (optional)</label>
                <textarea
                  rows={2}
                  value={notes}
                  onChange={(e) => setNotes(e.target.value)}
                  placeholder="Pickup time or usage notes..."
                  className="mt-1 w-full rounded-xl border border-saferent-sage/50 px-3 py-2 text-sm"
                />
              </div>
              <button
                type="submit"
                className="w-full rounded-xl bg-saferent-gold py-3 text-sm font-bold text-saferent-dark hover:bg-saferent-gold/90 transition"
              >
                {user ? 'Request Rental' : 'Sign In to Book'}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  )
}
