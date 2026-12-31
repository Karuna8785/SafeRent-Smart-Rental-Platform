import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, CalendarCheck2, ShieldCheck, Wallet, Sparkles } from 'lucide-react'
import api from '../api'
import ProductCard from '../components/ProductCard'

export default function HomePage() {
  const [products, setProducts] = useState([])
  const [categories, setCategories] = useState([])

  useEffect(() => {
    api.get('/products').then((r) => setProducts(r.data.slice(0, 6))).catch(() => {})
    api.get('/categories').then((r) => setCategories(r.data)).catch(() => {})
  }, [])

  return (
    <div>
      <section className="bg-saferent-dark text-saferent-cream">
        <div className="mx-auto grid max-w-7xl gap-10 px-4 py-16 sm:px-6 lg:grid-cols-2 lg:items-center lg:py-24">
          <div>
            <span className="inline-flex items-center gap-1.5 rounded-full bg-saferent-forest/70 px-3 py-1 text-xs font-medium text-saferent-gold">
              <Sparkles className="h-3.5 w-3.5" /> Peer-to-Peer Rental Marketplace
            </span>
            <h1 className="mt-4 text-4xl font-bold tracking-tight sm:text-5xl">
              Borrow what you need. Earn from what sits idle.
            </h1>
            <p className="mt-4 text-lg text-saferent-sage">
              SafeRent connects local owners with students, creators, and builders—with smart availability calendars, deposit tracking, and verified profiles.
            </p>
            <div className="mt-8 flex flex-wrap gap-3">
              <Link
                to="/browse"
                className="inline-flex items-center gap-2 rounded-xl bg-saferent-gold px-6 py-3 font-semibold text-saferent-dark hover:bg-saferent-gold/90 transition"
              >
                Explore Rentals <ArrowRight className="h-4 w-4" />
              </Link>
              <Link
                to="/register"
                className="inline-flex items-center gap-2 rounded-xl border border-saferent-sage/50 px-6 py-3 font-semibold text-saferent-cream hover:bg-saferent-forest transition"
              >
                List Your Gear
              </Link>
            </div>
          </div>

          <div className="grid gap-4 sm:grid-cols-2">
            {[
              {
                icon: CalendarCheck2,
                title: 'Smart Calendar',
                desc: 'Real-time availability prevents double bookings automatically.',
              },
              {
                icon: ShieldCheck,
                title: 'Deposit Protection',
                desc: 'Security deposits move cleanly through held, released, or deducted states.',
              },
              {
                icon: Wallet,
                title: 'Transparent Pricing',
                desc: 'Clear daily rates and instant cost breakdown before requesting.',
              },
              {
                icon: Sparkles,
                title: 'Role-Based Flows',
                desc: 'Dedicated workflows for Borrowers, Item Owners, and Admins.',
              },
            ].map((item) => (
              <div
                key={item.title}
                className="rounded-2xl border border-saferent-sage/20 bg-saferent-forest/40 p-5"
              >
                <item.icon className="h-6 w-6 text-saferent-gold" />
                <h3 className="mt-3 font-semibold">{item.title}</h3>
                <p className="mt-1 text-sm text-saferent-sage">{item.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {categories.length > 0 && (
        <section className="mx-auto max-w-7xl px-4 pt-12 sm:px-6">
          <h2 className="text-xl font-bold text-saferent-dark">Popular Categories</h2>
          <div className="mt-4 flex flex-wrap gap-2">
            {categories.map((cat) => (
              <Link
                key={cat.id}
                to={`/browse?category=${cat.id}`}
                className="rounded-full border border-saferent-sage/40 bg-white px-4 py-2 text-sm font-medium text-saferent-dark hover:border-saferent-forest hover:bg-saferent-cream transition"
              >
                {cat.name}
              </Link>
            ))}
          </div>
        </section>
      )}

      <section className="mx-auto max-w-7xl px-4 pt-12 sm:px-6">
        <div className="flex items-center justify-between">
          <h2 className="text-2xl font-bold text-saferent-dark">Featured Listings</h2>
          <Link to="/browse" className="text-sm font-semibold text-saferent-forest hover:underline">
            View all →
          </Link>
        </div>
        <div className="mt-6 grid gap-6 sm:grid-cols-2 lg:grid-cols-3">
          {products.map((p) => (
            <ProductCard key={p.id} product={p} />
          ))}
        </div>
      </section>
    </div>
  )
}
