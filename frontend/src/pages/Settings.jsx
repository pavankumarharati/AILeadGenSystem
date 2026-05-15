import { useState } from 'react'
import { useAuth } from '../AuthContext'
import { User, Key, Bell, Globe, Trash2, Save, CheckCircle } from 'lucide-react'

const PLATFORMS = [
  { id: 'linkedin', label: 'LinkedIn', connected: true, color: '#0077b5' },
  { id: 'meta', label: 'Meta (FB/IG)', connected: true, color: '#1877f2' },
  { id: 'tiktok', label: 'TikTok', connected: false, color: '#ff0050' },
  { id: 'google', label: 'Google Ads', connected: true, color: '#4285f4' },
  { id: 'twitter', label: 'X (Twitter)', connected: false, color: '#1da1f2' },
  { id: 'pinterest', label: 'Pinterest', connected: false, color: '#e60023' },
]

export default function Settings() {
  const { user } = useAuth()
  const [saved, setSaved] = useState(false)
  const [profile, setProfile] = useState({ full_name: 'Pavan Harati', email: user?.email || '', company: 'AILeadGen', website: '' })
  const [apis, setApis] = useState({ firecrawl: '', posthog: '', sentry: '' })

  function save() { setSaved(true); setTimeout(() => setSaved(false), 2000) }

  const inp = { background: '#0a0a1a', border: '1px solid #1a1a35', borderRadius: 8, padding: '0.65rem 1rem', color: '#f1f5f9', width: '100%', outline: 'none', fontSize: '0.875rem', fontFamily: 'inherit' }
  const label = { display: 'block', fontSize: '0.8rem', color: '#64748b', marginBottom: 5 }

  return (
    <div style={{ maxWidth: 700 }}>
      <div style={{ marginBottom: '2rem' }}>
        <h1 style={{ fontSize: '1.6rem', fontWeight: 700, color: '#f1f5f9' }}>Settings</h1>
        <p style={{ color: '#64748b', marginTop: 2, fontSize: '0.9rem' }}>Manage your workspace and integrations</p>
      </div>

      {/* Profile */}
      <section style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.5rem', marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: '1.25rem', paddingBottom: '0.75rem', borderBottom: '1px solid #1a1a35' }}>
          <User size={16} color="#818cf8" />
          <h3 style={{ fontWeight: 700, color: '#f1f5f9', fontSize: '0.95rem' }}>Profile</h3>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '1rem' }}>
          {[['Full Name', 'full_name', 'text', 'Pavan Harati'], ['Email', 'email', 'email', 'you@example.com'], ['Company', 'company', 'text', 'Acme Corp'], ['Website', 'website', 'url', 'https://yoursite.com']].map(([l, k, t, ph]) => (
            <div key={k}>
              <label style={label}>{l}</label>
              <input style={inp} type={t} placeholder={ph} value={profile[k] || ''} onChange={e => setProfile(p => ({ ...p, [k]: e.target.value }))} />
            </div>
          ))}
        </div>
      </section>

      {/* API Keys */}
      <section style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.5rem', marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: '1.25rem', paddingBottom: '0.75rem', borderBottom: '1px solid #1a1a35' }}>
          <Key size={16} color="#818cf8" />
          <h3 style={{ fontWeight: 700, color: '#f1f5f9', fontSize: '0.95rem' }}>API Keys</h3>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {[
            ['Firecrawl API Key', 'firecrawl', 'fc-...', 'For real URL scraping (firecrawl.dev)'],
            ['PostHog API Key', 'posthog', 'phc_...', 'Analytics & event tracking'],
            ['Sentry DSN', 'sentry', 'https://...@sentry.io/...', 'Error monitoring'],
          ].map(([l, k, ph, hint]) => (
            <div key={k}>
              <label style={label}>{l} <span style={{ color: '#334155', fontSize: '0.72rem' }}>— {hint}</span></label>
              <input style={inp} type="password" placeholder={ph} value={apis[k] || ''} onChange={e => setApis(a => ({ ...a, [k]: e.target.value }))} />
            </div>
          ))}
        </div>
      </section>

      {/* Platform connections */}
      <section style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.5rem', marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: '1.25rem', paddingBottom: '0.75rem', borderBottom: '1px solid #1a1a35' }}>
          <Globe size={16} color="#818cf8" />
          <h3 style={{ fontWeight: 700, color: '#f1f5f9', fontSize: '0.95rem' }}>Platform Connections</h3>
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          {PLATFORMS.map(p => (
            <div key={p.id} style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', padding: '0.75rem 1rem', background: '#0a0a1a', borderRadius: 8 }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: 10 }}>
                <div style={{ width: 8, height: 8, borderRadius: '50%', background: p.connected ? '#4ade80' : '#334155', boxShadow: p.connected ? '0 0 6px #4ade80' : 'none' }} />
                <span style={{ color: '#f1f5f9', fontWeight: 600, fontSize: '0.875rem' }}>{p.label}</span>
              </div>
              <button style={{ padding: '4px 12px', borderRadius: 6, border: `1px solid ${p.connected ? '#1a1a35' : p.color + '50'}`, background: 'transparent', color: p.connected ? '#64748b' : p.color, cursor: 'pointer', fontSize: '0.75rem', fontWeight: 600, fontFamily: 'inherit' }}>
                {p.connected ? 'Disconnect' : 'Connect'}
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* Account plan */}
      <section style={{ background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.5rem', marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div>
            <h3 style={{ fontWeight: 700, color: '#f1f5f9', fontSize: '0.95rem', marginBottom: 4 }}>Current Plan</h3>
            <p style={{ color: '#64748b', fontSize: '0.85rem', textTransform: 'capitalize' }}>{user?.plan || 'Starter'} plan · 24/50 campaigns used this month</p>
          </div>
          <a href="/pricing" style={{ padding: '0.5rem 1rem', borderRadius: 8, background: '#6366f1', color: 'white', textDecoration: 'none', fontWeight: 600, fontSize: '0.85rem' }}>Upgrade</a>
        </div>
      </section>

      {/* Danger zone */}
      <section style={{ border: '1px solid rgba(248,113,113,0.2)', borderRadius: 12, padding: '1.5rem', marginBottom: '1.5rem' }}>
        <div style={{ display: 'flex', alignItems: 'center', gap: 8, marginBottom: '1rem' }}>
          <Trash2 size={16} color="#f87171" />
          <h3 style={{ fontWeight: 700, color: '#f87171', fontSize: '0.95rem' }}>Danger Zone</h3>
        </div>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between' }}>
          <div>
            <div style={{ color: '#94a3b8', fontSize: '0.875rem', fontWeight: 600 }}>Delete workspace</div>
            <div style={{ color: '#334155', fontSize: '0.8rem', marginTop: 2 }}>Permanently delete all campaigns, leads, and data.</div>
          </div>
          <button style={{ padding: '0.5rem 1rem', borderRadius: 8, border: '1px solid rgba(248,113,113,0.3)', background: 'transparent', color: '#f87171', cursor: 'pointer', fontWeight: 600, fontSize: '0.85rem', fontFamily: 'inherit' }}>Delete</button>
        </div>
      </section>

      <button onClick={save} style={{ display: 'flex', alignItems: 'center', gap: 8, padding: '0.75rem 1.5rem', borderRadius: 10, background: saved ? '#052e16' : '#6366f1', color: saved ? '#4ade80' : 'white', border: 'none', cursor: 'pointer', fontWeight: 700, fontSize: '0.95rem', fontFamily: 'inherit', transition: 'all 0.3s' }}>
        {saved ? <><CheckCircle size={18} />Saved!</> : <><Save size={18} />Save Changes</>}
      </button>
    </div>
  )
}
