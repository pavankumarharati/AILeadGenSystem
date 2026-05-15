import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../AuthContext'
import { Zap, AlertCircle } from 'lucide-react'

export default function Login() {
  const { login } = useAuth()
  const nav = useNavigate()
  const [form, setForm] = useState({ email: '', password: '' })
  const [err, setErr] = useState('')
  const [loading, setLoading] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setErr('')
    setLoading(true)
    try {
      await login(form.email, form.password)
      nav('/dashboard')
    } catch (e) {
      setErr(e.response?.data?.detail || 'Login failed')
    } finally { setLoading(false) }
  }

  return (
    <div style={{ minHeight: '100vh', background: '#0a0a1a', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '2rem' }}>
      <div style={{ width: '100%', maxWidth: 420 }}>
        {/* Logo */}
        <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
          <div style={{ width: 48, height: 48, borderRadius: 12, background: 'linear-gradient(135deg,#6366f1,#4f46e5)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 1rem' }}>
            <Zap size={24} color="white" />
          </div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: '#f1f5f9' }}>Welcome back</h1>
          <p style={{ color: '#64748b', marginTop: 4 }}>Sign in to your dashboard</p>
        </div>

        <form onSubmit={submit} style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 16, padding: '2rem' }}>
          {err && (
            <div style={{ display: 'flex', gap: 8, alignItems: 'center', background: '#2d0505', border: '1px solid #7f1d1d', borderRadius: 8, padding: '0.75rem 1rem', marginBottom: '1rem', color: '#f87171', fontSize: '0.875rem' }}>
              <AlertCircle size={16} />{err}
            </div>
          )}
          <div style={{ marginBottom: '1rem' }}>
            <label style={{ display: 'block', fontSize: '0.875rem', color: '#94a3b8', marginBottom: 6 }}>Email</label>
            <input className="input" type="email" placeholder="you@example.com" value={form.email}
              onChange={e => setForm(f => ({ ...f, email: e.target.value }))} required
              style={{ background: '#0a0a1a', border: '1px solid #1a1a35', borderRadius: 8, padding: '0.7rem 1rem', color: '#f1f5f9', width: '100%', outline: 'none', fontSize: '0.95rem' }} />
          </div>
          <div style={{ marginBottom: '1.5rem' }}>
            <label style={{ display: 'block', fontSize: '0.875rem', color: '#94a3b8', marginBottom: 6 }}>Password</label>
            <input className="input" type="password" placeholder="••••••••" value={form.password}
              onChange={e => setForm(f => ({ ...f, password: e.target.value }))} required
              style={{ background: '#0a0a1a', border: '1px solid #1a1a35', borderRadius: 8, padding: '0.7rem 1rem', color: '#f1f5f9', width: '100%', outline: 'none', fontSize: '0.95rem' }} />
          </div>
          <button type="submit" disabled={loading} style={{ width: '100%', padding: '0.8rem', borderRadius: 8, background: loading ? '#3730a3' : '#6366f1', color: 'white', fontWeight: 700, border: 'none', cursor: loading ? 'not-allowed' : 'pointer', fontSize: '1rem' }}>
            {loading ? 'Signing in…' : 'Sign In'}
          </button>
          <div style={{ textAlign: 'center', marginTop: '1.5rem', fontSize: '0.875rem', color: '#64748b' }}>
            No account? <Link to="/register" style={{ color: '#818cf8', textDecoration: 'none', fontWeight: 600 }}>Sign up free</Link>
          </div>
        </form>

        {/* Demo credentials */}
        <div style={{ marginTop: '1rem', background: 'rgba(99,102,241,0.06)', border: '1px solid rgba(99,102,241,0.2)', borderRadius: 10, padding: '0.75rem 1rem', fontSize: '0.8rem', color: '#64748b', textAlign: 'center' }}>
          Demo: register at <Link to="/register" style={{ color: '#818cf8' }}>/register</Link> — free, instant
        </div>
      </div>
    </div>
  )
}
