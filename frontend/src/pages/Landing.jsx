import { Link } from 'react-router-dom'
import { Zap, Target, BarChart3, Users, Globe, Shield, ArrowRight, Check, Star } from 'lucide-react'

const FEATURES = [
  { icon: Zap, title: 'One API Call → Full Stack', desc: 'Brand kit, landing page, ad campaigns, post schedule, lead capture — all in one shot.' },
  { icon: Target, title: 'AI Lead Scraping', desc: 'Find, enrich, and score leads automatically using Firecrawl + AI qualification.' },
  { icon: BarChart3, title: 'Multi-Platform Campaigns', desc: 'Meta, Google, LinkedIn, TikTok, Instagram — launched simultaneously with one click.' },
  { icon: Users, title: 'Built-in CRM', desc: 'Capture, track, and score every lead. Full attribution from ad click to customer.' },
  { icon: Globe, title: '10 Social Platforms', desc: 'LinkedIn, Instagram, TikTok, Twitter, Facebook, Pinterest, Reddit, YouTube, WhatsApp, Snapchat.' },
  { icon: Shield, title: 'Open Source', desc: 'Self-hosted or cloud. Your data, your infrastructure, your moat.' },
]

const PLANS = [
  { name: 'Starter', price: 99, credits: 50, platforms: 5, features: ['50 AI campaigns/mo', '5 platforms', 'Lead capture', 'Email support'], cta: 'Start Free Trial' },
  { name: 'Pro', price: 249, credits: 250, platforms: 10, features: ['250 AI campaigns/mo', 'All 10 platforms', 'Lead scraping + enrichment', 'Competitor analysis', 'Priority support'], cta: 'Get Pro', popular: true },
  { name: 'Agency', price: 499, credits: 500, platforms: 10, features: ['500 AI campaigns/mo', 'White-label', 'API access', 'Multi-workspace', 'Dedicated Slack', 'Custom AI training'], cta: 'Go Agency' },
]

const STATS = [
  { value: '< 60s', label: 'Time to launch campaigns' },
  { value: '10x', label: 'Faster than hiring an agency' },
  { value: '$3', label: 'Avg cost per lead (vs $12 industry)' },
  { value: '10', label: 'Platforms. One system.' },
]

export default function Landing() {
  return (
    <div style={{ background: '#0a0a1a', minHeight: '100vh', color: '#e2e8f0' }}>
      {/* Nav */}
      <nav style={{ borderBottom: '1px solid #1a1a35', padding: '1rem 2rem', display: 'flex', alignItems: 'center', justifyContent: 'space-between', position: 'sticky', top: 0, background: 'rgba(10,10,26,0.95)', backdropFilter: 'blur(12px)', zIndex: 50 }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
          <div style={{ width: 32, height: 32, borderRadius: 8, background: 'linear-gradient(135deg,#6366f1,#4f46e5)', display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
            <Zap size={18} color="white" />
          </div>
          <span style={{ fontWeight: 700, fontSize: '1.1rem' }}>AILeadGen</span>
        </div>
        <div style={{ display: 'flex', gap: '2rem', alignItems: 'center' }}>
          {['Features', 'Pricing', 'Docs'].map(l => (
            <a key={l} href={`#${l.toLowerCase()}`} style={{ color: '#94a3b8', textDecoration: 'none', fontSize: '0.9rem' }}>{l}</a>
          ))}
        </div>
        <div style={{ display: 'flex', gap: 12 }}>
          <Link to="/login" style={{ padding: '0.5rem 1.2rem', borderRadius: 8, border: '1px solid #2a2a4a', color: '#94a3b8', textDecoration: 'none', fontSize: '0.9rem' }}>Log in</Link>
          <Link to="/register" style={{ padding: '0.5rem 1.2rem', borderRadius: 8, background: '#6366f1', color: 'white', textDecoration: 'none', fontSize: '0.9rem', fontWeight: 600 }}>Get Started Free</Link>
        </div>
      </nav>

      {/* Hero */}
      <section style={{ padding: '5rem 2rem 4rem', textAlign: 'center', maxWidth: 860, margin: '0 auto' }}>
        <div style={{ display: 'inline-flex', alignItems: 'center', gap: 8, background: 'rgba(99,102,241,0.1)', border: '1px solid rgba(99,102,241,0.3)', borderRadius: 999, padding: '4px 16px', marginBottom: '1.5rem', fontSize: '0.8rem', color: '#818cf8' }}>
          <Star size={12} /> Powered by Gemini 2.5 Flash · Open Source
        </div>
        <h1 style={{ fontSize: 'clamp(2.5rem,6vw,4rem)', fontWeight: 800, lineHeight: 1.1, letterSpacing: '-1px', marginBottom: '1.5rem' }}>
          No leads =<br />
          <span style={{ background: 'linear-gradient(135deg,#6366f1,#818cf8,#c084fc)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>No business.</span>
          <br />Solved.
        </h1>
        <p style={{ fontSize: '1.2rem', color: '#94a3b8', marginBottom: '2.5rem', maxWidth: 600, margin: '0 auto 2.5rem' }}>
          Give us your URL or description. Get a brand kit, landing page, ad campaigns, organic post schedule, and lead pipeline — in under 60 seconds.
        </p>
        <div style={{ display: 'flex', gap: 12, justifyContent: 'center', flexWrap: 'wrap' }}>
          <Link to="/register" style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '0.8rem 2rem', borderRadius: 10, background: '#6366f1', color: 'white', textDecoration: 'none', fontWeight: 700, fontSize: '1rem', boxShadow: '0 0 30px rgba(99,102,241,0.4)' }}>
            Start Free — Launch in 60s <ArrowRight size={18} />
          </Link>
          <Link to="/dashboard" style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '0.8rem 2rem', borderRadius: 10, border: '1px solid #2a2a4a', color: '#e2e8f0', textDecoration: 'none', fontWeight: 600 }}>
            See Live Demo
          </Link>
        </div>

        {/* Stats */}
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: '1rem', marginTop: '4rem' }}>
          {STATS.map(s => (
            <div key={s.label} style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.2rem' }}>
              <div style={{ fontSize: '1.8rem', fontWeight: 800, color: '#818cf8' }}>{s.value}</div>
              <div style={{ fontSize: '0.8rem', color: '#64748b', marginTop: 4 }}>{s.label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* Flow diagram */}
      <section style={{ padding: '3rem 2rem', maxWidth: 900, margin: '0 auto' }}>
        <div style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 16, padding: '2rem', fontFamily: 'monospace', fontSize: '0.85rem', color: '#94a3b8' }}>
          <div style={{ color: '#6366f1', marginBottom: '0.5rem' }}>POST /api/v1/generate/</div>
          {['BrandExtractorAgent    → scrapes URL, builds brand kit JSON', 'CreativeGeneratorAgent → A/B social posts + ad copy + UGC briefs', 'LandingPageBuilderAgent→ full HTML landing page + Stripe checkout', 'CampaignLauncherAgent  → Meta/Google/LinkedIn/TikTok campaigns live', 'PostSchedulerAgent     → optimal-time organic post calendar'].map((l, i) => (
            <div key={i} style={{ padding: '0.3rem 0', display: 'flex', gap: 12 }}>
              <span style={{ color: '#4ade80' }}>└─</span>
              <span>{l}</span>
            </div>
          ))}
          <div style={{ marginTop: '1rem', color: '#4ade80' }}>✓ Status: complete · 5 steps · 0 errors · 47s</div>
        </div>
      </section>

      {/* Features */}
      <section id="features" style={{ padding: '4rem 2rem', maxWidth: 1100, margin: '0 auto' }}>
        <h2 style={{ textAlign: 'center', fontSize: '2rem', fontWeight: 700, marginBottom: '0.5rem' }}>Everything in one system</h2>
        <p style={{ textAlign: 'center', color: '#64748b', marginBottom: '3rem' }}>No more 10 different tools. No more agency invoices.</p>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: '1.5rem' }}>
          {FEATURES.map(({ icon: Icon, title, desc }) => (
            <div key={title} style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.5rem' }}>
              <div style={{ width: 40, height: 40, borderRadius: 10, background: 'rgba(99,102,241,0.15)', display: 'flex', alignItems: 'center', justifyContent: 'center', marginBottom: '1rem' }}>
                <Icon size={20} color="#818cf8" />
              </div>
              <h3 style={{ fontWeight: 700, marginBottom: 8 }}>{title}</h3>
              <p style={{ color: '#64748b', fontSize: '0.9rem', lineHeight: 1.6 }}>{desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Pricing */}
      <section id="pricing" style={{ padding: '4rem 2rem', maxWidth: 1000, margin: '0 auto' }}>
        <h2 style={{ textAlign: 'center', fontSize: '2rem', fontWeight: 700, marginBottom: '0.5rem' }}>Simple pricing</h2>
        <p style={{ textAlign: 'center', color: '#64748b', marginBottom: '3rem' }}>vs $5,000/mo agency. Cancel anytime.</p>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,1fr)', gap: '1.5rem' }}>
          {PLANS.map(p => (
            <div key={p.name} style={{ background: p.popular ? 'rgba(99,102,241,0.08)' : '#111128', border: `1px solid ${p.popular ? '#6366f1' : '#1a1a35'}`, borderRadius: 16, padding: '2rem', position: 'relative' }}>
              {p.popular && <div style={{ position: 'absolute', top: -12, left: '50%', transform: 'translateX(-50%)', background: '#6366f1', color: 'white', borderRadius: 999, padding: '2px 16px', fontSize: '0.75rem', fontWeight: 700 }}>MOST POPULAR</div>}
              <div style={{ fontSize: '1.1rem', fontWeight: 700, marginBottom: 8 }}>{p.name}</div>
              <div style={{ fontSize: '2.5rem', fontWeight: 800, marginBottom: 4 }}>${p.price}<span style={{ fontSize: '1rem', color: '#64748b', fontWeight: 400 }}>/mo</span></div>
              <div style={{ color: '#64748b', fontSize: '0.85rem', marginBottom: '1.5rem' }}>{p.credits} AI campaigns · {p.platforms} platforms</div>
              {p.features.map(f => (
                <div key={f} style={{ display: 'flex', gap: 8, alignItems: 'flex-start', marginBottom: 8 }}>
                  <Check size={14} color="#4ade80" style={{ marginTop: 3, flexShrink: 0 }} />
                  <span style={{ fontSize: '0.875rem', color: '#94a3b8' }}>{f}</span>
                </div>
              ))}
              <Link to="/register" style={{ display: 'block', textAlign: 'center', marginTop: '1.5rem', padding: '0.7rem', borderRadius: 8, background: p.popular ? '#6366f1' : 'transparent', border: p.popular ? 'none' : '1px solid #2a2a4a', color: 'white', textDecoration: 'none', fontWeight: 600, fontSize: '0.9rem' }}>
                {p.cta}
              </Link>
            </div>
          ))}
        </div>
      </section>

      {/* CTA */}
      <section style={{ padding: '4rem 2rem', textAlign: 'center' }}>
        <div style={{ background: 'linear-gradient(135deg,rgba(99,102,241,0.15),rgba(139,92,246,0.1))', border: '1px solid rgba(99,102,241,0.3)', borderRadius: 20, padding: '3rem 2rem', maxWidth: 600, margin: '0 auto' }}>
          <h2 style={{ fontSize: '2rem', fontWeight: 700, marginBottom: '1rem' }}>Ready to fill your pipeline?</h2>
          <p style={{ color: '#94a3b8', marginBottom: '2rem' }}>Join businesses using AI to generate leads 24/7, on autopilot.</p>
          <Link to="/register" style={{ display: 'inline-flex', alignItems: 'center', gap: 8, padding: '0.9rem 2.5rem', borderRadius: 10, background: '#6366f1', color: 'white', textDecoration: 'none', fontWeight: 700, fontSize: '1.05rem', boxShadow: '0 0 40px rgba(99,102,241,0.4)' }}>
            Start Free Today <ArrowRight size={20} />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer style={{ borderTop: '1px solid #1a1a35', padding: '2rem', textAlign: 'center', color: '#334155', fontSize: '0.85rem' }}>
        AILeadGenSystem · Open Source · Built by Pavan Harati
      </footer>
    </div>
  )
}
