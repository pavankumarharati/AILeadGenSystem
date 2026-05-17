import { useState, useEffect, useRef } from 'react'
import { useAuth } from '../AuthContext'
import api from '../api'
import {
  Rocket, Link2, FileText, Check, Loader, AlertCircle,
  ExternalLink, RefreshCw, Zap, Target, Calendar, Globe,
  Users, Palette, MessageSquare, TrendingUp, Layout, ChevronRight
} from 'lucide-react'

const PLATFORMS = ['meta', 'google', 'linkedin', 'tiktok', 'instagram', 'twitter', 'pinterest', 'reddit', 'youtube']

const STEPS = [
  { key: 'brand_extract',       label: 'Brand Extraction',    icon: '🔍', desc: 'Scraping site & extracting brand identity, colors, voice, audience...' },
  { key: 'generate_creatives',  label: 'Creative Generation', icon: '✍️', desc: 'Writing social posts, ad copy, A/B variants & video scripts...' },
  { key: 'generate_images',     label: 'Image Generation',    icon: '🎨', desc: 'Generating brand-consistent visuals via FLUX.1 (fixed seed for consistency)...' },
  { key: 'build_landing_page',  label: 'Landing Page Build',  icon: '🏗️', desc: 'Building conversion page with Stripe checkout & lead capture...' },
  { key: 'launch_campaigns',    label: 'Campaign Launch',     icon: '🚀', desc: 'Configuring Meta, Google, LinkedIn & TikTok campaign structures...' },
  { key: 'schedule_posts',      label: 'Post Scheduling',     icon: '📅', desc: 'Scheduling posts at optimal engagement times per platform...' },
]

const PLATFORM_ICONS = { meta:'📘', google:'🔍', linkedin:'💼', tiktok:'🎵', instagram:'📸', twitter:'🐦', pinterest:'📌', reddit:'🤘', youtube:'▶️' }

// ── Styles ────────────────────────────────────────────────────────────────
const dark = { bg: '#0a0a1a', card: '#111128', border: '#1a1a35', muted: '#334155', text: '#f1f5f9', sub: '#94a3b8', accent: '#6366f1', green: '#4ade80', red: '#f87171', amber: '#f59e0b' }

const inp = { background: dark.bg, border: `1px solid ${dark.border}`, borderRadius: 8, padding: '0.7rem 1rem', color: dark.text, width: '100%', outline: 'none', fontSize: '0.95rem', fontFamily: 'inherit' }

const card = (extra = {}) => ({ background: dark.card, border: `1px solid ${dark.border}`, borderRadius: 12, padding: '1.25rem', ...extra })

const chip = (active) => ({
  padding: '3px 10px', borderRadius: 999, fontFamily: 'inherit', fontSize: '0.75rem', fontWeight: 600, cursor: 'pointer',
  border: `1px solid ${active ? dark.accent : dark.border}`,
  background: active ? 'rgba(99,102,241,0.15)' : 'transparent',
  color: active ? '#818cf8' : dark.muted,
  textTransform: 'capitalize',
})

// ── Main component ────────────────────────────────────────────────────────
export default function Generate() {
  const { user } = useAuth()
  const [tab, setTab] = useState('url')
  const [form, setForm] = useState({ url: '', description: '', budget: 500, platforms: ['meta', 'google', 'linkedin', 'tiktok'] })
  const [jobId, setJobId] = useState(null)
  const [job, setJob] = useState(null)
  const [loading, setLoading] = useState(false)
  const [err, setErr] = useState('')
  const [resultTab, setResultTab] = useState('brand')
  const prevStatus = useRef(null)

  // ── Polling ──────────────────────────────────────────────────────────────
  useEffect(() => {
    if (!jobId || job?.status === 'complete' || job?.status === 'failed') return
    const t = setInterval(async () => {
      try {
        const { data } = await api.get(`/generate/status/${jobId}`)
        setJob(data)
        if (data.status === 'complete' && prevStatus.current !== 'complete') {
          setResultTab('brand')
        }
        prevStatus.current = data.status
      } catch (e) {
        if (e.response?.status === 404) {
          setJob({ status: 'failed', completed_steps: [], errors: ['Job not found — server may have restarted.'] })
          setErr('Job lost on server restart. Submit again.')
        }
      }
    }, 2500)
    return () => clearInterval(t)
  }, [jobId, job?.status])

  async function submit(e) {
    e.preventDefault()
    setErr('')
    setLoading(true)
    setJob(null)
    setJobId(null)
    prevStatus.current = null
    try {
      const { data } = await api.post('/generate/', {
        url: tab === 'url' ? form.url : undefined,
        description: tab === 'desc' ? form.description : undefined,
        budget_usd: form.budget,
        platforms: form.platforms,
        owner_email: user?.email,
      })
      setJobId(data.job_id)
      setJob({ status: 'running', completed_steps: [], current_step: 'brand_extract' })
    } catch (e) {
      setErr(e.response?.data?.detail || 'Failed to start — check backend is running')
    } finally {
      setLoading(false)
    }
  }

  function togglePlatform(p) {
    setForm(f => ({ ...f, platforms: f.platforms.includes(p) ? f.platforms.filter(x => x !== p) : [...f.platforms, p] }))
  }

  const isRunning = job?.status === 'running' || job?.status === 'retrying'
  const isDone = job?.status === 'complete'
  const isFailed = job?.status === 'failed'

  return (
    <div style={{ maxWidth: 960, margin: '0 auto' }}>
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: dark.text }}>Generate Campaign</h1>
        <p style={{ color: dark.sub, marginTop: 4, fontSize: '0.9rem' }}>One URL → brand kit + creatives + landing page + campaigns + scheduled posts</p>
      </div>

      {/* ── Form ── */}
      <form onSubmit={submit}>
        <div style={{ display: 'flex', gap: 4, marginBottom: '1.5rem', background: '#111128', border: `1px solid ${dark.border}`, borderRadius: 10, padding: 4, width: 'fit-content' }}>
          {[{ id: 'url', label: 'From URL', Icon: Link2 }, { id: 'desc', label: 'From Description', Icon: FileText }].map(t => (
            <button key={t.id} type="button" onClick={() => setTab(t.id)}
              style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '0.5rem 1rem', borderRadius: 7, border: 'none', background: tab === t.id ? dark.accent : 'transparent', color: tab === t.id ? 'white' : dark.muted, cursor: 'pointer', fontWeight: 600, fontSize: '0.875rem', fontFamily: 'inherit' }}>
              <t.Icon size={14} />{t.label}
            </button>
          ))}
        </div>

        <div style={card({ marginBottom: '1rem' })}>
          {err && <div style={{ display: 'flex', gap: 8, alignItems: 'center', background: '#2d0505', border: '1px solid #7f1d1d', borderRadius: 8, padding: '0.75rem', marginBottom: '1rem', color: dark.red, fontSize: '0.875rem' }}><AlertCircle size={16} />{err}</div>}

          {tab === 'url' ? (
            <div style={{ marginBottom: '1rem' }}>
              <label style={{ display: 'block', fontSize: '0.875rem', color: dark.sub, marginBottom: 6 }}>Business URL</label>
              <input style={inp} type="url" placeholder="https://yourbusiness.com" value={form.url} onChange={e => setForm(f => ({ ...f, url: e.target.value }))} />
            </div>
          ) : (
            <div style={{ marginBottom: '1rem' }}>
              <label style={{ display: 'block', fontSize: '0.875rem', color: dark.sub, marginBottom: 6 }}>Business Description</label>
              <textarea style={{ ...inp, minHeight: 100, resize: 'vertical' }} placeholder="AI email tool for SaaS companies..." value={form.description} onChange={e => setForm(f => ({ ...f, description: e.target.value }))} />
            </div>
          )}

          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
            <div>
              <label style={{ display: 'block', fontSize: '0.875rem', color: dark.sub, marginBottom: 6 }}>Ad Budget (USD/month)</label>
              <input style={inp} type="number" min={100} max={100000} value={form.budget} onChange={e => setForm(f => ({ ...f, budget: +e.target.value }))} />
            </div>
            <div>
              <label style={{ display: 'block', fontSize: '0.875rem', color: dark.sub, marginBottom: 8 }}>Platforms</label>
              <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6 }}>
                {PLATFORMS.map(p => (
                  <button key={p} type="button" onClick={() => togglePlatform(p)} style={chip(form.platforms.includes(p))}>
                    {PLATFORM_ICONS[p]} {p}
                  </button>
                ))}
              </div>
            </div>
          </div>
        </div>

        <button type="submit" disabled={loading || isRunning}
          style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '0.8rem 2rem', borderRadius: 10, background: dark.accent, color: 'white', fontWeight: 700, border: 'none', cursor: loading || isRunning ? 'not-allowed' : 'pointer', fontSize: '1rem', fontFamily: 'inherit', boxShadow: '0 0 20px rgba(99,102,241,0.3)', opacity: loading || isRunning ? 0.7 : 1 }}>
          {loading ? <><Spin />Launching…</> : isRunning ? <><Spin />Running…</> : <><Rocket size={16} />Launch Full Campaign</>}
        </button>
      </form>

      {/* ── Progress Panel ── */}
      {job && (
        <div style={{ marginTop: '2rem', ...card() }}>
          <StatusHeader job={job} jobId={jobId} />
          <StepProgress job={job} />
          {(isRunning || isDone) && job.retry_count && job.retry_count !== '0' && (
            <div style={{ display: 'flex', alignItems: 'center', gap: 6, marginTop: '0.75rem', padding: '0.5rem 0.75rem', background: 'rgba(245,158,11,0.08)', border: `1px solid rgba(245,158,11,0.2)`, borderRadius: 8, fontSize: '0.8rem', color: dark.amber }}>
              <RefreshCw size={13} />Self-healed: retried {job.retry_count} time{job.retry_count !== '1' ? 's' : ''} and recovered successfully
            </div>
          )}
          {job.errors?.length > 0 && isFailed && (
            <div style={{ marginTop: '0.75rem', padding: '0.75rem', background: '#2d0505', border: `1px solid #7f1d1d`, borderRadius: 8, fontSize: '0.8rem', color: dark.red }}>
              {job.errors.map((e, i) => <div key={i}>{e}</div>)}
            </div>
          )}
        </div>
      )}

      {/* ── Results ── */}
      {isDone && job && (
        <div style={{ marginTop: '1.5rem' }}>
          <ResultTabs tab={resultTab} setTab={setResultTab} job={job} />
          <div style={{ marginTop: '1rem' }}>
            {resultTab === 'brand'    && <BrandKitPanel kit={job.brand_kit} images={job.creatives?.images} />}
            {resultTab === 'creative' && <CreativesPanel creatives={job.creatives} />}
            {resultTab === 'landing'  && <LandingPagePanel jobId={jobId} landing={job.landing_page} />}
            {resultTab === 'campaigns'&& <CampaignsPanel campaigns={job.campaigns} budget={job.budget_usd} />}
            {resultTab === 'schedule' && <SchedulePanel schedule={job.schedule} />}
          </div>
        </div>
      )}

      <style>{`@keyframes spin{to{transform:rotate(360deg)}} @keyframes pulse{0%,100%{opacity:1}50%{opacity:0.5}}`}</style>
    </div>
  )
}

// ── Sub-components ────────────────────────────────────────────────────────

function Spin() {
  return <Loader size={16} style={{ animation: 'spin 1s linear infinite' }} />
}

function StatusHeader({ job, jobId }) {
  const { status, retry_count } = job
  const colors = { running: dark.accent, retrying: dark.amber, complete: dark.green, failed: dark.red }
  const labels = { running: '● Running', retrying: '↻ Self-healing…', complete: '✓ Complete', failed: '✗ Failed' }
  return (
    <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1.25rem' }}>
      <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
        <span style={{ fontWeight: 700, color: colors[status] || dark.text, fontSize: '1rem' }}>{labels[status] || status}</span>
        {status === 'retrying' && <span style={{ fontSize: '0.78rem', color: dark.amber }}>attempt {retry_count}/3</span>}
      </div>
      <span style={{ fontSize: '0.72rem', color: dark.muted, fontFamily: 'monospace' }}>job: {jobId?.slice(0, 8)}</span>
    </div>
  )
}

function StepProgress({ job }) {
  const completedSteps = job?.completed_steps || []
  const currentStep = job?.current_step
  const isRunning = job?.status === 'running' || job?.status === 'retrying'

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
      {STEPS.map((step, i) => {
        const done = completedSteps.includes(step.key)
        const active = isRunning && !done && currentStep === step.key
        const pending = !done && !active

        return (
          <div key={step.key} style={{ display: 'flex', alignItems: 'flex-start', gap: 12 }}>
            <div style={{ width: 32, height: 32, borderRadius: '50%', flexShrink: 0, display: 'flex', alignItems: 'center', justifyContent: 'center', fontSize: '0.8rem', background: done ? 'rgba(74,222,128,0.1)' : active ? 'rgba(99,102,241,0.15)' : dark.bg, border: `2px solid ${done ? dark.green : active ? dark.accent : dark.border}` }}>
              {done ? <Check size={14} color={dark.green} /> : active ? <Spin /> : <span style={{ color: dark.muted }}>{i + 1}</span>}
            </div>
            <div style={{ flex: 1, paddingTop: 6 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 6 }}>
                <span style={{ fontSize: '0.875rem', fontWeight: done || active ? 600 : 400, color: done ? dark.green : active ? dark.text : dark.muted }}>
                  {step.icon} {step.label}
                </span>
                {done && <span style={{ fontSize: '0.7rem', color: dark.green, fontWeight: 600 }}>DONE</span>}
              </div>
              {active && (
                <div style={{ fontSize: '0.78rem', color: '#818cf8', marginTop: 2, animation: 'pulse 2s infinite' }}>
                  {step.desc}
                </div>
              )}
            </div>
          </div>
        )
      })}
    </div>
  )
}

function ResultTabs({ tab, setTab, job }) {
  const tabs = [
    { id: 'brand',    label: 'Brand Kit',     icon: Palette,       check: job?.brand_kit?.name },
    { id: 'creative', label: 'Creatives',     icon: MessageSquare, check: job?.creatives?.social_posts },
    { id: 'landing',  label: 'Landing Page',  icon: Layout,        check: job?.landing_page?.html },
    { id: 'campaigns',label: 'Campaigns',     icon: Target,        check: job?.campaigns?.total_campaigns },
    { id: 'schedule', label: 'Schedule',      icon: Calendar,      check: job?.schedule?.total_posts },
  ]

  return (
    <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap', background: dark.card, border: `1px solid ${dark.border}`, borderRadius: 12, padding: 6 }}>
      {tabs.map(t => (
        <button key={t.id} type="button" onClick={() => setTab(t.id)}
          style={{ display: 'flex', alignItems: 'center', gap: 6, padding: '0.5rem 1rem', borderRadius: 8, border: 'none', background: tab === t.id ? dark.accent : 'transparent', color: tab === t.id ? 'white' : t.check ? dark.sub : dark.muted, cursor: 'pointer', fontWeight: 600, fontSize: '0.8rem', fontFamily: 'inherit', position: 'relative' }}>
          <t.icon size={13} />{t.label}
          {t.check && tab !== t.id && <span style={{ width: 6, height: 6, borderRadius: '50%', background: dark.green, position: 'absolute', top: 4, right: 4 }} />}
        </button>
      ))}
    </div>
  )
}

// ── Brand Kit ────────────────────────────────────────────────────────────
function BrandKitPanel({ kit, images }) {
  if (!kit?.name) return <Empty msg="Brand kit not generated yet" />
  const heroUrl = images?.brand_hero
  return (
    <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
      {/* Hero image */}
      {heroUrl && (
        <div style={{ gridColumn: '1/-1', borderRadius: 12, overflow: 'hidden', maxHeight: 260, border: `1px solid ${dark.border}` }}>
          <img src={heroUrl} alt="Brand hero" style={{ width: '100%', height: 260, objectFit: 'cover', display: 'block' }} />
        </div>
      )}

      {/* Identity */}
      <div style={card({ gridColumn: '1/-1' })}>
        <SectionHead icon={<Globe size={15} />} title="Brand Identity" />
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: '1rem', marginTop: '1rem' }}>
          <KV label="Name" value={kit.name} large />
          <KV label="Industry" value={kit.industry} />
          <KV label="Tagline" value={kit.tagline} />
          <div style={{ gridColumn: '1/-1' }}><KV label="Value Proposition" value={kit.value_proposition} /></div>
        </div>
      </div>

      {/* Colors */}
      <div style={card()}>
        <SectionHead icon={<Palette size={15} />} title="Brand Colors" />
        <div style={{ display: 'flex', gap: 8, marginTop: '1rem', flexWrap: 'wrap' }}>
          {Object.entries(kit.colors || {}).map(([name, hex]) => (
            <div key={name} style={{ textAlign: 'center' }}>
              <div style={{ width: 44, height: 44, borderRadius: 10, background: hex, border: `2px solid ${dark.border}`, margin: '0 auto 4px' }} />
              <div style={{ fontSize: '0.65rem', color: dark.sub, textTransform: 'capitalize' }}>{name}</div>
              <div style={{ fontSize: '0.65rem', color: dark.muted, fontFamily: 'monospace' }}>{hex}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Voice */}
      <div style={card()}>
        <SectionHead icon={<MessageSquare size={15} />} title="Brand Voice" />
        <div style={{ marginTop: '1rem' }}>
          <KV label="Tone" value={kit.brand_voice?.tone} />
          <div style={{ marginTop: 8 }}>
            <div style={{ fontSize: '0.75rem', color: dark.sub, marginBottom: 4 }}>Adjectives</div>
            <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap' }}>
              {kit.brand_voice?.adjectives?.map(a => <Tag key={a} color={dark.accent}>{a}</Tag>)}
            </div>
          </div>
          {kit.brand_voice?.avoid?.length > 0 && (
            <div style={{ marginTop: 8 }}>
              <div style={{ fontSize: '0.75rem', color: dark.sub, marginBottom: 4 }}>Avoid</div>
              <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap' }}>
                {kit.brand_voice?.avoid?.map(a => <Tag key={a} color={dark.red}>{a}</Tag>)}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Audience */}
      <div style={card()}>
        <SectionHead icon={<Users size={15} />} title="Target Audience" />
        <div style={{ marginTop: '1rem' }}>
          <KV label="Demographics" value={kit.target_audience?.demographics} />
          <div style={{ marginTop: 8 }}>
            <div style={{ fontSize: '0.75rem', color: dark.sub, marginBottom: 4 }}>Pain Points</div>
            {kit.target_audience?.pain_points?.map((p, i) => (
              <div key={i} style={{ display: 'flex', gap: 6, alignItems: 'flex-start', marginBottom: 4, fontSize: '0.8rem', color: dark.sub }}>
                <span style={{ color: dark.amber, marginTop: 2 }}>▸</span>{p}
              </div>
            ))}
          </div>
          {kit.target_audience?.job_titles?.length > 0 && (
            <div style={{ marginTop: 8 }}>
              <div style={{ fontSize: '0.75rem', color: dark.sub, marginBottom: 4 }}>Job Titles</div>
              <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap' }}>
                {kit.target_audience?.job_titles?.map(t => <Tag key={t} color="#06b6d4">{t}</Tag>)}
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Differentiators */}
      <div style={card()}>
        <SectionHead icon={<Zap size={15} />} title="Differentiators" />
        <div style={{ marginTop: '1rem' }}>
          {kit.unique_differentiators?.map((d, i) => (
            <div key={i} style={{ display: 'flex', gap: 8, marginBottom: 8, fontSize: '0.82rem', color: dark.sub }}>
              <span style={{ color: dark.green, fontWeight: 700, flexShrink: 0 }}>✓</span>{d}
            </div>
          ))}
        </div>
      </div>

      {/* CTAs */}
      <div style={card()}>
        <SectionHead icon={<TrendingUp size={15} />} title="CTAs & Products" />
        <div style={{ marginTop: '1rem' }}>
          <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', marginBottom: '1rem' }}>
            {kit.cta_primary && <div style={{ padding: '8px 16px', background: dark.accent, color: 'white', borderRadius: 8, fontSize: '0.85rem', fontWeight: 700 }}>{kit.cta_primary}</div>}
            {kit.cta_secondary && <div style={{ padding: '8px 16px', background: 'transparent', color: dark.accent, border: `1px solid ${dark.accent}`, borderRadius: 8, fontSize: '0.85rem', fontWeight: 700 }}>{kit.cta_secondary}</div>}
          </div>
          {kit.products_services?.map((p, i) => (
            <div key={i} style={{ padding: '8px', background: dark.bg, borderRadius: 8, marginBottom: 6 }}>
              <div style={{ fontSize: '0.82rem', color: dark.text, fontWeight: 600 }}>{p.name} {p.price && <span style={{ color: dark.green }}>— {p.price}</span>}</div>
              {p.description && <div style={{ fontSize: '0.78rem', color: dark.sub, marginTop: 2 }}>{p.description}</div>}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

// ── Creatives ─────────────────────────────────────────────────────────────
function CreativesPanel({ creatives }) {
  const [platform, setPlatform] = useState(null)
  const [adPlatform, setAdPlatform] = useState(null)
  const social = creatives?.social_posts || {}
  const ads = creatives?.ad_creatives || {}
  const socialPlatforms = Object.keys(social)
  const adPlatforms = Object.keys(ads)

  useEffect(() => {
    if (!platform && socialPlatforms.length) setPlatform(socialPlatforms[0])
    if (!adPlatform && adPlatforms.length) setAdPlatform(adPlatforms[0])
  }, [])

  if (!creatives) return <Empty msg="Creatives not generated yet" />

  const posts = social[platform] || []
  const adCreatives = ads[adPlatform] || []
  const images = creatives.images || {}

  const IMAGE_LABELS = { brand_hero: 'Brand Hero', meta_ad: 'Meta / Instagram Ad', linkedin_banner: 'LinkedIn Banner', tiktok_vertical: 'TikTok Vertical' }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
      {/* Generated Images */}
      {Object.keys(images).length > 0 && (
        <div style={card()}>
          <SectionHead icon={<Palette size={15} />} title="AI-Generated Brand Visuals (FLUX.1-schnell · fixed seed)" />
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(200px, 1fr))', gap: '1rem', marginTop: '1rem' }}>
            {Object.entries(images).map(([key, url]) => (
              <div key={key} style={{ borderRadius: 10, overflow: 'hidden', border: `1px solid ${dark.border}` }}>
                <img src={url} alt={IMAGE_LABELS[key] || key}
                  style={{ width: '100%', display: 'block', objectFit: 'cover', aspectRatio: key === 'linkedin_banner' ? '16/9' : key === 'tiktok_vertical' ? '9/16' : '1/1' }} />
                <div style={{ padding: '6px 10px', fontSize: '0.72rem', color: dark.sub, background: dark.bg }}>
                  {IMAGE_LABELS[key] || key}
                  <a href={url} download target="_blank" rel="noreferrer"
                    style={{ float: 'right', color: dark.accent, textDecoration: 'none', fontSize: '0.7rem' }}>⬇ save</a>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Social Posts */}
      <div style={card()}>
        <SectionHead icon={<MessageSquare size={15} />} title="Social Posts (A/B Variants)" />
        <div style={{ display: 'flex', gap: 6, marginTop: '1rem', flexWrap: 'wrap' }}>
          {socialPlatforms.map(p => (
            <button key={p} type="button" onClick={() => setPlatform(p)}
              style={{ ...chip(platform === p), padding: '5px 12px', fontSize: '0.8rem' }}>
              {PLATFORM_ICONS[p] || '📱'} {p}
            </button>
          ))}
        </div>
        {platform && (
          <div style={{ display: 'grid', gridTemplateColumns: posts.length > 1 ? '1fr 1fr' : '1fr', gap: '1rem', marginTop: '1rem' }}>
            {posts.map((post, i) => <PostCard key={i} post={post} platform={platform} variant={post.variant || String.fromCharCode(65 + i)} />)}
          </div>
        )}
      </div>

      {/* Ad Creatives */}
      <div style={card()}>
        <SectionHead icon={<Target size={15} />} title="Ad Creatives" />
        <div style={{ display: 'flex', gap: 6, marginTop: '1rem', flexWrap: 'wrap' }}>
          {adPlatforms.map(p => (
            <button key={p} type="button" onClick={() => setAdPlatform(p)}
              style={{ ...chip(adPlatform === p), padding: '5px 12px', fontSize: '0.8rem' }}>
              {PLATFORM_ICONS[p] || '📱'} {p}
            </button>
          ))}
        </div>
        {adPlatform && adCreatives.map((ad, i) => <AdCard key={i} ad={ad} platform={adPlatform} />)}
      </div>

      {/* UGC Briefs */}
      {creatives.ugc_video_briefs?.length > 0 && (
        <div style={card()}>
          <SectionHead icon={<Zap size={15} />} title="UGC Video Briefs" />
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem', marginTop: '1rem' }}>
            {creatives.ugc_video_briefs.map((brief, i) => (
              <div key={i} style={{ background: dark.bg, borderRadius: 10, padding: '1rem', border: `1px solid ${dark.border}` }}>
                <div style={{ fontWeight: 700, color: dark.text, fontSize: '0.875rem', marginBottom: 6 }}>{brief.title}</div>
                <div style={{ display: 'flex', gap: 6, flexWrap: 'wrap', marginBottom: 8 }}>
                  <Tag color="#06b6d4">{brief.platform}</Tag>
                  <Tag color={dark.accent}>{brief.style}</Tag>
                  <Tag color={dark.muted}>{brief.duration_seconds}s</Tag>
                </div>
                <div style={{ fontSize: '0.8rem', color: dark.amber, fontStyle: 'italic', marginBottom: 8 }}>"{brief.hook}"</div>
                {brief.key_points?.slice(0, 3).map((kp, j) => (
                  <div key={j} style={{ fontSize: '0.77rem', color: dark.sub, marginBottom: 3 }}>▸ {kp}</div>
                ))}
                <div style={{ marginTop: 8, fontSize: '0.8rem', color: dark.green, fontWeight: 600 }}>CTA: {brief.cta}</div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Email Subject Lines */}
      {creatives.email_subject_lines?.length > 0 && (
        <div style={card()}>
          <SectionHead icon={<ChevronRight size={15} />} title="Email Subject Lines" />
          <div style={{ marginTop: '1rem', display: 'flex', flexDirection: 'column', gap: 8 }}>
            {creatives.email_subject_lines.map((s, i) => (
              <div key={i} style={{ display: 'flex', gap: 10, alignItems: 'flex-start', padding: '10px', background: dark.bg, borderRadius: 8, border: `1px solid ${dark.border}` }}>
                <Tag color={s.type === 'cold' ? dark.accent : dark.amber}>{s.type}</Tag>
                <div>
                  <div style={{ fontSize: '0.875rem', color: dark.text, fontWeight: 600 }}>{s.subject}</div>
                  {s.preview_text && <div style={{ fontSize: '0.78rem', color: dark.sub, marginTop: 2 }}>{s.preview_text}</div>}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function PostCard({ post, platform, variant }) {
  const content = platform === 'linkedin' ? post.body
    : platform === 'instagram' ? post.caption
    : platform === 'tiktok' ? post.script
    : platform === 'twitter' ? post.tweet
    : post.body || post.caption || post.script || post.tweet || ''

  const hook = post.hook || post.hook_3s || ''

  return (
    <div style={{ background: dark.bg, borderRadius: 10, padding: '1rem', border: `1px solid ${dark.border}` }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', marginBottom: 8 }}>
        <Tag color={variant === 'A' ? dark.accent : dark.amber}>Variant {variant}</Tag>
        {post.best_time && <span style={{ fontSize: '0.72rem', color: dark.muted }}>📅 {post.best_time}</span>}
      </div>
      {hook && <div style={{ fontSize: '0.85rem', color: dark.text, fontWeight: 700, marginBottom: 6, fontStyle: 'italic' }}>"{hook}"</div>}
      <div style={{ fontSize: '0.82rem', color: dark.sub, lineHeight: 1.6, whiteSpace: 'pre-wrap', maxHeight: 180, overflow: 'auto' }}>{content}</div>
      {post.hashtags?.length > 0 && (
        <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap', marginTop: 8 }}>
          {post.hashtags.slice(0, 5).map(h => <span key={h} style={{ fontSize: '0.72rem', color: '#818cf8' }}>#{h}</span>)}
        </div>
      )}
      {post.visual_direction && (
        <div style={{ marginTop: 8, padding: '6px 8px', background: 'rgba(99,102,241,0.06)', borderRadius: 6, fontSize: '0.75rem', color: '#818cf8' }}>
          🎨 {post.visual_direction}
        </div>
      )}
      {post.cta && <div style={{ marginTop: 8, fontSize: '0.8rem', fontWeight: 700, color: dark.green }}>→ {post.cta}</div>}
    </div>
  )
}

function AdCard({ ad, platform }) {
  return (
    <div style={{ marginTop: '1rem', background: dark.bg, borderRadius: 10, padding: '1rem', border: `1px solid ${dark.border}` }}>
      <div style={{ display: 'flex', gap: 6, marginBottom: 8 }}>
        {ad.format && <Tag color={dark.accent}>{ad.format}</Tag>}
        {ad.type && <Tag color={dark.accent}>{ad.type}</Tag>}
        {ad.audience_segment && <Tag color={dark.amber}>{ad.audience_segment}</Tag>}
      </div>
      {ad.headline && <div style={{ fontWeight: 700, color: dark.text, fontSize: '0.9rem', marginBottom: 6 }}>{ad.headline}</div>}
      {ad.primary_text && <div style={{ fontSize: '0.82rem', color: dark.sub, lineHeight: 1.6, marginBottom: 8 }}>{ad.primary_text}</div>}
      {ad.headlines && (
        <div style={{ marginBottom: 8 }}>
          <div style={{ fontSize: '0.72rem', color: dark.sub, marginBottom: 4 }}>Headlines</div>
          {ad.headlines.map((h, i) => <div key={i} style={{ fontSize: '0.82rem', color: dark.text, marginBottom: 2 }}>• {h}</div>)}
        </div>
      )}
      {ad.descriptions && (
        <div style={{ marginBottom: 8 }}>
          <div style={{ fontSize: '0.72rem', color: dark.sub, marginBottom: 4 }}>Descriptions</div>
          {ad.descriptions.map((d, i) => <div key={i} style={{ fontSize: '0.82rem', color: dark.sub, marginBottom: 2 }}>• {d}</div>)}
        </div>
      )}
      {ad.keywords?.length > 0 && (
        <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap' }}>
          {ad.keywords.slice(0, 8).map(k => <Tag key={k} color="#06b6d4">{k}</Tag>)}
        </div>
      )}
      {ad.visual_brief && (
        <div style={{ marginTop: 8, padding: '6px 8px', background: 'rgba(99,102,241,0.06)', borderRadius: 6, fontSize: '0.75rem', color: '#818cf8' }}>
          🎨 {ad.visual_brief}
        </div>
      )}
      {(ad.cta || ad.cta_button) && <div style={{ marginTop: 8, fontSize: '0.8rem', fontWeight: 700, color: dark.green }}>→ {ad.cta || ad.cta_button}</div>}
    </div>
  )
}

// ── Landing Page ──────────────────────────────────────────────────────────
function LandingPagePanel({ jobId, landing }) {
  const [preview, setPreview] = useState(false)

  if (!landing?.html) return <Empty msg="Landing page not built yet" />

  return (
    <div style={card()}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '1rem' }}>
        <SectionHead icon={<Layout size={15} />} title="Generated Landing Page" />
        <div style={{ display: 'flex', gap: 8 }}>
          <button onClick={() => setPreview(!preview)}
            style={{ padding: '6px 14px', borderRadius: 8, border: `1px solid ${dark.accent}`, background: preview ? dark.accent : 'transparent', color: preview ? 'white' : dark.accent, cursor: 'pointer', fontSize: '0.8rem', fontWeight: 600, fontFamily: 'inherit' }}>
            {preview ? 'Hide Preview' : 'Preview'}
          </button>
          <a href={`/api/v1/generate/status/${jobId}/landing-page`} target="_blank" rel="noreferrer"
            style={{ padding: '6px 14px', borderRadius: 8, border: `1px solid ${dark.border}`, background: 'transparent', color: dark.sub, cursor: 'pointer', fontSize: '0.8rem', fontWeight: 600, textDecoration: 'none', display: 'flex', alignItems: 'center', gap: 4 }}>
            <ExternalLink size={12} />Open
          </a>
        </div>
      </div>

      <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginBottom: '1rem' }}>
        {landing.sections?.map(s => <Tag key={s} color={dark.accent}>{s}</Tag>)}
        {landing.has_stripe && <Tag color={dark.green}>Stripe Checkout</Tag>}
        {landing.lead_capture_fields?.map(f => <Tag key={f} color="#06b6d4">field: {f}</Tag>)}
      </div>

      {landing.meta?.title && (
        <div style={{ marginBottom: '1rem', padding: '10px', background: dark.bg, borderRadius: 8 }}>
          <div style={{ fontSize: '0.875rem', color: dark.text, fontWeight: 600 }}>{landing.meta.title}</div>
          {landing.meta.description && <div style={{ fontSize: '0.8rem', color: dark.sub, marginTop: 4 }}>{landing.meta.description}</div>}
        </div>
      )}

      {preview && (
        <div style={{ borderRadius: 10, overflow: 'hidden', border: `1px solid ${dark.border}`, marginTop: '1rem' }}>
          <iframe
            srcDoc={landing.html}
            style={{ width: '100%', height: 500, border: 'none', display: 'block' }}
            title="Landing Page Preview"
            sandbox="allow-scripts allow-forms"
          />
        </div>
      )}
    </div>
  )
}

// ── Campaigns ─────────────────────────────────────────────────────────────
function CampaignsPanel({ campaigns, budget }) {
  if (!campaigns?.launch_results?.length && !campaigns?.campaign_config) return <Empty msg="Campaign configuration not ready" />

  const cfg = campaigns.campaign_config || {}
  const results = campaigns.launch_results || []

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      {/* Summary */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: '1rem' }}>
        <StatCard icon="🎯" label="Campaigns" value={campaigns.total_campaigns || results.length} color={dark.accent} />
        <StatCard icon="💰" label="Total Budget" value={`$${cfg.total_budget_usd || budget || '—'}`} color={dark.green} />
        <StatCard icon="🔄" label="Optimization" value={cfg.optimization_schedule?.split(',')[0] || 'Every 3 days'} small color={dark.amber} />
      </div>

      {/* Launch sequence */}
      {cfg.launch_sequence?.length > 0 && (
        <div style={card()}>
          <SectionHead icon={<Rocket size={15} />} title="Launch Sequence" />
          <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginTop: '0.75rem', flexWrap: 'wrap' }}>
            {cfg.launch_sequence.map((p, i) => (
              <div key={p} style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
                <div style={{ padding: '6px 12px', background: `rgba(99,102,241,${0.3 - i * 0.08})`, border: `1px solid ${dark.accent}`, borderRadius: 8, fontSize: '0.82rem', color: dark.text, fontWeight: 600 }}>
                  {i + 1}. {PLATFORM_ICONS[p]} {p}
                </div>
                {i < cfg.launch_sequence.length - 1 && <span style={{ color: dark.muted }}>→</span>}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Per-platform campaign cards */}
      {results.length > 0 && (
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
          {results.map((r, i) => <CampaignCard key={i} result={r} />)}
        </div>
      )}

      {/* Full config preview */}
      {cfg.campaigns?.length > 0 && !results.length && cfg.campaigns.map((c, i) => (
        <div key={i} style={card()}>
          <div style={{ display: 'flex', align: 'center', justifyContent: 'space-between', marginBottom: 8 }}>
            <span style={{ fontWeight: 700, color: dark.text }}>{PLATFORM_ICONS[c.platform]} {c.name}</span>
            <Tag color={dark.green}>configured</Tag>
          </div>
          <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 8, fontSize: '0.8rem' }}>
            <KV label="Objective" value={c.objective} />
            <KV label="Daily Budget" value={`$${c.budget_daily_usd}`} />
            <KV label="Duration" value={`${c.duration_days} days`} />
            <KV label="Est. Reach" value={c.estimated_reach} />
            <KV label="Est. CPL" value={c.estimated_cpl_usd ? `$${c.estimated_cpl_usd}` : null} />
          </div>
        </div>
      ))}
    </div>
  )
}

function CampaignCard({ result }) {
  const c = result.config || {}
  return (
    <div style={card()}>
      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '0.75rem' }}>
        <span style={{ fontWeight: 700, color: dark.text, fontSize: '0.9rem' }}>{PLATFORM_ICONS[result.platform]} {result.platform}</span>
        <Tag color={result.status === 'configured' ? dark.green : dark.amber}>{result.status}</Tag>
      </div>
      {c.name && <div style={{ fontSize: '0.8rem', color: dark.sub, marginBottom: 8 }}>{c.name}</div>}
      <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: 6, fontSize: '0.78rem' }}>
        {c.objective && <KV label="Objective" value={c.objective} small />}
        {c.budget_daily_usd && <KV label="Daily" value={`$${c.budget_daily_usd}`} small />}
        {c.duration_days && <KV label="Duration" value={`${c.duration_days}d`} small />}
        {c.estimated_reach && <KV label="Reach" value={c.estimated_reach} small />}
        {c.estimated_cpl_usd && <KV label="CPL" value={`$${c.estimated_cpl_usd}`} small />}
      </div>
      {c.audiences?.slice(0, 2).map((a, i) => (
        <div key={i} style={{ marginTop: 8, padding: '6px', background: dark.bg, borderRadius: 6, fontSize: '0.75rem' }}>
          <span style={{ color: dark.accent, fontWeight: 600 }}>{a.type}</span>
          <span style={{ color: dark.sub }}> — {a.name}</span>
        </div>
      ))}
    </div>
  )
}

// ── Schedule ──────────────────────────────────────────────────────────────
function SchedulePanel({ schedule }) {
  if (!schedule?.schedule?.length) return <Empty msg="Schedule not generated yet" />

  const posts = schedule.schedule || []
  const byPlatform = posts.reduce((acc, p) => { (acc[p.platform] = acc[p.platform] || []).push(p); return acc }, {})

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
      {/* Stats */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: '1rem' }}>
        <StatCard icon="📬" label="Total Posts" value={schedule.total_posts} color={dark.accent} />
        <StatCard icon="📅" label="Start" value={schedule.date_range?.start?.slice(0, 10)} color={dark.green} />
        <StatCard icon="🏁" label="End" value={schedule.date_range?.end?.slice(0, 10)} color={dark.amber} />
      </div>

      {/* Platform breakdown */}
      <div style={card()}>
        <SectionHead icon={<Calendar size={15} />} title="Scheduled Posts by Platform" />
        <div style={{ marginTop: '1rem' }}>
          {Object.entries(byPlatform).map(([platform, pts]) => (
            <div key={platform} style={{ marginBottom: '1rem' }}>
              <div style={{ fontSize: '0.8rem', fontWeight: 700, color: dark.text, marginBottom: 6, display: 'flex', alignItems: 'center', gap: 6 }}>
                {PLATFORM_ICONS[platform] || '📱'} {platform.toUpperCase()} <Tag color={dark.accent}>{pts.length} posts</Tag>
              </div>
              {pts.map((post, i) => {
                const c = post.content || {}
                const preview = c.hook || c.hook_3s || c.caption?.slice(0, 80) || c.tweet?.slice(0, 80) || c.body?.slice(0, 80) || '—'
                return (
                  <div key={i} style={{ display: 'flex', gap: 10, padding: '8px 10px', background: dark.bg, borderRadius: 8, marginBottom: 4, alignItems: 'flex-start' }}>
                    <div style={{ flexShrink: 0, minWidth: 120 }}>
                      <div style={{ fontSize: '0.72rem', color: dark.accent, fontWeight: 600, fontFamily: 'monospace' }}>{post.scheduled_at?.slice(5, 16).replace('T', ' ')}</div>
                      <Tag color={dark.muted}>Variant {post.variant}</Tag>
                    </div>
                    <div style={{ fontSize: '0.8rem', color: dark.sub, lineHeight: 1.5, overflow: 'hidden' }}>"{preview}{preview.length >= 80 ? '…' : ''}"</div>
                    <Tag color={post.status === 'scheduled' ? dark.green : dark.muted}>{post.status}</Tag>
                  </div>
                )
              })}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

// ── Shared micro-components ───────────────────────────────────────────────
function SectionHead({ icon, title }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 6, color: dark.sub, fontSize: '0.8rem', fontWeight: 700, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
      {icon}{title}
    </div>
  )
}

function KV({ label, value, large, small }) {
  if (!value && value !== 0) return null
  return (
    <div style={{ marginBottom: 4 }}>
      <span style={{ fontSize: small ? '0.7rem' : '0.75rem', color: dark.muted }}>{label}: </span>
      <span style={{ fontSize: small ? '0.78rem' : large ? '1rem' : '0.82rem', color: dark.sub, fontWeight: large ? 700 : 400 }}>{value}</span>
    </div>
  )
}

function Tag({ color, children }) {
  return (
    <span style={{ display: 'inline-block', padding: '2px 7px', borderRadius: 4, fontSize: '0.7rem', fontWeight: 600, background: `${color}18`, color, border: `1px solid ${color}30` }}>
      {children}
    </span>
  )
}

function StatCard({ icon, label, value, color, small }) {
  return (
    <div style={{ ...card(), textAlign: 'center' }}>
      <div style={{ fontSize: '1.5rem', marginBottom: 4 }}>{icon}</div>
      <div style={{ fontSize: small ? '0.78rem' : '1.2rem', fontWeight: 700, color }}>{value}</div>
      <div style={{ fontSize: '0.72rem', color: dark.muted, marginTop: 2 }}>{label}</div>
    </div>
  )
}

function Empty({ msg }) {
  return (
    <div style={{ ...card(), textAlign: 'center', padding: '3rem', color: dark.muted }}>
      <div style={{ fontSize: '2rem', marginBottom: 8 }}>⏳</div>
      {msg}
    </div>
  )
}
