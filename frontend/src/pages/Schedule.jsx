import { Calendar, Clock } from 'lucide-react'

const PLATFORM_ICONS = { linkedin: '🔵', instagram: '📸', tiktok: '🎵', twitter: '🐦', facebook: '👤', youtube: '▶️', pinterest: '📌', reddit: '🔴' }

const POSTS = [
  { id: 1, platform: 'linkedin', scheduled_at: '2026-05-12T10:00:00', status: 'posted', hook: 'Stop losing leads to manual outreach.', body: 'Here is why AI-powered outreach converts 3x better...', variant: 'A' },
  { id: 2, platform: 'instagram', scheduled_at: '2026-05-13T19:00:00', status: 'scheduled', caption: 'AI does the marketing while you sleep 🤖', variant: 'A' },
  { id: 3, platform: 'linkedin', scheduled_at: '2026-05-14T09:00:00', status: 'scheduled', hook: '3x your SaaS pipeline with AI.', body: 'Inconsistent outreach = empty pipeline...', variant: 'B' },
  { id: 4, platform: 'tiktok', scheduled_at: '2026-05-15T19:00:00', status: 'scheduled', caption: 'How we generated 47 leads in 24 hours using AI 👀', variant: 'A' },
  { id: 5, platform: 'twitter', scheduled_at: '2026-05-16T09:00:00', status: 'scheduled', hook: 'Your competitor is using AI to steal your leads.', variant: 'A' },
  { id: 6, platform: 'instagram', scheduled_at: '2026-05-18T19:00:00', status: 'scheduled', caption: 'Behind the scenes: our AI generates 50 campaign ideas in 60 seconds', variant: 'B' },
  { id: 7, platform: 'linkedin', scheduled_at: '2026-05-20T09:00:00', status: 'scheduled', hook: 'We analyzed 1000 cold emails. Here is what actually works.', variant: 'A' },
  { id: 8, platform: 'tiktok', scheduled_at: '2026-05-22T19:00:00', status: 'scheduled', caption: 'POV: Your AI just booked 5 sales calls while you slept', variant: 'B' },
]

const STATUS_MAP = { posted: { color: '#4ade80', bg: '#052e16', label: 'Posted' }, scheduled: { color: '#818cf8', bg: '#0c1445', label: 'Scheduled' }, failed: { color: '#f87171', bg: '#2d0505', label: 'Failed' } }

function fmtDate(dt) {
  const d = new Date(dt)
  return d.toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' })
}
function fmtTime(dt) {
  return new Date(dt).toLocaleTimeString('en-US', { hour: '2-digit', minute: '2-digit' })
}

export default function Schedule() {
  const byDate = {}
  POSTS.forEach(p => {
    const d = p.scheduled_at.slice(0, 10)
    if (!byDate[d]) byDate[d] = []
    byDate[d].push(p)
  })

  const platformCounts = {}
  POSTS.forEach(p => { platformCounts[p.platform] = (platformCounts[p.platform] || 0) + 1 })

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
        <div>
          <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: '#f1f5f9' }}>Post Schedule</h1>
          <p style={{ color: '#64748b', marginTop: 2, fontSize: '0.9rem' }}>{POSTS.length} posts · {POSTS.filter(p => p.status === 'scheduled').length} upcoming</p>
        </div>
      </div>

      {/* Platform breakdown */}
      <div style={{ display: 'flex', gap: '1rem', marginBottom: '1.5rem', flexWrap: 'wrap' }}>
        {Object.entries(platformCounts).map(([plat, count]) => (
          <div key={plat} style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 10, padding: '0.6rem 1rem', display: 'flex', alignItems: 'center', gap: 8 }}>
            <span style={{ fontSize: '1.1rem' }}>{PLATFORM_ICONS[plat] || '📱'}</span>
            <div>
              <div style={{ fontSize: '0.8rem', fontWeight: 700, color: '#f1f5f9', textTransform: 'capitalize' }}>{plat}</div>
              <div style={{ fontSize: '0.7rem', color: '#334155' }}>{count} posts</div>
            </div>
          </div>
        ))}
      </div>

      {/* Timeline */}
      <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
        {Object.entries(byDate).sort().map(([date, posts]) => (
          <div key={date}>
            <div style={{ display: 'flex', alignItems: 'center', gap: 10, marginBottom: '0.75rem' }}>
              <Calendar size={14} color="#64748b" />
              <span style={{ fontSize: '0.8rem', color: '#64748b', fontWeight: 700 }}>{fmtDate(date)}</span>
              <div style={{ flex: 1, height: 1, background: '#1a1a35' }} />
            </div>
            <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              {posts.map(post => {
                const st = STATUS_MAP[post.status]
                const content = post.hook || post.caption || ''
                return (
                  <div key={post.id} style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 10, padding: '1rem', display: 'flex', gap: 12, alignItems: 'flex-start' }}>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 6, minWidth: 130 }}>
                      <span style={{ fontSize: '1.2rem' }}>{PLATFORM_ICONS[post.platform] || '📱'}</span>
                      <div>
                        <div style={{ fontSize: '0.78rem', fontWeight: 700, color: '#94a3b8', textTransform: 'capitalize' }}>{post.platform}</div>
                        <div style={{ fontSize: '0.72rem', color: '#334155', display: 'flex', alignItems: 'center', gap: 3 }}>
                          <Clock size={10} />{fmtTime(post.scheduled_at)}
                        </div>
                      </div>
                    </div>
                    <div style={{ flex: 1, minWidth: 0 }}>
                      <div style={{ fontSize: '0.875rem', color: '#e2e8f0', fontWeight: 500, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{content}</div>
                      {post.body && <div style={{ fontSize: '0.78rem', color: '#334155', marginTop: 3, overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{post.body}</div>}
                    </div>
                    <div style={{ display: 'flex', alignItems: 'center', gap: 8, flexShrink: 0 }}>
                      <span style={{ fontSize: '0.65rem', color: '#334155', background: '#0a0a1a', borderRadius: 4, padding: '1px 6px', fontWeight: 700 }}>v{post.variant}</span>
                      <span style={{ fontSize: '0.7rem', fontWeight: 700, background: st.bg, color: st.color, borderRadius: 999, padding: '2px 8px' }}>{st.label}</span>
                    </div>
                  </div>
                )
              })}
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
