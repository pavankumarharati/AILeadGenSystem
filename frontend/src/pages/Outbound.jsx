import { useEffect, useMemo, useState } from 'react'
import { FileSearch, Mail, Plus, Send, Users } from 'lucide-react'
import api from '../api'

const dark = { bg: '#0a0a1a', card: '#111128', border: '#1a1a35', text: '#f1f5f9', sub: '#94a3b8', muted: '#64748b', accent: '#6366f1', green: '#4ade80', amber: '#f59e0b' }
const starter = { businessName: 'Austin Smile Studio', websiteUrl: 'austinsmilestudio.com', industry: 'dentist', location: 'Austin, TX', contactName: '', email: '', phone: '' }
const statusOptions = ['identified', 'audited', 'drafted', 'contacted', 'replied', 'booked', 'won', 'lost']

export default function Outbound() {
  const [data, setData] = useState(null)
  const [form, setForm] = useState(starter)
  const [selectedId, setSelectedId] = useState('')
  const [busy, setBusy] = useState(false)
  const [err, setErr] = useState('')

  async function load() {
    const res = await api.get('/outbound')
    setData(res.data)
    if (!selectedId && res.data.prospects?.[0]) setSelectedId(res.data.prospects[0].id)
  }

  useEffect(() => {
    let alive = true
    // eslint-disable-next-line react-hooks/set-state-in-effect
    load().catch(e => alive && setErr(e.response?.data?.detail || 'Failed to load outbound engine'))
    return () => { alive = false }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  const prospect = useMemo(() => data?.prospects?.find(p => p.id === selectedId) || data?.prospects?.[0], [data, selectedId])
  const audits = useMemo(() => (data?.audits || []).filter(a => a.prospectId === prospect?.id), [data, prospect])
  const drafts = useMemo(() => (data?.outreachDrafts || []).filter(d => d.prospectId === prospect?.id), [data, prospect])
  const audit = audits[0]
  const draft = drafts[0]

  async function run(action, fallback) {
    setBusy(true)
    setErr('')
    try {
      await action()
    } catch (e) {
      setErr(e.response?.data?.detail || fallback)
    } finally {
      setBusy(false)
    }
  }

  function addProspect(e) {
    e.preventDefault()
    run(async () => {
      const res = await api.post('/outbound/prospects', form)
      setSelectedId(res.data.id)
      await load()
    }, 'Could not add prospect')
  }

  function generateAudit() {
    if (!prospect) return
    run(async () => {
      const res = await api.post(`/outbound/prospects/${prospect.id}/audit`)
      setData(res.data)
    }, 'Could not generate audit')
  }

  function generateDraft() {
    if (!prospect) return
    run(async () => {
      const res = await api.post(`/outbound/prospects/${prospect.id}/outreach-draft`)
      setData(res.data)
    }, 'Could not generate outreach draft')
  }

  function updateStatus(status) {
    if (!prospect) return
    run(async () => {
      const res = await api.patch(`/outbound/prospects/${prospect.id}`, { status })
      setData(res.data)
    }, 'Could not update status')
  }

  return (
    <div style={{ color: dark.text }}>
      <div style={{ display: 'flex', justifyContent: 'space-between', gap: '1rem', alignItems: 'flex-start', marginBottom: '1.5rem' }}>
        <div>
          <h1 style={{ fontSize: '1.75rem', fontWeight: 850 }}>Outbound Audit Engine</h1>
          <p style={muted}>Build the first-10-client pipeline: prospects, free audits, outreach drafts, and CRM status.</p>
        </div>
        <div style={{ display: 'flex', gap: 8 }}>
          <button onClick={generateAudit} disabled={!prospect || busy} style={primary}><FileSearch size={16} /> Generate Audit</button>
          <button onClick={generateDraft} disabled={!prospect || busy} style={ghost}><Mail size={16} /> Draft Outreach</button>
        </div>
      </div>

      {err && <div style={{ background: '#2d0505', border: '1px solid #7f1d1d', color: '#f87171', borderRadius: 8, padding: '0.8rem', marginBottom: '1rem' }}>{err}</div>}

      <div style={{ display: 'grid', gridTemplateColumns: '340px 1fr', gap: '1rem' }}>
        <aside style={panel}>
          <form onSubmit={addProspect} style={{ display: 'grid', gap: 9, marginBottom: '1rem' }}>
            <h2 style={h2}>Add Prospect</h2>
            {[
              ['Business', 'businessName'], ['Website', 'websiteUrl'], ['Industry', 'industry'], ['Location', 'location'], ['Contact', 'contactName'], ['Email', 'email'],
            ].map(([label, key]) => <Field key={key} label={label}><input value={form[key]} onChange={e => setForm(f => ({ ...f, [key]: e.target.value }))} style={input} /></Field>)}
            <button type="submit" disabled={busy} style={primary}><Plus size={16} /> Add</button>
          </form>

          <div style={{ display: 'flex', alignItems: 'center', gap: 8, color: dark.sub, marginBottom: 8 }}><Users size={15} /> {(data?.stats?.prospects || 0)} prospects</div>
          {(data?.prospects || []).map(p => (
            <button key={p.id} onClick={() => setSelectedId(p.id)} style={{ width: '100%', textAlign: 'left', background: selectedId === p.id ? 'rgba(99,102,241,0.13)' : dark.bg, border: `1px solid ${selectedId === p.id ? dark.accent : dark.border}`, borderRadius: 8, color: dark.text, padding: '0.7rem', marginBottom: 8, cursor: 'pointer' }}>
              <div style={{ fontWeight: 800 }}>{p.businessName}</div>
              <div style={{ color: dark.muted, fontSize: '0.78rem', marginTop: 3 }}>{p.industry} · {p.location}</div>
              <div style={{ color: p.status === 'won' ? dark.green : dark.amber, fontSize: '0.74rem', marginTop: 5 }}>{p.status} {p.score ? `· ${p.score}/100` : ''}</div>
            </button>
          ))}
        </aside>

        <main style={{ display: 'grid', gap: '1rem' }}>
          {!prospect ? <section style={panel}><h2 style={h2}>No prospects yet</h2><p style={muted}>Add 25 local businesses, generate audits, and start outreach.</p></section> : (
            <>
              <section style={panel}>
                <h2 style={h2}>{prospect.businessName}</h2>
                <p style={muted}>{prospect.websiteUrl} · {prospect.industry} · {prospect.location}</p>
                <div style={{ display: 'flex', gap: 7, flexWrap: 'wrap', marginTop: 12 }}>
                  {statusOptions.map(status => <button key={status} onClick={() => updateStatus(status)} style={{ ...chip, borderColor: prospect.status === status ? dark.accent : dark.border, color: prospect.status === status ? '#c7d2fe' : dark.sub }}>{status}</button>)}
                </div>
              </section>

              <section style={panel}>
                <h2 style={h2}>Growth Audit</h2>
                {audit ? <pre style={pre}>{JSON.stringify(audit.content, null, 2)}</pre> : <p style={muted}>Generate an audit before outreach. This becomes the reason to contact them.</p>}
              </section>

              <section style={panel}>
                <h2 style={h2}>Outreach Draft</h2>
                {draft ? (
                  <div>
                    <div style={{ color: dark.sub, marginBottom: 8 }}><strong style={{ color: dark.text }}>Subject:</strong> {draft.subject}</div>
                    <pre style={pre}>{draft.body}</pre>
                    <button onClick={() => updateStatus('contacted')} style={{ ...primary, marginTop: 10 }}><Send size={16} /> Mark Contacted</button>
                  </div>
                ) : <p style={muted}>Draft a short, audit-led email after generating the report.</p>}
              </section>
            </>
          )}
        </main>
      </div>
    </div>
  )
}

function Field({ label, children }) {
  return <label><span style={{ display: 'block', color: dark.sub, fontSize: '0.76rem', fontWeight: 800, marginBottom: 4 }}>{label}</span>{children}</label>
}

const panel = { background: dark.card, border: `1px solid ${dark.border}`, borderRadius: 12, padding: '1rem' }
const input = { width: '100%', background: dark.bg, border: `1px solid ${dark.border}`, borderRadius: 8, padding: '0.65rem 0.75rem', color: dark.text, outline: 'none' }
const primary = { display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 8, background: dark.accent, color: 'white', border: 'none', borderRadius: 8, padding: '0.65rem 0.85rem', fontWeight: 800, cursor: 'pointer' }
const ghost = { display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 8, background: dark.bg, color: dark.text, border: `1px solid ${dark.border}`, borderRadius: 8, padding: '0.65rem 0.85rem', fontWeight: 800, cursor: 'pointer' }
const chip = { background: dark.bg, border: `1px solid ${dark.border}`, borderRadius: 999, padding: '0.35rem 0.65rem', fontSize: '0.76rem', fontWeight: 800, cursor: 'pointer' }
const h2 = { fontSize: '1rem', fontWeight: 850, marginBottom: 8 }
const muted = { color: dark.muted, fontSize: '0.9rem', lineHeight: 1.55 }
const pre = { whiteSpace: 'pre-wrap', wordBreak: 'break-word', background: dark.bg, border: `1px solid ${dark.border}`, borderRadius: 8, padding: '0.8rem', color: dark.sub, fontSize: '0.78rem', lineHeight: 1.5, maxHeight: 520, overflow: 'auto' }
