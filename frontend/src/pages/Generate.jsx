import { useState, useEffect } from 'react'
import { useAuth } from '../AuthContext'
import api from '../api'
import { Rocket, Link2, FileText, Check, Loader, AlertCircle, ChevronDown, ChevronUp } from 'lucide-react'

const PLATFORMS = ['meta', 'google', 'linkedin', 'tiktok', 'instagram', 'twitter', 'pinterest', 'reddit', 'youtube']
const STEPS = ['brand_extract', 'generate_creatives', 'build_landing_page', 'launch_campaigns', 'schedule_posts']
const STEP_LABELS = { brand_extract: 'Brand Extraction', generate_creatives: 'Creative Generation', build_landing_page: 'Landing Page Build', launch_campaigns: 'Campaign Launch', schedule_posts: 'Post Scheduling' }

export default function Generate() {
  const { user } = useAuth()
  const [tab, setTab] = useState('url')
  const [form, setForm] = useState({ url: '', description: '', budget: 500, platforms: ['meta', 'google', 'linkedin', 'tiktok'] })
  const [jobId, setJobId] = useState(null)
  const [job, setJob] = useState(null)
  const [loading, setLoading] = useState(false)
  const [err, setErr] = useState('')
  const [expanded, setExpanded] = useState({})

  useEffect(() => {
    if (!jobId || job?.status === 'complete' || job?.status === 'failed') return
    const t = setInterval(async () => {
      try {
        const { data } = await api.get(`/generate/status/${jobId}`)
        setJob(data)
      } catch {}
    }, 3000)
    return () => clearInterval(t)
  }, [jobId, job?.status])

  async function submit(e) {
    e.preventDefault()
    setErr('')
    setLoading(true)
    setJob(null)
    try {
      const { data } = await api.post('/generate/', {
        url: tab === 'url' ? form.url : undefined,
        description: tab === 'desc' ? form.description : undefined,
        budget_usd: form.budget,
        platforms: form.platforms,
        owner_email: user?.email || 'user@example.com',
      })
      setJobId(data.job_id)
      setJob({ status: 'running' })
    } catch (e) {
      setErr(e.response?.data?.detail || 'Failed to start generation')
    } finally { setLoading(false) }
  }

  function togglePlatform(p) {
    setForm(f => ({ ...f, platforms: f.platforms.includes(p) ? f.platforms.filter(x => x !== p) : [...f.platforms, p] }))
  }

  const inp = { background: '#0a0a1a', border: '1px solid #1a1a35', borderRadius: 8, padding: '0.7rem 1rem', color: '#f1f5f9', width: '100%', outline: 'none', fontSize: '0.95rem', fontFamily: 'inherit' }
  const result = job?.result

  return (
    <div style={{ maxWidth: 860, margin: '0 auto' }}>
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: '#f1f5f9' }}>Generate Campaign</h1>
        <p style={{ color: '#64748b', marginTop: 4, fontSize: '0.9rem' }}>URL or description → full brand + campaigns + leads in 60s</p>
      </div>

      <form onSubmit={submit}>
        {/* Tab */}
        <div style={{ display: 'flex', gap: 4, marginBottom: '1.5rem', background: '#111128', border: '1px solid #1a1a35', borderRadius: 10, padding: 4, width: 'fit-content' }}>
          {[{ id: 'url', label: 'From URL', icon: Link2 }, { id: 'desc', label: 'From Description', icon: FileText }].map(t => (
            <button key={t.id} type="button" onClick={() => setTab(t.id)}
              style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '0.5rem 1rem', borderRadius: 7, border: 'none', background: tab === t.id ? '#6366f1' : 'transparent', color: tab === t.id ? 'white' : '#64748b', cursor: 'pointer', fontWeight: 600, fontSize: '0.875rem', fontFamily: 'inherit' }}>
              <t.icon size={14} />{t.label}
            </button>
          ))}
        </div>

        <div style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.5rem', marginBottom: '1rem' }}>
          {err && <div style={{ display: 'flex', gap: 8, alignItems: 'center', background: '#2d0505', border: '1px solid #7f1d1d', borderRadius: 8, padding: '0.75rem', marginBottom: '1rem', color: '#f87171', fontSize: '0.875rem' }}><AlertCircle size={16} />{err}</div>}

          {tab === 'url' ? (
            <div style={{ marginBottom: '1rem' }}>
              <label style={{ display: 'block', fontSize: '0.875rem', color: '#94a3b8', marginBottom: 6 }}>Business URL</label>
              <input style={inp} type="url" placeholder="https://yourbusiness.com" value={form.url} onChange={e => setForm(f => ({ ...f, url: e.target.value }))} />
            </div>
          ) : (
            <div style={{ marginBottom: '1rem' }}>
              <label style={{ display: 'block', fontSize: '0.875rem', color: '#94a3b8', marginBottom: 6 }}>Business Description</label>
              <textarea style={{ ...inp, minHeight: 100, resize: 'vertical' }} placeholder="AI email tool for SaaS companies that writes personalized cold outreach at scale..." value={form.description} onChange={e => setForm(f => ({ ...f, description: e.target.value })) } />
            </div>
          )}

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
            <div>
              <label style={{ display: 'block', fontSize: '0.875rem', color: '#94a3b8', marginBottom: 6 }}>Ad Budget (USD/month)</label>
              <input style={inp} type="number" min={100} max={100000} value={form.budget} onChange={e => setForm(f => ({ ...f, budget: +e.target.value }))} />
            </div>
            <div>
              <label style={{ display: 'block', fontSize: '0.875rem', color: '#94a3b8', marginBottom: 8 }}>Platforms</label>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                {PLATFORMS.map(p => (
                  <button key={p} type="button" onClick={() => togglePlatform(p)}
                    style={{ padding: '3px 10px', borderRadius: 999, border: `1px solid ${form.platforms.includes(p) ? '#6366f1' : '#1a1a35'}`, background: form.platforms.includes(p) ? 'rgba(99,102,241,0.15)' : 'transparent', color: form.platforms.includes(p) ? '#818cf8' : '#64748b', cursor: 'pointer', fontSize: '0.75rem', fontWeight: 600, fontFamily: 'inherit', textTransform: 'capitalize' }}>
                    {p}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        <button type="submit" disabled={loading || job?.status === 'running'}
          style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '0.8rem 2rem', borderRadius: 10, background: '#6366f1', color: 'white', fontWeight: 700, border: 'none', cursor: loading || job?.status === 'running' ? 'not-allowed' : 'pointer', fontSize: '1rem', fontFamily: 'inherit', boxShadow: '0 0 20px rgba(99,102,241,0.3)', opacity: loading || job?.status === 'running' ? 0.7 : 1 }}>
          {loading || job?.status === 'running' ? <><Loader size={16} style={{ animation: 'spin 1s linear infinite' }} />Generating…</> : <><Rocket size={16} />Launch Full Campaign</>}
        </button>
      </form>

      {/* Progress */}
      {job && (
        <div style={{ marginTop: '2rem', background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.5rem' }}>
          <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.5rem' }}>
            <h3 style={{ fontWeight: 700, color: '#f1f5f9' }}>
              {job.status === 'running' ? 'Running…' : job.status === 'complete' ? '✓ Complete' : '✗ Failed'}
            </h3>
            <span style={{ fontSize: '0.75rem', color: '#334155' }}>Job: {jobId?.slice(0, 8)}…</span>
          </div>

          {/* Steps progress */}
          <div style={{ display: 'flex', flexDirection: 'column', gap: 10, marginBottom: '1.5rem' }}>
            {STEPS.map((step, i) => {
              const completed = result?.completed_steps?.includes(step)
              const active = job.status === 'running' && !completed && (result?.completed_steps?.length || 0) === i
              return (
                <div key={step} style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
                  <div style={{ width: 28, height: 28, borderRadius: '50%', background: completed ? '#052e16' : active ? 'rgba(99,102,241,0.2)' : '#0a0a1a', border: `2px solid ${completed ? '#4ade80' : active ? '#6366f1' : '#1a1a35'}`, display: 'flex', alignItems: 'center', justifyContent: 'center', flexShrink: 0 }}>
                    {completed ? <Check size={14} color="#4ade80" /> : active ? <Loader size={14} color="#818cf8" style={{ animation: 'spin 1s linear infinite' }} /> : <span style={{ fontSize: '0.7rem', color: '#334155' }}>{i + 1}</span>}
                  </div>
                  <span style={{ fontSize: '0.875rem', color: completed ? '#4ade80' : active ? '#f1f5f9' : '#334155', fontWeight: completed || active ? 600 : 400 }}>
                    {STEP_LABELS[step]}
                  </span>
                </div>
              )
            })}
          </div>

          {/* Results */}
          {result && job.status === 'complete' && (
            <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
              {/* Brand kit */}
              {result.brand_kit?.name && (
                <ResultBlock title="Brand Kit" color="#818cf8" expanded={expanded.brand} toggle={() => setExpanded(e => ({ ...e, brand: !e.brand }))}>
                  <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 8, fontSize: '0.85rem' }}>
                    <KV k="Name" v={result.brand_kit.name} />
                    <KV k="Industry" v={result.brand_kit.industry} />
                    <KV k="Tagline" v={result.brand_kit.tagline} />
                    <KV k="CTA" v={result.brand_kit.cta_primary} />
                  </div>
                </ResultBlock>
              )}
              {/* Schedule */}
              {result.schedule?.total_posts && (
                <ResultBlock title={`${result.schedule.total_posts} Posts Scheduled`} color="#f59e0b" expanded={expanded.schedule} toggle={() => setExpanded(e => ({ ...e, schedule: !e.schedule }))}>
                  {result.schedule.schedule?.slice(0, 4).map((p, i) => (
                    <div key={i} style={{ display: 'flex', gap: 10, alignItems: 'flex-start', padding: '6px 0', borderBottom: i < 3 ? '1px solid #1a1a35' : 'none', fontSize: '0.8rem' }}>
                      <span style={{ color: '#f59e0b', fontWeight: 700, minWidth: 70 }}>{p.platform}</span>
                      <span style={{ color: '#64748b', minWidth: 130 }}>{p.scheduled_at.slice(5, 16)}</span>
                      <span style={{ color: '#94a3b8', overflow: 'hidden', textOverflow: 'ellipsis', whiteSpace: 'nowrap' }}>{p.content?.hook || p.content?.caption || p.content?.headline || '—'}</span>
                    </div>
                  ))}
                </ResultBlock>
              )}
              {/* Campaigns */}
              {result.campaigns?.total_campaigns != null && (
                <ResultBlock title={`${result.campaigns.total_campaigns} Campaigns Configured`} color="#4ade80" expanded={expanded.campaigns} toggle={() => setExpanded(e => ({ ...e, campaigns: !e.campaigns }))}>
                  {result.campaigns.launch_results?.map((c, i) => (
                    <div key={i} style={{ display: 'flex', alignItems: 'center', gap: 10, padding: '6px 0', fontSize: '0.85rem', borderBottom: '1px solid #1a1a35' }}>
                      <span style={{ color: '#4ade80', textTransform: 'capitalize', fontWeight: 700, minWidth: 80 }}>{c.platform}</span>
                      <span style={{ color: '#64748b', textTransform: 'capitalize' }}>{c.status}</span>
                    </div>
                  ))}
                </ResultBlock>
              )}
            </div>
          )}
        </div>
      )}

      <style>{`@keyframes spin { to { transform: rotate(360deg); } }`}</style>
    </div>
  )
}

function ResultBlock({ title, color, expanded, toggle, children }) {
  return (
    <div style={{ border: '1px solid #1a1a35', borderRadius: 10, overflow: 'hidden' }}>
      <button onClick={toggle} style={{ width: '100%', display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0.75rem 1rem', background: 'rgba(255,255,255,0.02)', border: 'none', cursor: 'pointer', fontFamily: 'inherit' }}>
        <span style={{ fontWeight: 700, color, fontSize: '0.875rem' }}>{title}</span>
        {expanded ? <ChevronUp size={16} color="#64748b" /> : <ChevronDown size={16} color="#64748b" />}
      </button>
      {expanded && <div style={{ padding: '0.75rem 1rem', background: '#0a0a1a' }}>{children}</div>}
    </div>
  )
}

function KV({ k, v }) {
  return v ? <div><span style={{ color: '#334155' }}>{k}: </span><span style={{ color: '#94a3b8' }}>{v}</span></div> : null
}
