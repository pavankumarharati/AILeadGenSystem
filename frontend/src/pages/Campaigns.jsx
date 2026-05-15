import { Megaphone, TrendingUp, DollarSign, MousePointer, Eye, Pause, Play } from 'lucide-react'

const CAMPAIGNS = [
  { id: 1, name: 'ScaleReach — Lead Gen', platform: 'meta', status: 'active', budget: 50, spent: 127, impressions: '48.2k', clicks: '1.4k', ctr: '2.9%', cpl: '$3.20', leads: 39 },
  { id: 2, name: 'ScaleReach — Search', platform: 'google', status: 'active', budget: 80, spent: 203, impressions: '22.1k', clicks: '890', ctr: '4.0%', cpl: '$2.80', leads: 72 },
  { id: 3, name: 'FitPro — Awareness', platform: 'tiktok', status: 'active', budget: 30, spent: 86, impressions: '120k', clicks: '2.1k', ctr: '1.7%', cpl: '$4.10', leads: 21 },
  { id: 4, name: 'FitPro — B2B Outreach', platform: 'linkedin', status: 'paused', budget: 60, spent: 44, impressions: '8.4k', clicks: '210', ctr: '2.5%', cpl: '$8.50', leads: 5 },
  { id: 5, name: 'LegalEase — Retargeting', platform: 'meta', status: 'draft', budget: 25, spent: 0, impressions: '—', clicks: '—', ctr: '—', cpl: '—', leads: 0 },
]

const PLATFORM_COLORS = { meta: '#1877f2', google: '#4285f4', tiktok: '#ff0050', linkedin: '#0077b5', twitter: '#1da1f2' }
const STATUS_MAP = { active: { bg: '#052e16', color: '#4ade80', label: 'Active' }, paused: { bg: '#2d1b00', color: '#fbbf24', label: 'Paused' }, draft: { bg: '#1a1a35', color: '#64748b', label: 'Draft' } }

export default function Campaigns() {
  const totalSpend = CAMPAIGNS.reduce((a, c) => a + c.spent, 0)
  const totalLeads = CAMPAIGNS.reduce((a, c) => a + c.leads, 0)
  const avgCPL = (totalSpend / totalLeads).toFixed(2)

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
        <div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: '#f1f5f9' }}>Campaigns</h1>
          <p style={{ color: '#64748b', marginTop: 2, fontSize: '0.9rem' }}>{CAMPAIGNS.filter(c => c.status === 'active').length} active · {CAMPAIGNS.length} total</p>
        </div>
      </div>

      {/* Stats */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: '1rem', marginBottom: '1.5rem' }}>
        {[
          { label: 'Total Spend', value: `$${totalSpend}`, icon: DollarSign, color: '#f87171' },
          { label: 'Total Leads', value: totalLeads, icon: TrendingUp, color: '#4ade80' },
          { label: 'Avg CPL', value: `$${avgCPL}`, icon: MousePointer, color: '#f59e0b' },
          { label: 'Total Impressions', value: '198k', icon: Eye, color: '#818cf8' },
        ].map(s => (
          <div key={s.label} style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 10, padding: '1rem' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
              <span style={{ fontSize: '0.75rem', color: '#64748b' }}>{s.label}</span>
              <s.icon size={16} color={s.color} />
            </div>
            <div style={{ fontSize: '1.6rem', fontWeight: 800, color: '#f1f5f9' }}>{s.value}</div>
          </div>
        ))}
      </div>

      {/* Table */}
      <div style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, overflow: 'hidden' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '2.5fr 100px 80px 80px 100px 80px 80px 80px 60px', padding: '0.75rem 1rem', borderBottom: '1px solid #1a1a35', fontSize: '0.72rem', color: '#334155', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em', gap: 8 }}>
          <span>Campaign</span><span>Platform</span><span>Status</span><span>Budget/d</span><span>Spent</span><span>Impressions</span><span>CTR</span><span>CPL</span><span>Leads</span>
        </div>
        {CAMPAIGNS.map((c, i) => {
          const st = STATUS_MAP[c.status]
          return (
            <div key={c.id} style={{ display: 'grid', gridTemplateColumns: '2.5fr 100px 80px 80px 100px 80px 80px 80px 60px', padding: '1rem', borderBottom: i < CAMPAIGNS.length - 1 ? '1px solid #0f0f20' : 'none', alignItems: 'center', gap: 8 }}>
              <div>
                <div style={{ fontWeight: 600, color: '#f1f5f9', fontSize: '0.875rem' }}>{c.name}</div>
              </div>
              <div><span style={{ fontSize: '0.72rem', fontWeight: 700, color: PLATFORM_COLORS[c.platform] || '#94a3b8', background: `${PLATFORM_COLORS[c.platform]}18` || '#1a1a35', borderRadius: 6, padding: '2px 8px', textTransform: 'capitalize' }}>{c.platform}</span></div>
              <div><span style={{ fontSize: '0.72rem', fontWeight: 700, background: st.bg, color: st.color, borderRadius: 999, padding: '2px 8px' }}>{st.label}</span></div>
              <div style={{ fontSize: '0.85rem', color: '#94a3b8' }}>${c.budget}</div>
              <div style={{ fontSize: '0.85rem', color: '#f1f5f9', fontWeight: 600 }}>${c.spent}</div>
              <div style={{ fontSize: '0.85rem', color: '#94a3b8' }}>{c.impressions}</div>
              <div style={{ fontSize: '0.85rem', color: '#94a3b8' }}>{c.ctr}</div>
              <div style={{ fontSize: '0.85rem', color: c.cpl !== '—' ? '#4ade80' : '#334155', fontWeight: c.cpl !== '—' ? 700 : 400 }}>{c.cpl}</div>
              <div style={{ fontSize: '0.875rem', fontWeight: 700, color: '#818cf8' }}>{c.leads}</div>
            </div>
          )
        })}
      </div>

      {/* ROAS note */}
      <div style={{ marginTop: '1rem', background: 'rgba(74,222,128,0.05)', border: '1px solid rgba(74,222,128,0.2)', borderRadius: 10, padding: '0.75rem 1rem', fontSize: '0.85rem', color: '#4ade80', display: 'flex', alignItems: 'center', gap: 8 }}>
        <TrendingUp size={16} />
        Blended CPL: ${avgCPL} vs industry avg $12 — <strong>3.7x better</strong>. Target: keep below $5.
      </div>
    </div>
  )
}
