import { ShieldCheck } from 'lucide-react'

export default function Footer() {
  return (
    <footer className="mt-16 border-t border-saferent-sage/30 bg-saferent-dark text-saferent-cream/80">
      <div className="mx-auto flex max-w-7xl flex-col items-center justify-between gap-4 px-4 py-8 text-sm sm:flex-row sm:px-6">
        <div className="flex items-center gap-2 font-semibold text-saferent-cream">
          <ShieldCheck className="h-5 w-5 text-saferent-gold" />
          <span>SafeRent – Smart Rental & Borrowing Platform</span>
        </div>
        <p className="text-saferent-sage">
          Peer-to-peer rentals with smart calendars, verified users & deposit protection.
        </p>
      </div>
    </footer>
  )
}
