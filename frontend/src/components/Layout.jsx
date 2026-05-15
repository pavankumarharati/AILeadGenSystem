import { NavLink, useNavigate } from 'react-router-dom'
import { useAuth } from '../AuthContext'
import { Zap, LayoutDashboard, Rocket, Users, Megaphone, Calendar, Settings, LogOut, CreditCard, ChevronRight } from 'lucide-react'

const NAV = [
  { to: '/dashboard', icon: LayoutDashboard, label: 'Dashboard' },
  { to: '/generate', icon: Rocket, label: 'Generate' },
  { to: '/leads', icon: Users, label: 'Leads' },
  { to: '/campaigns', icon: Megaphone, label: 'Campaigns' },
  { to: '/schedule', icon: Calendar, label: 'Schedule' },
  { to: '/pricing', icon: CreditCard, label: 'Upgrade' },
  { to: '/settings', icon: Settings, label: 'Settings' },
]

const PLAN_COLORS = { starter: '#f59e0b', pro: '#6366f1', agency: '#8b5cf6' }

export default function Layout({ children }) {
  const { user, logout } = useAuth()
  const nav = useNavigate()

  function handleLogout() { logout(); nav('/') }

  return (
    <div style={{ display: 'flex', minHeight: '100vh', background: '#0a0a1a' }}>
      {/* Sidebar */}
      <aside style={{ width: 220, background: '#0d0d20', borderRight: '1px solid #1a1a35', display: 'flex', flexDirection: 'column', position: 'fixed', top: 0, left: 0, bottom: 0 }}>
        {/* Logo */}
        <div style={{ padding: '1.25rem 1.25rem 1rem', borderBottom: '1px solid #1a1a35' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
            <div style={{ width: 32, height: 32, borderRadius: 8, background: 'linear-gradient(135deg,#6366f1,#4f46e5)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
              <Zap size={16} color="white" />
            </div>
            <span style={{ fontWeight: 700, fontSize: '0.95rem', color: '#f1f5f9' }}>AILeadGen</span>
          </div>
        </div>

        {/* Nav */}
        <nav style={{ flex: 1, padding: '0.75rem 0.75rem', display: 'flex', flexDirection: 'column', gap: 2 }}>
          {NAV.map(({ to, icon: Icon, label }) => (
            <NavLink key={to} to={to} style={({ isActive }) => ({
              display: 'flex', alignItems: 'center', gap: 10, padding: '0.55rem 0.75rem', borderRadius: 8,
              color: isActive ? '#818cf8' : '#64748b', textDecoration: 'none', fontSize: '0.875rem', fontWeight: isActive ? 600 : 400,
              background: isActive ? 'rgba(99,102,241,0.12)' : 'transparent', transition: 'all 0.15s',
            })}>
              <Icon size={16} />{label}
            </NavLink>
          ))}
        </nav>

        {/* User */}
        <div style={{ padding: '1rem', borderTop: '1px solid #1a1a35' }}>
          {user && (
            <div style={{ marginBottom: 8 }}>
              <div style={{ fontSize: '0.8rem', color: '#f1f5f9', fontWeight: 600, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{user.email}</div>
              <div style={{ display: 'inline-flex', alignItems: 'center', marginTop: 4, background: 'rgba(99,102,241,0.12)', border: '1px solid rgba(99,102,241,0.25)', borderRadius: 999, padding: '1px 8px' }}>
                <span style={{ fontSize: '0.7rem', color: PLAN_COLORS[user.plan] || '#818cf8', fontWeight: 700, textTransform: 'uppercase' }}>{user.plan}</span>
              </div>
            </div>
          )}
          <button onClick={handleLogout} style={{ display: 'flex', alignItems: 'center', gap: 8, width: '100%', padding: '0.5rem 0.75rem', borderRadius: 8, background: 'transparent', border: 'none', color: '#475569', cursor: 'pointer', fontSize: '0.85rem' }}>
            <LogOut size={15} /> Sign out
          </button>
        </div>
      </aside>

      {/* Main */}
      <main style={{ flex: 1, marginLeft: 220, padding: '2rem', minHeight: '100vh' }}>
        {children}
      </main>
    </div>
  )
}
