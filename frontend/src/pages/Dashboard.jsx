import { useEffect, useMemo, useState } from 'react'
import api from '../api'
import {
  Activity, BarChart3, Bot, FileText, Globe2, Megaphone, Mic,
  PlaySquare, Search, Sparkles, Target, TrendingUp,
} from 'lucide-react'

const tabs = ['Overview', 'Business Intel', 'SEO/AEO/GEO', 'VSO', 'Ads & Social', 'Analytics', 'Reports']
const agentIcons = { SEO: Search, AEO: Sparkles, GEO: Globe2, 'Voice Search': Mic, 'Video Search': PlaySquare, Ads: Megaphone, Social: Activity, Analytics: BarChart3, Memory: Bot, 'Business Intelligence': Target }
const dark = { bg: '#0a0a1a', card: '#111128', border: '#1a1a35', text: '#f1f5f9', sub: '#94a3b8', muted: '#475569', accent: '#6366f1', green: '#4ade80', amber: '#f59e0b', red: '#f87171' }

const starter = {
  websiteUrl: 'https://smileaustindentist.com',
  businessName: 'Smile Austin Dental',
  industry: 'dentist',
  location: 'Austin, TX',
}

export default function Dashboard() {
  const [activeTab, setActiveTab] = useState('Overview')
  const [data, setData] = useState(null)
  const [form, setForm] = useState(starter)
  const [selectedClientId, setSelectedClientId] = useState('')
  const [analyticsForm, setAnalyticsForm] = useState({ traffic: 900, leads: 7, impressions: 25000, ctr: 2.1, cpa: 55, provider: 'manual' })
  const [loading, setLoading] = useState(true)
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')

  async function load() {
    const res = await api.get('/dashboard')
    setData(res.data)
    if (!selectedClientId && res.data.clients?.[0]) setSelectedClientId(res.data.clients[0].id)
  }

  useEffect(() => {
    let alive = true
    // eslint-disable-next-line react-hooks/set-state-in-effect
    load().catch(e => alive && setErr(e.response?.data?.detail || 'Failed to load dashboard')).finally(() => alive && setLoading(false))
    return () => { alive = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const client = useMemo(() => data?.clients?.find(c => c.id === selectedClientId) || data?.clients?.[0], [data, selectedClientId])
  const clientAssets = useMemo(() => (data?.assets || []).filter(a => a.clientId === client?.id), [data, client])
  const clientAgents = useMemo(() => (data?.agents || []).filter(a => a.clientId === client?.id), [data, client])
  const signal = useMemo(() => (data?.analyticsSignals || []).find(s => s.clientId === client?.id), [data, client])
  const report = useMemo(() => (data?.reports || []).find(r => r.clientId === client?.id), [data, client])
  const scheduledActions = useMemo(() => (data?.scheduledActions || []).filter(a => a.clientId === client?.id), [data, client])
  const byType = Object.fromEntries(clientAssets.map(a => [a.assetType, a.content]))

  async function createClient(e) {
    e.preventDefault()
    setBusy(true)
    setErr('')
    try {
      const res = await api.post('/clients', form)
      setSelectedClientId(res.data.id)
      await load()
    } catch (e) {
      setErr(e.response?.data?.detail || 'Could not create client')
    } finally {
      setBusy(false)
    }
  }

  async function generatePlan() {
    if (!client) return
    setBusy(true)
    setErr('')
    try {
      const res = await api.post(`/clients/${client.id}/generate-growth-plan`)
      setData(res.data)
      setSelectedClientId(client.id)
      setActiveTab('Overview')
    } catch (e) {
      setErr(e.response?.data?.detail || 'Could not generate growth plan')
    } finally {
      setBusy(false)
    }
  }

  async function ingestAnalytics(e) {
    e.preventDefault()
    if (!client) return
    setBusy(true)
    setErr('')
    try {
      const res = await api.post(`/clients/${client.id}/analytics`, {
        ...analyticsForm,
        rankings: { 'dentist near me': 14 },
        voiceOpportunities: ['Who is the best dentist near me?'],
        videoOpportunities: ['Emergency dental care explained'],
      })
      setData(res.data)
      setActiveTab('Analytics')
    } catch (e) {
      setErr(e.response?.data?.detail || 'Could not ingest analytics')
    } finally {
      setBusy(false)
    }
  }

  async function updateAction(actionId, status) {
    if (!client) return
    setBusy(true)
    setErr('')
    try {
      const res = await api.patch(`/clients/${client.id}/scheduled-actions/${actionId}`, { status })
      setData(res.data)
    } catch (e) {
      setErr(e.response?.data?.detail || 'Could not update action')
    } finally {
      setBusy(false)
    }
  }

  async function dispatchAction(actionId) {
    if (!client) return
    setBusy(true)
    setErr('')
    try {
      const res = await api.post(`/clients/${client.id}/scheduled-actions/${actionId}/dispatch`)
      setData(res.data)
    } catch (e) {
      setErr(e.response?.data?.detail || 'Could not dispatch action')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div style={{ color: dark.text }}>
      <div style={{ display: 'flex', alignItems: 'flex-start', justifyContent: 'space-between', gap: '1rem', marginBottom: '1.5rem' }}>
        <div>
          <h1 style={{ fontSize: '1.75rem', fontWeight: 800 }}>AI Growth OS</h1>
          <p style={{ color: dark.sub, marginTop: 4 }}>Operator dashboard for SEO, AEO, GEO, VSO, ads, social, analytics, and daily growth actions.</p>
        </div>
        {client && <button onClick={generatePlan} disabled={busy} style={primaryButton}>{busy ? 'Generating' : 'Generate Growth Plan'}</button>}
      </div>

      {err && <div style={{ background: '#2d0505', border: '1px solid #7f1d1d', color: dark.red, borderRadius: 8, padding: '0.8rem', marginBottom: '1rem' }}>{err}</div>}

      <form onSubmit={createClient} style={{ ...panel, marginBottom: '1rem' }}>
        <div style={{ display: 'grid', gridTemplateColumns: '2fr 1.2fr 0.8fr 1fr auto', gap: 10, alignItems: 'end' }}>
          <Field label="Client Website URL"><input value={form.websiteUrl} onChange={e => setForm(f => ({ ...f, websiteUrl: e.target.value }))} style={input} placeholder="https://localdentist.com" /></Field>
          <Field label="Business Name"><input value={form.businessName} onChange={e => setForm(f => ({ ...f, businessName: e.target.value }))} style={input} /></Field>
          <Field label="Industry"><input value={form.industry} onChange={e => setForm(f => ({ ...f, industry: e.target.value }))} style={input} /></Field>
          <Field label="Location"><input value={form.location} onChange={e => setForm(f => ({ ...f, location: e.target.value }))} style={input} /></Field>
          <button type="submit" disabled={busy} style={{ ...primaryButton, height: 42 }}>{busy ? 'Saving' : 'Add Client'}</button>
        </div>
      </form>

      <div style={{ display: 'grid', gridTemplateColumns: '260px 1fr', gap: '1rem' }}>
        <aside style={panel}>
          <div style={{ fontSize: '0.8rem', color: dark.muted, marginBottom: 8, textTransform: 'uppercase', fontWeight: 700 }}>Clients</div>
          {(data?.clients || []).map(c => (
            <button key={c.id} onClick={() => setSelectedClientId(c.id)} style={{ display: 'block', width: '100%', textAlign: 'left', border: `1px solid ${selectedClientId === c.id ? dark.accent : dark.border}`, background: selectedClientId === c.id ? 'rgba(99,102,241,0.12)' : dark.bg, color: dark.text, borderRadius: 8, padding: '0.75rem', marginBottom: 8, cursor: 'pointer' }}>
              <div style={{ fontWeight: 700 }}>{c.businessName}</div>
              <div style={{ color: dark.sub, fontSize: '0.78rem', marginTop: 3 }}>{c.industry} · {c.location}</div>
              <div style={{ color: c.status === 'growth_plan_generated' ? dark.green : dark.amber, fontSize: '0.72rem', marginTop: 5 }}>{c.status}</div>
            </button>
          ))}
          {!loading && !data?.clients?.length && <div style={{ color: dark.muted, fontSize: '0.85rem' }}>Add the demo dentist client to begin.</div>}
        </aside>

        <main>
          <div style={{ display: 'flex', flexWrap: 'wrap', gap: 6, marginBottom: '1rem' }}>
            {tabs.map(t => <button key={t} onClick={() => setActiveTab(t)} style={{ padding: '0.55rem 0.8rem', borderRadius: 8, border: `1px solid ${activeTab === t ? dark.accent : dark.border}`, background: activeTab === t ? 'rgba(99,102,241,0.14)' : dark.card, color: activeTab === t ? '#c7d2fe' : dark.sub, cursor: 'pointer', fontWeight: 700, fontSize: '0.82rem' }}>{t}</button>)}
          </div>

          {!client ? <Empty /> : (
            <>
              {activeTab === 'Overview' && <Overview client={client} stats={data?.stats} agents={clientAgents} assets={clientAssets} report={report} actions={scheduledActions} onActionStatus={updateAction} onDispatchAction={dispatchAction} />}
              {activeTab === 'Business Intel' && <JsonSection title="Business Intelligence" content={byType.business_intel} />}
              {activeTab === 'SEO/AEO/GEO' && <GridSections sections={[['SEO Package', byType.seo], ['AEO Package', byType.aeo], ['GEO Package', byType.geo]]} />}
              {activeTab === 'VSO' && <GridSections sections={[['Voice Search', byType.voice_search], ['Video Search', byType.video_search]]} />}
              {activeTab === 'Ads & Social' && <JsonSection title="Ads & Social Package" content={byType.ads_social} />}
              {activeTab === 'Analytics' && <Analytics signal={signal} form={analyticsForm} setForm={setAnalyticsForm} onSubmit={ingestAnalytics} busy={busy} />}
              {activeTab === 'Reports' && <Report report={report} />}
            </>
          )}
        </main>
      </div>
    </div>
  )
}

function Overview({ client, stats, agents, assets, report, actions, onActionStatus, onDispatchAction }) {
  return (
    <div style={{ display: 'grid', gap: '1rem' }}>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: '1rem' }}>
        <Stat label="Clients" value={stats?.clients || 0} icon={Globe2} />
        <Stat label="Assets" value={assets.length} icon={FileText} />
        <Stat label="Leads" value={stats?.leads || 0} icon={TrendingUp} />
        <Stat label="Avg CTR" value={`${stats?.avgCtr || 0}%`} icon={BarChart3} />
      </div>
      <div style={panel}>
        <h2 style={h2}>{client.businessName}</h2>
        <p style={muted}>{client.websiteUrl} · {client.industry} · {client.location}</p>
        <p style={{ color: dark.sub, marginTop: 10 }}>{client.audience}</p>
      </div>
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(5,1fr)', gap: '0.8rem' }}>
        {agents.map(agent => {
          const Icon = agentIcons[agent.name] || Bot
          return <div key={agent.id} style={panel}><Icon size={18} color={dark.accent} /><div style={{ fontWeight: 700, marginTop: 8 }}>{agent.name}</div><div style={{ color: agent.status === 'complete' ? dark.green : dark.amber, fontSize: '0.75rem', marginTop: 4 }}>{agent.status}</div></div>
        })}
      </div>
      <div style={panel}>
        <h2 style={h2}>Daily Recommendations</h2>
        {(report?.recommendations || ['Generate a growth plan to create recommendations.']).map(item => <ListItem key={item}>{item}</ListItem>)}
      </div>
      <div style={panel}>
        <h2 style={h2}>Scheduled Actions</h2>
        {(actions || []).length ? actions.map(action => (
          <div key={action.id} style={{ display: 'grid', gridTemplateColumns: '1fr auto', gap: 10, alignItems: 'center', padding: '0.55rem 0', borderBottom: `1px solid ${dark.border}` }}>
            <div>
              <div style={{ fontWeight: 700 }}>{action.title}</div>
              <div style={{ color: dark.muted, fontSize: '0.76rem', marginTop: 3 }}>{action.actionType} · {action.schedule} · {action.status}</div>
            </div>
            <div style={{ display: 'flex', gap: 6 }}>
              <button onClick={() => onDispatchAction(action.id)} style={smallButton}>Dispatch</button>
              <button onClick={() => onActionStatus(action.id, action.status === 'done' ? 'planned' : 'done')} style={smallButton}>{action.status === 'done' ? 'Reopen' : 'Done'}</button>
            </div>
          </div>
        )) : <p style={muted}>Generate a growth plan to create the action queue.</p>}
      </div>
      <div style={panel}>
        <h2 style={h2}>Generated Assets</h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4,1fr)', gap: 10 }}>
          {assets.map(asset => <div key={asset.id} style={{ background: dark.bg, border: `1px solid ${dark.border}`, borderRadius: 8, padding: '0.75rem' }}><div style={{ fontWeight: 700 }}>{asset.title}</div><div style={{ color: dark.green, fontSize: '0.75rem', marginTop: 4 }}>{asset.status}</div><div style={{ color: dark.muted, fontSize: '0.7rem', marginTop: 6, wordBreak: 'break-word' }}>{asset.filePath}</div></div>)}
        </div>
      </div>
    </div>
  )
}

function Analytics({ signal, form, setForm, onSubmit, busy }) {
  return (
    <div style={{ display: 'grid', gap: '1rem' }}>
      <form onSubmit={onSubmit} style={panel}>
        <h2 style={h2}>Manual Analytics Ingestion</h2>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(6, minmax(0,1fr))', gap: 10, alignItems: 'end' }}>
          {['provider', 'traffic', 'leads', 'impressions', 'ctr', 'cpa'].map(key => (
            <Field key={key} label={key}><input value={form[key]} onChange={e => setForm(f => ({ ...f, [key]: key === 'provider' ? e.target.value : Number(e.target.value) }))} style={input} /></Field>
          ))}
        </div>
        <button type="submit" disabled={busy} style={{ ...primaryButton, marginTop: 12 }}>{busy ? 'Saving' : 'Ingest Metrics'}</button>
      </form>
      {!signal ? <JsonSection title="Analytics" content={null} /> : <GridSections sections={[
        ['Signals', { traffic: signal.traffic, leads: signal.leads, impressions: signal.impressions, ctr: signal.ctr, cpa: signal.cpa }],
        ['Rankings', signal.rankings],
        ['Diagnosis', { diagnosis: signal.diagnosis }],
        ['Voice Opportunities', signal.voiceOpportunities],
        ['Video Opportunities', signal.videoOpportunities],
      ]} />}
    </div>
  )
}

function Report({ report }) {
  if (!report) return <JsonSection title="Daily Report" content={null} />
  return <GridSections sections={[['Summary', { summary: report.summary }], ['Wins', report.wins], ['Risks', report.risks], ['Recommendations', report.recommendations], ['Next Actions', report.nextActions]]} />
}

function GridSections({ sections }) {
  return <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, minmax(0,1fr))', gap: '1rem' }}>{sections.map(([title, content]) => <JsonSection key={title} title={title} content={content} />)}</div>
}

function JsonSection({ title, content }) {
  return <section style={panel}><h2 style={h2}>{title}</h2>{content ? <pre style={pre}>{JSON.stringify(content, null, 2)}</pre> : <p style={muted}>Generate a growth plan to populate this section.</p>}</section>
}

function Field({ label, children }) {
  return <label style={{ display: 'block' }}><span style={{ display: 'block', color: dark.sub, fontSize: '0.78rem', marginBottom: 5, fontWeight: 700 }}>{label}</span>{children}</label>
}

function Stat({ label, value, icon: Icon }) {
  return <div style={panel}><div style={{ display: 'flex', justifyContent: 'space-between', color: dark.sub, fontSize: '0.78rem' }}><span>{label}</span><Icon size={16} color={dark.accent} /></div><div style={{ color: dark.text, fontSize: '1.7rem', fontWeight: 800, marginTop: 8 }}>{value}</div></div>
}

function ListItem({ children }) {
  return <div style={{ color: dark.sub, padding: '0.45rem 0', borderBottom: `1px solid ${dark.border}` }}>{children}</div>
}

function Empty() {
  return <div style={panel}><h2 style={h2}>No Client Workspace Yet</h2><p style={muted}>Add the local dentist demo client using the URL intake form.</p></div>
}

const panel = { background: dark.card, border: `1px solid ${dark.border}`, borderRadius: 12, padding: '1rem' }
const input = { width: '100%', background: dark.bg, border: `1px solid ${dark.border}`, borderRadius: 8, padding: '0.7rem 0.8rem', color: dark.text, outline: 'none' }
const primaryButton = { background: dark.accent, color: 'white', border: 'none', borderRadius: 8, padding: '0.7rem 1rem', fontWeight: 800, cursor: 'pointer' }
const smallButton = { background: dark.bg, color: dark.text, border: `1px solid ${dark.border}`, borderRadius: 8, padding: '0.45rem 0.65rem', fontWeight: 800, cursor: 'pointer' }
const h2 = { fontSize: '1rem', fontWeight: 800, marginBottom: 8 }
const muted = { color: dark.muted, fontSize: '0.9rem' }
const pre = { whiteSpace: 'pre-wrap', wordBreak: 'break-word', background: dark.bg, border: `1px solid ${dark.border}`, borderRadius: 8, padding: '0.8rem', color: dark.sub, fontSize: '0.78rem', lineHeight: 1.5, maxHeight: 520, overflow: 'auto' }
