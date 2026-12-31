import { Link } from 'react-router-dom'
import { MapPin, Star, Shield } from 'lucide-react'

export default function ProductCard({ product }) {
  const image = product.image_url || 'https://images.unsplash.com/photo-1516035069371-29a1b244cc32?auto=format&fit=crop&w=800&q=80'

  return (
    <Link
      to={`/products/${product.id}`}
      className="group overflow-hidden rounded-2xl border border-saferent-sage/30 bg-white shadow-sm transition hover:-translate-y-0.5 hover:shadow-md"
    >
      <div className="relative aspect-[4/3] overflow-hidden bg-saferent-cream">
        <img
          src={image}
          alt={product.title}
          className="h-full w-full object-cover transition duration-300 group-hover:scale-105"
        />
        <span className="absolute left-3 top-3 rounded-full bg-saferent-dark/90 px-2.5 py-1 text-xs font-medium text-saferent-cream">
          {product.category_name || 'Rental'}
        </span>
      </div>
      <div className="p-4">
        <div className="flex items-start justify-between gap-2">
          <h3 className="font-semibold text-saferent-dark line-clamp-1 group-hover:text-saferent-forest">
            {product.title}
          </h3>
          {product.average_rating > 0 && (
            <span className="flex shrink-0 items-center gap-1 text-xs font-semibold text-saferent-dark">
              <Star className="h-3.5 w-3.5 fill-saferent-gold text-saferent-gold" />
              {Number(product.average_rating).toFixed(1)}
            </span>
          )}
        </div>
        <p className="mt-1 flex items-center gap-1 text-xs text-saferent-forest">
          <MapPin className="h-3.5 w-3.5" />
          {product.location || 'Local Pickup'}
        </p>
        <div className="mt-4 flex items-end justify-between border-t border-saferent-sage/20 pt-3">
          <div>
            <span className="text-lg font-bold text-saferent-dark">₹{product.daily_rate}</span>
            <span className="text-xs text-saferent-forest"> / day</span>
          </div>
          <span className="flex items-center gap-1 text-xs font-medium text-saferent-forest">
            <Shield className="h-3.5 w-3.5 text-saferent-gold" />
            Deposit ₹{product.deposit_amount}
          </span>
        </div>
      </div>
    </Link>
  )
}
