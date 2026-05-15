import { useState, useEffect } from 'react'
import api from '../api'
import { Users, Search, Filter, Download, Plus, Mail, Phone, Globe, Star, TrendingUp } from 'lucide-react'

const MOCK = [
  { id: '1', name: 'Sarah Chen', email: 'sarah@techstartup.io', company: 'TechStartup', job_title: 'VP Sales', source: 'linkedin', score: 87, status: 'mql', icp_fit: 'high', utm_campaign: 'brand' },
  { id: '2', name: 'Marcus Johnson', email: 'marcus@saasco.com', company: 'SaaSCo', job_title: 'CEO', source: 'meta_ad', score: 94, status: 'sql', icp_fit: 'high', utm_campaign: 'competitor' },
  { id: '3', name: 'Priya Patel', email: 'priya@growthlab.co', company: 'GrowthLab', job_title: 'Head of Marketing', source: 'google_ad', score: 72, status: 'qualified', icp_fit: 'medium', utm_campaign: 'search' },
  { id: '4', name: 'Tom Williams', email: 'tom@enterprise.com', company: 'Enterprise Inc', job_title: 'CRO', source: 'outreach', score: 91, status: 'contacted', icp_fit: 'high', utm_campaign: 'outreach' },
  { id: '5', name: 'Emma Davis', email: 'emma@startup.xyz', company: 'Startup XYZ', job_title: 'Founder', source: 'landing_page', score: 65, status: 'new', icp_fit: 'medium', utm_campaign: 'organic' },
  { id: '6', name: 'Raj Kumar', email: 'raj@consulting.in', company: 'KumarConsult', job_title: 'Principal', source: 'tiktok_ad', score: 58, status: 'new', icp_fit: 'low', utm_campaign: 'tiktok' },
]

const STATUS_COLORS = { new: '#334155', qualified: '#0c1445', contacted: '#2d1b00', mql: '#052e16', sql: '#1e1b4b', customer: '#052e16', lost: '#2d0505' }
const STATUS_TEXT = { new: '#94a3b8', qualified: '#818cf8', contacted: '#fbbf24', mql: '#4ade80', sql: '#6366f1', customer: '#4ade80', lost: '#f87171' }
const ICP_COLOR = { high: '#4ade80', medium: '#fbbf24', low: '#f87171' }

function ScoreBar({ score }) {
  const color = score >= 80 ? '#4ade80' : score >= 60 ? '#fbbf24' : '#f87171'
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
      <div style={{ flex: 1, height: 4, background: '#1a1a35', borderRadius: 999 }}>
        <div style={{ height: '100%', width: `${score}%`, background: color, borderRadius: 999 }} />
      </div>
      <span style={{ fontSize: '0.75rem', color, fontWeight: 700, minWidth: 24 }}>{score}</span>
    </div>
  )
}

export default function Leads() {
  const [leads, setLeads] = useState(MOCK)
  const [search, setSearch] = useState('')
  const [filterStatus, setFilterStatus] = useState('all')
  const [showCapture, setShowCapture] = useState(false)
  const [capture, setCapture] = useState({ name: '', email: '', phone: '', company: '' })
  const [capLoading, setCapLoading] = useState(false)

  const filtered = leads.filter(l =>
    (filterStatus === 'all' || l.status === filterStatus) &&
    (search === '' || [l.name, l.email, l.company].join(' ').toLowerCase().includes(search.toLowerCase()))
  )

  async function captureSubmit(e) {
    e.preventDefault()
    setCapLoading(true)
    try {
      const { data } = await api.post('/leads/capture', { ...capture, source: 'manual' })
      setLeads(prev => [{ ...capture, id: data.id, score: 50, status: 'new', source: 'manual', icp_fit: 'medium' }, ...prev])
      setCapture({ name: '', email: '', phone: '', company: '' })
      setShowCapture(false)
    } catch {} finally { setCapLoading(false) }
  }

  const inp = { background: '#0a0a1a', border: '1px solid #1a1a35', borderRadius: 8, padding: '0.6rem 0.9rem', color: '#f1f5f9', width: '100%', outline: 'none', fontSize: '0.875rem', fontFamily: 'inherit' }

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
        <div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: '#f1f5f9' }}>Leads</h1>
          <p style={{ color: '#64748b', marginTop: 2, fontSize: '0.9rem' }}>{leads.length} total · {leads.filter(l => l.icp_fit === 'high').length} high-fit</p>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          <button onClick={() => setShowCapture(true)} style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '0.6rem 1.2rem', borderRadius: 8, background: '#6366f1', color: 'white', border: 'none', cursor: 'pointer', fontWeight: 600, fontSize: '0.875rem', fontFamily: 'inherit' }}>
            <Plus size={16} /> Capture Lead
          </button>
          <button style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '0.6rem 1.2rem', borderRadius: 8, border: '1px solid #1a1a35', background: 'transparent', color: '#64748b', cursor: 'pointer', fontSize: '0.875rem', fontFamily: 'inherit' }}>
            <Download size={16} /> Export CSV
          </button>
        </div>
      </div>

      {/* Stats */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: '1rem', marginBottom: '1.5rem' }}>
        {[
          { label: 'Total Leads', value: leads.length, icon: Users, color: '#818cf8' },
          { label: 'High ICP Fit', value: leads.filter(l => l.icp_fit === 'high').length, icon: Star, color: '#4ade80' },
          { label: 'SQL Ready', value: leads.filter(l => l.status === 'sql').length, icon: TrendingUp, color: '#f59e0b' },
          { label: 'Avg Score', value: Math.round(leads.reduce((a, l) => a + l.score, 0) / leads.length), icon: Star, color: '#c084fc' },
        ].map(s => (
          <div key={s.label} style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 10, padding: '1rem', display: 'flex', alignItems: 'center', gap: 12 }}>
            <div style={{ width: 36, height: 36, borderRadius: 8, background: `${s.color}18`, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}><s.icon size={18} color={s.color} /></div>
            <div><div style={{ fontSize: '1.5rem', fontWeight: 800, color: '#f1f5f9' }}>{s.value}</div><div style={{ fontSize: '0.75rem', color: '#334155' }}>{s.label}</div></div>
          </div>
        ))}
      </div>

      {/* Filters */}
      <div style={{ display: 'flex', gap: 10, marginBottom: '1rem', alignItems: 'center' }}>
        <div style={{ position: 'relative', flex: 1, maxWidth: 320 }}>
          <Search size={16} style={{ position: 'absolute', left: 10, top: '50%', transform: 'translateY(-50%)', color: '#334155' }} />
          <input style={{ ...inp, paddingLeft: 34 }} placeholder="Search by name, email, company…" value={search} onChange={e => setSearch(e.target.value)} />
        </div>
        {['all', 'new', 'qualified', 'contacted', 'mql', 'sql'].map(s => (
          <button key={s} onClick={() => setFilterStatus(s)} style={{ padding: '5px 12px', borderRadius: 999, border: `1px solid ${filterStatus === s ? '#6366f1' : '#1a1a35'}`, background: filterStatus === s ? 'rgba(99,102,241,0.12)' : 'transparent', color: filterStatus === s ? '#818cf8' : '#64748b', cursor: 'pointer', fontSize: '0.78rem', fontWeight: 600, fontFamily: 'inherit', textTransform: 'capitalize' }}>
            {s}
          </button>
        ))}
      </div>

      {/* Table */}
      <div style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, overflow: 'hidden' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1.5fr 1fr 1fr 1fr 100px', padding: '0.75rem 1rem', borderBottom: '1px solid #1a1a35', fontSize: '0.75rem', color: '#334155', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
          <span>Lead</span><span>Company</span><span>Source</span><span>Status</span><span>ICP Fit</span><span>Score</span>
        </div>
        {filtered.map((l, i) => (
          <div key={l.id} style={{ display: 'grid', gridTemplateColumns: '2fr 1.5fr 1fr 1fr 1fr 100px', padding: '0.9rem 1rem', borderBottom: i < filtered.length - 1 ? '1px solid #0f0f20' : 'none', alignItems: 'center' }}>
            <div>
              <div style={{ fontWeight: 600, color: '#f1f5f9', fontSize: '0.875rem' }}>{l.name}</div>
              <div style={{ fontSize: '0.75rem', color: '#334155', display: 'flex', alignItems: 'center', gap: 4, marginTop: 2 }}>
                <Mail size={10} />{l.email}
              </div>
              <div style={{ fontSize: '0.72rem', color: '#1e293b', marginTop: 1 }}>{l.job_title}</div>
            </div>
            <div style={{ fontSize: '0.875rem', color: '#94a3b8' }}>{l.company}</div>
            <div><span style={{ fontSize: '0.75rem', color: '#64748b', background: '#0a0a1a', borderRadius: 6, padding: '2px 8px', textTransform: 'capitalize' }}>{l.source?.replace('_', ' ')}</span></div>
            <div><span style={{ fontSize: '0.72rem', fontWeight: 700, background: STATUS_COLORS[l.status] || '#1a1a35', color: STATUS_TEXT[l.status] || '#94a3b8', borderRadius: 999, padding: '2px 10px', textTransform: 'uppercase' }}>{l.status}</span></div>
            <div><span style={{ fontSize: '0.75rem', fontWeight: 700, color: ICP_COLOR[l.icp_fit] || '#94a3b8', textTransform: 'capitalize' }}>{l.icp_fit}</span></div>
            <ScoreBar score={l.score} />
          </div>
        ))}
        {filtered.length === 0 && <div style={{ padding: '3rem', textAlign: 'center', color: '#334155' }}>No leads found</div>}
      </div>

      {/* Capture modal */}
      {showCapture && (
        <div style={{ position: 'fixed', inset: 0, background: 'rgba(0,0,0,0.7)', display: 'flex', alignItems: 'center', justifyContent: 'center', zIndex: 100, padding: '1rem' }}>
          <div style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 16, padding: '2rem', width: '100%', maxWidth: 440 }}>
            <h3 style={{ fontWeight: 700, color: '#f1f5f9', marginBottom: '1.5rem' }}>Capture Lead</h3>
            <form onSubmit={captureSubmit}>
              {['name', 'email', 'company', 'phone'].map(field => (
                <div key={field} style={{ marginBottom: '1rem' }}>
                  <label style={{ display: 'block', fontSize: '0.8rem', color: '#64748b', marginBottom: 5, textTransform: 'capitalize' }}>{field}</label>
                  <input style={inp} type={field === 'email' ? 'email' : 'text'} value={capture[field]} onChange={e => setCapture(c => ({ ...c, [field]: e.target.value }))} required={field !== 'phone'} />
                </div>
              ))}
              <div style={{ display: 'flex', gap: 10, marginTop: '1.5rem' }}>
                <button type="submit" disabled={capLoading} style={{ flex: 1, padding: '0.7rem', borderRadius: 8, background: '#6366f1', color: 'white', border: 'none', cursor: 'pointer', fontWeight: 700, fontFamily: 'inherit' }}>
                  {capLoading ? 'Saving…' : 'Save Lead'}
                </button>
                <button type="button" onClick={() => setShowCapture(false)} style={{ padding: '0.7rem 1.2rem', borderRadius: 8, border: '1px solid #1a1a35', background: 'transparent', color: '#64748b', cursor: 'pointer', fontFamily: 'inherit' }}>Cancel</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  )
}
