import { useAuth } from '../AuthContext'
import { Check, Zap, AlertCircle } from 'lucide-react'
import api from '../api'
import { useState } from 'react'

const PLANS = [
  {
    id: 'starter', name: 'Starter', price: 99, credits: 50, platforms: 5,
    features: ['50 AI campaigns/month', '5 platforms', 'Lead capture form', 'Post scheduler', 'Email support'],
    color: '#f59e0b',
  },
  {
    id: 'pro', name: 'Pro', price: 249, credits: 250, platforms: 10, popular: true,
    features: ['250 AI campaigns/month', 'All 10 platforms', 'Lead scraping + enrichment', 'Firecrawl URL extraction', 'Competitor analysis', 'Priority support'],
    color: '#6366f1',
  },
  {
    id: 'agency', name: 'Agency', price: 499, credits: 500, platforms: 10,
    features: ['500 AI campaigns/month', 'White-label', 'API access', 'Multi-workspace (5 clients)', 'Dedicated Slack support', 'Custom AI training'],
    color: '#8b5cf6',
  },
]

export default function Pricing() {
  const { user } = useAuth()
  const [loading, setLoading] = useState('')
  const [err, setErr] = useState('')

  async function upgrade(planId) {
    setLoading(planId)
    setErr('')
    try {
      const { data } = await api.post(`/stripe/checkout/${planId}`)
      if (data.checkout_url && !data.checkout_url.includes('not-configured')) {
        window.location.assign(data.checkout_url)
      } else {
        setErr(`Stripe not configured yet. Set STRIPE_SECRET_KEY and STRIPE_PRICE_* in .env to enable payments.`)
      }
    } catch (e) {
      setErr(e.response?.data?.detail || 'Upgrade failed')
    } finally { setLoading('') }
  }

  return (
    <div>
      {err && <div style={{ display: 'flex', gap: 8, alignItems: 'center', background: '#2d0505', border: '1px solid #7f1d1d', borderRadius: 8, padding: '0.75rem', marginBottom: '1.5rem', color: '#f87171', fontSize: '0.875rem', maxWidth: 900, margin: '0 auto 1.5rem' }}><AlertCircle size={16} />{err}</div>}
      <div style={{ textAlign: 'center', marginBottom: '2.5rem' }}>
        <h1 style={{ fontSize: '1.8rem', fontWeight: 700, color: '#f1f5f9', marginBottom: 8 }}>Choose your plan</h1>
        <p style={{ color: '#64748b' }}>vs $5,000/mo marketing agency. No contracts. Cancel anytime.</p>
        {user && <p style={{ marginTop: 8, fontSize: '0.85rem', color: '#818cf8' }}>Current plan: <strong style={{ textTransform: 'capitalize' }}>{user.plan}</strong></p>}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: '1.5rem', maxWidth: 900, margin: '0 auto' }}>
        {PLANS.map(p => {
          const isCurrent = user?.plan === p.id
          return (
            <div key={p.id} style={{ background: p.popular ? 'rgba(99,102,241,0.06)' : '#111128', border: `1px solid ${p.popular ? '#6366f1' : '#1a1a35'}`, borderRadius: 16, padding: '2rem', position: 'relative' }}>
              {p.popular && <div style={{ position: 'absolute', top: -12, left: '50%', transform: 'translateX(-50%)', background: '#6366f1', color: 'white', borderRadius: 999, padding: '3px 16px', fontSize: '0.7rem', fontWeight: 700, whiteSpace: 'nowrap' }}>MOST POPULAR</div>}
              {isCurrent && <div style={{ position: 'absolute', top: -12, right: 16, background: '#052e16', color: '#4ade80', border: '1px solid rgba(74,222,128,0.3)', borderRadius: 999, padding: '3px 12px', fontSize: '0.7rem', fontWeight: 700 }}>CURRENT</div>}

              <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: 16 }}>
                <div style={{ width: 32, height: 32, borderRadius: 8, background: `${p.color}18`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                  <Zap size={16} color={p.color} />
                </div>
                <span style={{ fontWeight: 700, color: '#f1f5f9', fontSize: '1.1rem' }}>{p.name}</span>
              </div>

              <div style={{ marginBottom: 8 }}>
                <span style={{ fontSize: '2.5rem', fontWeight: 800, color: '#f1f5f9' }}>${p.price}</span>
                <span style={{ color: '#64748b', fontSize: '0.9rem' }}>/month</span>
              </div>
              <div style={{ fontSize: '0.8rem', color: '#334155', marginBottom: '1.5rem' }}>{p.credits} AI campaigns · {p.platforms} platforms</div>

              {p.features.map(f => (
                <div key={f} style={{ display: 'flex', gap: 8, alignItems: 'flex-start', marginBottom: 10 }}>
                  <Check size={14} color="#4ade80" style={{ flexShrink: 0, marginTop: 2 }} />
                  <span style={{ fontSize: '0.85rem', color: '#94a3b8' }}>{f}</span>
                </div>
              ))}

              <button onClick={() => !isCurrent && upgrade(p.id)} disabled={loading === p.id || isCurrent}
                style={{ display: 'block', width: '100%', textAlign: 'center', marginTop: '1.5rem', padding: '0.75rem', borderRadius: 8, background: isCurrent ? '#0a0a1a' : p.popular ? '#6366f1' : 'transparent', border: isCurrent ? '1px solid #1a1a35' : p.popular ? 'none' : '1px solid #2a2a4a', color: isCurrent ? '#334155' : 'white', fontWeight: 700, fontSize: '0.9rem', cursor: isCurrent ? 'default' : 'pointer', fontFamily: 'inherit', opacity: loading === p.id ? 0.7 : 1 }}>
                {loading === p.id ? 'Loading…' : isCurrent ? 'Current Plan' : `Upgrade to ${p.name}`}
              </button>
            </div>
          )
        })}
      </div>

      {/* Compare */}
      <div style={{ maxWidth: 700, margin: '3rem auto 0', background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.5rem' }}>
        <h3 style={{ fontWeight: 700, color: '#f1f5f9', marginBottom: '1rem', textAlign: 'center' }}>vs hiring a marketing agency</h3>
        {[
          ['Agency cost', '$3,000–15,000/mo', '$99–499/mo'],
          ['Time to first campaign', '2–4 weeks', '< 60 seconds'],
          ['Platforms covered', '2–3', 'All 10'],
          ['Lead scraping', 'Manual / extra $', 'Built in'],
          ['Available 24/7', 'No', 'Yes'],
        ].map(([feat, agency, ours]) => (
          <div key={feat} style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 8, padding: '0.6rem 0', borderBottom: '1px solid #0f0f20', fontSize: '0.85rem' }}>
            <span style={{ color: '#64748b' }}>{feat}</span>
            <span style={{ color: '#334155', textDecoration: 'line-through' }}>{agency}</span>
            <span style={{ color: '#4ade80', fontWeight: 700 }}>{ours}</span>
          </div>
        ))}
      </div>
    </div>
  )
}
