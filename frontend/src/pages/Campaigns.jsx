import { useEffect, useState } from 'react'
import api from '../api'
import { Megaphone, DollarSign, MousePointer, Eye } from 'lucide-react'

const PLATFORM_COLORS = { meta: '#1877f2', google: '#4285f4', tiktok: '#ff0050', linkedin: '#0077b5', twitter: '#1da1f2', instagram: '#e1306c' }
const STATUS_MAP = { configured: { bg: '#052e16', color: '#4ade80', label: 'Configured' }, created: { bg: '#052e16', color: '#4ade80', label: 'Created' }, skipped: { bg: '#2d1b00', color: '#fbbf24', label: 'Skipped' }, draft: { bg: '#1a1a35', color: '#64748b', label: 'Draft' } }

export default function Campaigns() {
  const [campaigns, setCampaigns] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let alive = true
    api.get('/generate/list').then(({ data }) => {
      if (!alive) return
      const rows = []
      for (const job of data || []) {
        const launchResults = job.campaigns?.launch_results || []
        for (const item of launchResults) {
          const cfg = item.config || {}
          rows.push({
            id: `${job.job_id}-${rows.length}`,
            name: cfg.name || job.brand_kit?.name || 'Generated campaign',
            platform: item.platform || cfg.platform || 'unknown',
            status: item.status || 'draft',
            budget: cfg.budget_daily_usd || 0,
            objective: cfg.objective || 'LEAD_GENERATION',
            reach: cfg.estimated_reach || '-',
            cpl: cfg.estimated_cpl_usd || '-',
          })
        }
      }
      setCampaigns(rows)
    }).finally(() => { if (alive) setLoading(false) })
    return () => { alive = false }
  }, [])

  const totalBudget = campaigns.reduce((a, c) => a + Number(c.budget || 0), 0)

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
        <div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: '#f1f5f9' }}>Campaigns</h1>
          <p style={{ color: '#64748b', marginTop: 2, fontSize: '0.9rem' }}>{loading ? 'Loading' : `${campaigns.length} generated campaign configs`}</p>
        </div>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: '1rem', marginBottom: '1.5rem' }}>
        {[
          { label: 'Campaign Configs', value: campaigns.length, icon: Megaphone, color: '#818cf8' },
          { label: 'Daily Budget', value: `$${totalBudget}`, icon: DollarSign, color: '#f87171' },
          { label: 'Platforms', value: new Set(campaigns.map(c => c.platform)).size, icon: MousePointer, color: '#f59e0b' },
          { label: 'Live Spend', value: '$0', icon: Eye, color: '#4ade80' },
        ].map(s => <div key={s.label} style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 10, padding: '1rem' }}><div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}><span style={{ fontSize: '0.75rem', color: '#64748b' }}>{s.label}</span><s.icon size={16} color={s.color} /></div><div style={{ fontSize: '1.6rem', fontWeight: 800, color: '#f1f5f9' }}>{s.value}</div></div>)}
      </div>

      <div style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, overflow: 'hidden' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '2.5fr 110px 110px 120px 1fr 120px', padding: '0.75rem 1rem', borderBottom: '1px solid #1a1a35', fontSize: '0.72rem', color: '#334155', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em', gap: 8 }}>
          <span>Campaign</span><span>Platform</span><span>Status</span><span>Budget/d</span><span>Objective</span><span>Est. CPL</span>
        </div>
        {campaigns.map((c, i) => {
          const st = STATUS_MAP[c.status] || STATUS_MAP.draft
          return <div key={c.id} style={{ display: 'grid', gridTemplateColumns: '2.5fr 110px 110px 120px 1fr 120px', padding: '1rem', borderBottom: i < campaigns.length - 1 ? '1px solid #0f0f20' : 'none', alignItems: 'center', gap: 8 }}><div><div style={{ fontWeight: 600, color: '#f1f5f9', fontSize: '0.875rem' }}>{c.name}</div><div style={{ fontSize: '0.72rem', color: '#334155', marginTop: 2 }}>{c.reach} estimated reach</div></div><div><span style={{ fontSize: '0.72rem', fontWeight: 700, color: PLATFORM_COLORS[c.platform] || '#94a3b8', background: `${PLATFORM_COLORS[c.platform] || '#94a3b8'}18`, borderRadius: 6, padding: '2px 8px', textTransform: 'capitalize' }}>{c.platform}</span></div><div><span style={{ fontSize: '0.72rem', fontWeight: 700, background: st.bg, color: st.color, borderRadius: 999, padding: '2px 8px' }}>{st.label}</span></div><div style={{ fontSize: '0.85rem', color: '#94a3b8' }}>${c.budget}</div><div style={{ fontSize: '0.85rem', color: '#94a3b8' }}>{c.objective}</div><div style={{ fontSize: '0.85rem', color: '#4ade80', fontWeight: 700 }}>{c.cpl}</div></div>
        })}
        {!loading && campaigns.length === 0 && <div style={{ padding: '3rem', textAlign: 'center', color: '#64748b' }}>No campaign configs yet. Generate a campaign to populate this view.</div>}
      </div>
    </div>
  )
}
