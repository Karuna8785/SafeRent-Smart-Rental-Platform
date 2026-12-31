import { Link, useNavigate } from 'react-router-dom'
import { ShieldCheck, LogOut, User, LayoutDashboard, PlusCircle, Compass } from 'lucide-react'
import { useAuth } from '../context/AuthContext'

export default function Navbar() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()

  const handleLogout = () => {
    logout()
    navigate('/')
  }

  return (
    <header className="sticky top-0 z-40 border-b border-saferent-sage/30 bg-saferent-dark text-saferent-cream shadow-sm">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3 sm:px-6">
        <Link to="/" className="flex items-center gap-2 text-xl font-bold tracking-tight">
          <span className="flex h-9 w-9 items-center justify-center rounded-lg bg-saferent-gold text-saferent-dark">
            <ShieldCheck className="h-5 w-5" />
          </span>
          <span>SafeRent</span>
        </Link>

        <nav className="flex items-center gap-2 sm:gap-4 text-sm font-medium">
          <Link to="/browse" className="flex items-center gap-1.5 rounded-lg px-3 py-1.5 hover:bg-saferent-forest transition">
            <Compass className="h-4 w-4" />
            <span className="hidden sm:inline">Browse</span>
          </Link>

          {user ? (
            <>
              {(user.role === 'owner' || user.role === 'admin') && (
                <Link
                  to="/owner/new"
                  className="flex items-center gap-1.5 rounded-lg bg-saferent-gold px-3 py-1.5 text-saferent-dark font-semibold hover:bg-saferent-gold/90 transition"
                >
                  <PlusCircle className="h-4 w-4" />
                  <span className="hidden sm:inline">List Item</span>
                </Link>
              )}
              <Link
                to="/dashboard"
                className="flex items-center gap-1.5 rounded-lg px-3 py-1.5 hover:bg-saferent-forest transition"
              >
                <LayoutDashboard className="h-4 w-4" />
                <span className="hidden sm:inline">Dashboard</span>
              </Link>
              <Link
                to="/profile"
                className="flex items-center gap-1.5 rounded-lg px-3 py-1.5 hover:bg-saferent-forest transition"
              >
                <User className="h-4 w-4" />
                <span className="hidden md:inline">{user.full_name.split(' ')[0]}</span>
              </Link>
              <button
                onClick={handleLogout}
                className="flex items-center gap-1 rounded-lg px-2.5 py-1.5 text-saferent-sage hover:text-white transition"
                title="Logout"
              >
                <LogOut className="h-4 w-4" />
              </button>
            </>
          ) : (
            <>
              <Link to="/login" className="rounded-lg px-3 py-1.5 hover:bg-saferent-forest transition">
                Sign In
              </Link>
              <Link
                to="/register"
                className="rounded-lg bg-saferent-gold px-3.5 py-1.5 font-semibold text-saferent-dark hover:bg-saferent-gold/90 transition"
              >
                Get Started
              </Link>
            </>
          )}
        </nav>
      </div>
    </header>
  )
}
