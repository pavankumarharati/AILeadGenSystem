import { useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../AuthContext'
import { Rocket, Users, Megaphone, TrendingUp, ArrowRight, Clock, CheckCircle, XCircle, Zap, BarChart2 } from 'lucide-react'

const MOCK_JOBS = [
  { id: 'abc-123', brand: 'ScaleReach AI', status: 'complete', steps: 5, time: '47s', ago: '2 min ago' },
  { id: 'def-456', brand: 'FitPro App', status: 'complete', steps: 5, time: '61s', ago: '1 hr ago' },
  { id: 'ghi-789', brand: 'LegalEase SaaS', status: 'running', steps: 2, time: '—', ago: 'now' },
  { id: 'jkl-012', brand: 'FinanceFlow', status: 'failed', steps: 1, time: '8s', ago: '3 hr ago' },
]

const STATS = [
  { label: 'Campaigns Generated', value: '24', delta: '+8 this week', icon: Megaphone, color: '#6366f1' },
  { label: 'Leads Captured', value: '182', delta: '+34 this week', icon: Users, color: '#4ade80' },
  { label: 'Posts Scheduled', value: '96', delta: 'across 4 platforms', icon: BarChart2, color: '#f59e0b' },
  { label: 'Est. Reach', value: '28k', delta: 'organic + paid', icon: TrendingUp, color: '#c084fc' },
]

function StatusBadge({ status }) {
  const map = {
    complete: { bg: '#052e16', color: '#4ade80', label: 'Complete', icon: CheckCircle },
    running: { bg: '#0c1445', color: '#818cf8', label: 'Running', icon: Clock },
    failed: { bg: '#2d0505', color: '#f87171', label: 'Failed', icon: XCircle },
  }
  const s = map[status] || map.running
  return (
    <span style={{ display: 'inline-flex', alignItems: 'center', gap: 4, background: s.bg, color: s.color, borderRadius: 999, padding: '2px 10px', fontSize: '0.72rem', fontWeight: 700 }}>
      <s.icon size={11} />{s.label}
    </span>
  )
}

export default function Dashboard() {
  const { user } = useAuth()

  return (
    <div>
      {/* Header */}
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '2rem' }}>
        <div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: '#f1f5f9' }}>Dashboard</h1>
          <p style={{ color: '#64748b', marginTop: 2, fontSize: '0.9rem' }}>Welcome back{user?.email ? `, ${user.email.split('@')[0]}` : ''} 👋</p>
        </div>
        <Link to="/generate" style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '0.65rem 1.4rem', borderRadius: 10, background: '#6366f1', color: 'white', textDecoration: 'none', fontWeight: 700, fontSize: '0.9rem', boxShadow: '0 0 20px rgba(99,102,241,0.35)' }}>
          <Rocket size={16} /> New Campaign
        </Link>
      </div>

      {/* Stats */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: '1rem', marginBottom: '2rem' }}>
        {STATS.map(s => (
          <div key={s.label} style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.25rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
              <span style={{ fontSize: '0.8rem', color: '#64748b' }}>{s.label}</span>
              <div style={{ width: 32, height: 32, borderRadius: 8, background: `${s.color}18`, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
                <s.icon size={16} color={s.color} />
              </div>
            </div>
            <div style={{ fontSize: '2rem', fontWeight: 800, color: '#f1f5f9' }}>{s.value}</div>
            <div style={{ fontSize: '0.75rem', color: '#334155', marginTop: 4 }}>{s.delta}</div>
          </div>
        ))}
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: '1fr 340px', gap: '1.5rem' }}>
        {/* Recent jobs */}
        <div style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12 }}>
          <div style={{ padding: '1.25rem 1.5rem', borderBottom: '1px solid #1a1a35', display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
            <h2 style={{ fontSize: '1rem', fontWeight: 700, color: '#f1f5f9' }}>Recent Generations</h2>
            <Link to="/generate" style={{ fontSize: '0.8rem', color: '#818cf8', textDecoration: 'none', display: 'flex', alignItems: 'center', gap: 4 }}>New <ArrowRight size={12} /></Link>
          </div>
          <div>
            {MOCK_JOBS.map((job, i) => (
              <div key={job.id} style={{ padding: '1rem 1.5rem', borderBottom: i < MOCK_JOBS.length - 1 ? '1px solid #1a1a35' : 'none', display: 'flex', alignItems: 'center', gap: 12 }}>
                <div style={{ width: 36, height: 36, borderRadius: 10, background: 'rgba(99,102,241,0.1)', display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                  <Zap size={16} color="#818cf8" />
                </div>
                <div style={{ flex: 1, minWidth: 0 }}>
                  <div style={{ fontWeight: 600, color: '#f1f5f9', fontSize: '0.9rem', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{job.brand}</div>
                  <div style={{ fontSize: '0.75rem', color: '#334155', marginTop: 2 }}>{job.steps} steps · {job.time} · {job.ago}</div>
                </div>
                <StatusBadge status={job.status} />
              </div>
            ))}
          </div>
        </div>

        {/* Quick generate */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <div style={{ background: 'linear-gradient(135deg,rgba(99,102,241,0.12),rgba(139,92,246,0.08))', border: '1px solid rgba(99,102,241,0.25)', borderRadius: 12, padding: '1.5rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: '1rem' }}>
              <Rocket size={20} color="#818cf8" />
              <h3 style={{ fontWeight: 700, color: '#f1f5f9', fontSize: '0.95rem' }}>Quick Launch</h3>
            </div>
            <p style={{ color: '#64748b', fontSize: '0.85rem', marginBottom: '1rem', lineHeight: 1.5 }}>Drop in a URL or describe your business. Get brand + campaigns + leads in 60s.</p>
            <Link to="/generate" style={{ display: 'flex', alignItems: 'center', justifyContent: 'center', gap: 8, padding: '0.7rem', borderRadius: 8, background: '#6366f1', color: 'white', textDecoration: 'none', fontWeight: 600, fontSize: '0.9rem' }}>
              Launch Now <ArrowRight size={16} />
            </Link>
          </div>

          {/* Plan status */}
          <div style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.25rem' }}>
            <div style={{ fontSize: '0.8rem', color: '#64748b', marginBottom: 8 }}>Current Plan</div>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 12 }}>
              <span style={{ fontWeight: 700, color: '#f1f5f9', textTransform: 'capitalize' }}>{user?.plan || 'Starter'}</span>
              <Link to="/pricing" style={{ fontSize: '0.75rem', color: '#818cf8', textDecoration: 'none' }}>Upgrade →</Link>
            </div>
            <div style={{ background: '#0a0a1a', borderRadius: 999, height: 6, overflow: 'hidden' }}>
              <div style={{ height: '100%', width: '48%', background: 'linear-gradient(90deg,#6366f1,#8b5cf6)', borderRadius: 999 }} />
            </div>
            <div style={{ fontSize: '0.72rem', color: '#334155', marginTop: 6 }}>24 / 50 campaigns used</div>
          </div>

          {/* Platforms active */}
          <div style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.25rem' }}>
            <div style={{ fontSize: '0.8rem', color: '#64748b', marginBottom: 12 }}>Active Platforms</div>
            {['LinkedIn', 'Instagram', 'TikTok', 'Meta Ads', 'Google Ads'].map(p => (
              <div key={p} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
                <span style={{ fontSize: '0.85rem', color: '#94a3b8' }}>{p}</span>
                <div style={{ width: 8, height: 8, borderRadius: '50%', background: '#4ade80', boxShadow: '0 0 6px #4ade80' }} />
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
