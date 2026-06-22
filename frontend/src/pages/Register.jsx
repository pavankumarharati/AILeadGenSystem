import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../AuthContext'
import { Zap, AlertCircle } from 'lucide-react'

export default function Register() {
  const { register } = useAuth()
  const nav = useNavigate()
  const [form, setForm] = useState({ email: '', password: '', full_name: '' })
  const [err, setErr] = useState('')
  const [loading, setLoading] = useState(false)

  async function submit(e) {
    e.preventDefault()
    setErr('')
    if (form.password.length < 8) { setErr('Password min 8 characters'); return }
    setLoading(true)
    try {
      await register(form.email, form.password, form.full_name)
      nav('/dashboard')
    } catch (e) {
      setErr(e.response?.data?.detail || 'Registration failed')
    } finally { setLoading(false) }
  }

  const inp = { background: '#0a0a1a', border: '1px solid #1a1a35', borderRadius: 8, padding: '0.7rem 1rem', color: '#f1f5f9', width: '100%', outline: 'none', fontSize: '0.95rem' }

  return (
    <div style={{ minHeight: '100vh', background: '#0a0a1a', display: 'flex', alignItems: 'center', justifyContent: 'center', padding: '2rem' }}>
      <div style={{ width: '100%', maxWidth: 520 }}>
        <div style={{ textAlign: 'center', marginBottom: '2rem' }}>
          <div style={{ width: 48, height: 48, borderRadius: 12, background: 'linear-gradient(135deg,#6366f1,#4f46e5)', display: 'flex', alignItems: 'center', justifyContent: 'center', margin: '0 auto 1rem' }}>
            <Zap size={24} color="white" />
          </div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: '#f1f5f9' }}>Create your account</h1>
          <p style={{ color: '#64748b', marginTop: 4 }}>Start generating leads in 60 seconds</p>
        </div>

        <form onSubmit={submit} style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 16, padding: '2rem' }}>
          {err && <div style={{ display: 'flex', gap: 8, alignItems: 'center', background: '#2d0505', border: '1px solid #7f1d1d', borderRadius: 8, padding: '0.75rem', marginBottom: '1rem', color: '#f87171', fontSize: '0.875rem' }}><AlertCircle size={16} />{err}</div>}

          <div style={{ marginBottom: '1rem' }}>
            <label style={{ display: 'block', fontSize: '0.875rem', color: '#94a3b8', marginBottom: 6 }}>Full Name</label>
            <input style={inp} type="text" placeholder="Pavan Harati" value={form.full_name} onChange={e => setForm(f => ({ ...f, full_name: e.target.value }))} />
          </div>
          <div style={{ marginBottom: '1rem' }}>
            <label style={{ display: 'block', fontSize: '0.875rem', color: '#94a3b8', marginBottom: 6 }}>Email</label>
            <input style={inp} type="email" placeholder="you@company.com" value={form.email} onChange={e => setForm(f => ({ ...f, email: e.target.value }))} required />
          </div>
          <div style={{ marginBottom: '1.5rem' }}>
            <label style={{ display: 'block', fontSize: '0.875rem', color: '#94a3b8', marginBottom: 6 }}>Password</label>
            <input style={inp} type="password" placeholder="Min 8 characters" value={form.password} onChange={e => setForm(f => ({ ...f, password: e.target.value }))} required />
          </div>

          <div style={{ marginBottom: '1.5rem', background: 'rgba(99,102,241,0.08)', border: '1px solid rgba(99,102,241,0.22)', borderRadius: 10, padding: '0.8rem', color: '#94a3b8', fontSize: '0.85rem' }}>
            Accounts start on Starter. Upgrade after signup through secure Stripe checkout.
          </div>

          <button type="submit" disabled={loading} style={{ width: '100%', padding: '0.8rem', borderRadius: 8, background: loading ? '#3730a3' : '#6366f1', color: 'white', fontWeight: 700, border: 'none', cursor: loading ? 'not-allowed' : 'pointer', fontSize: '1rem' }}>
            {loading ? 'Creating account…' : 'Create Account — Free Trial'}
          </button>
          <div style={{ textAlign: 'center', marginTop: '1.5rem', fontSize: '0.875rem', color: '#64748b' }}>
            Already have an account? <Link to="/login" style={{ color: '#818cf8', textDecoration: 'none', fontWeight: 600 }}>Sign in</Link>
          </div>
        </form>
      </div>
    </div>
  )
}
