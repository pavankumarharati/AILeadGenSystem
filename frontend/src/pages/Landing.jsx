import { Link } from 'react-router-dom'
import { ArrowRight, Bot, CalendarCheck, Check, FileSearch, Globe2, MessageSquare, Star, TrendingUp, Zap } from 'lucide-react'

const pillars = [
  { icon: Globe2, title: 'AI Website', text: 'Fast local website, service pages, lead capture, reviews, click-to-call, and conversion paths.' },
  { icon: MessageSquare, title: 'AI Reception', text: 'Capture inquiries, answer common questions, follow up fast, and route booking opportunities.' },
  { icon: TrendingUp, title: 'AI Growth', text: 'Improve Google and AI search visibility, content, reviews, follow-ups, and weekly reporting.' },
]

const team = [
  ['AI SEO Specialist', 'Google, AI search, voice search, video search, local search.'],
  ['AI Receptionist', 'Lead capture, reminders, appointment requests, and instant follow-up.'],
  ['AI Content Creator', 'Social posts, short-video ideas, blogs, Google posts, and FAQs.'],
  ['AI Reputation Manager', 'Review requests, review responses, trust-building actions.'],
  ['AI Ads Specialist', 'Google Ads, Meta campaigns, retargeting, and continuous improvement.'],
  ['AI Analytics Manager', 'Daily signals, weekly reports, risks, opportunities, and next actions.'],
]

const process = [
  ['Week 1', 'We audit your website, Google profile, competitors, reviews, social presence, and missed lead paths.'],
  ['Week 2', 'Your website, lead capture, follow-up, review, content, and local SEO actions start going live.'],
  ['Week 3+', 'You get a dashboard and weekly growth actions focused on leads, appointments, reviews, rankings, and revenue signals.'],
]

export default function Landing() {
  return (
    <div style={{ minHeight: '100vh', background: '#080812', color: '#f1f5f9' }}>
      <nav style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', padding: '1rem 2rem', borderBottom: '1px solid #1a1a35', background: 'rgba(8,8,18,0.94)', position: 'sticky', top: 0, zIndex: 20 }}>
        <div style={{ display: 'flex', gap: 10, alignItems: 'center' }}>
          <div style={{ width: 32, height: 32, borderRadius: 8, background: '#6366f1', display: 'grid', placeItems: 'center' }}><Zap size={18} /></div>
          <strong>WebCrew AI</strong>
        </div>
        <div style={{ display: 'flex', gap: 10 }}>
          <Link to="/login" style={ghost}>Log in</Link>
          <Link to="/register" style={primary}>Get Free Audit</Link>
        </div>
      </nav>

      <main>
        <section style={{ maxWidth: 1120, margin: '0 auto', padding: '5rem 2rem 3rem', display: 'grid', gridTemplateColumns: '1.15fr 0.85fr', gap: '2rem', alignItems: 'center' }}>
          <div>
            <div style={eyebrow}><FileSearch size={14} /> Free Growth Audit for Local Businesses</div>
            <h1 style={{ fontSize: 'clamp(2.6rem,6vw,5rem)', lineHeight: 1.02, fontWeight: 950, margin: '1rem 0 1.2rem' }}>
              Stop Losing Customers While You Sleep
            </h1>
            <p style={{ color: '#cbd5e1', fontSize: '1.18rem', lineHeight: 1.65, maxWidth: 680 }}>
              WebCrew AI builds your website, answers and follows up with customers, and runs daily growth systems that bring more leads, appointments, reviews, and visibility.
            </p>
            <p style={{ color: '#94a3b8', lineHeight: 1.7, maxWidth: 650, marginTop: 12 }}>
              No waitlist. No survey. We start with a free audit showing missed leads, competitor gaps, and the fastest opportunities to grow.
            </p>
            <div style={{ display: 'flex', gap: 12, flexWrap: 'wrap', marginTop: '1.6rem' }}>
              <Link to="/register" style={{ ...primary, padding: '0.9rem 1.25rem' }}>Get My Free AI Growth Audit <ArrowRight size={18} /></Link>
              <a href="#how" style={{ ...ghost, padding: '0.9rem 1.25rem' }}>See How It Works</a>
            </div>
          </div>
          <div style={{ background: '#111128', border: '1px solid #25254a', borderRadius: 12, padding: '1.2rem' }}>
            <h2 style={{ fontSize: '1.1rem', fontWeight: 900, marginBottom: 12 }}>Your AI Growth Team works 24/7</h2>
            {['Answers customer inquiries', 'Follows up missed leads', 'Improves Google and AI search visibility', 'Creates content ideas', 'Requests reviews', 'Sends weekly growth reports'].map(item => (
              <div key={item} style={checkRow}><Check size={16} color="#4ade80" />{item}</div>
            ))}
          </div>
        </section>

        <section style={{ maxWidth: 1120, margin: '0 auto', padding: '1rem 2rem 3rem', display: 'grid', gridTemplateColumns: 'repeat(3,minmax(0,1fr))', gap: '1rem' }}>
          {pillars.map(({ icon: Icon, title, text }) => (
            <div key={title} style={card}>
              <Icon size={24} color="#818cf8" />
              <h3 style={cardTitle}>{title}</h3>
              <p style={cardText}>{text}</p>
            </div>
          ))}
        </section>

        <section id="how" style={{ maxWidth: 1120, margin: '0 auto', padding: '3rem 2rem' }}>
          <h2 style={sectionTitle}>What Happens When You Join WebCrew AI?</h2>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,minmax(0,1fr))', gap: '1rem', marginTop: '1.4rem' }}>
            {process.map(([week, text]) => <div key={week} style={card}><div style={{ color: '#818cf8', fontWeight: 900 }}>{week}</div><p style={cardText}>{text}</p></div>)}
          </div>
        </section>

        <section style={{ maxWidth: 1120, margin: '0 auto', padding: '2rem' }}>
          <h2 style={sectionTitle}>Meet Your AI Growth Team</h2>
          <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3,minmax(0,1fr))', gap: '1rem', marginTop: '1.4rem' }}>
            {team.map(([title, text]) => <div key={title} style={card}><Bot size={20} color="#818cf8" /><h3 style={cardTitle}>{title}</h3><p style={cardText}>{text}</p></div>)}
          </div>
        </section>

        <section style={{ maxWidth: 900, margin: '0 auto', padding: '3rem 2rem 5rem', textAlign: 'center' }}>
          <div style={{ ...card, padding: '2rem' }}>
            <Star size={28} color="#f59e0b" />
            <h2 style={{ fontSize: '2rem', fontWeight: 950, margin: '0.8rem 0' }}>Ready to Put AI to Work for Your Business?</h2>
            <p style={{ color: '#cbd5e1', lineHeight: 1.7, maxWidth: 680, margin: '0 auto 1.4rem' }}>
              Get your free AI Growth Audit and discover how many leads you may be missing, why competitors outrank you, and what can be automated immediately.
            </p>
            <Link to="/register" style={{ ...primary, padding: '0.9rem 1.25rem' }}><CalendarCheck size={18} /> Claim My Free AI Growth Audit</Link>
          </div>
        </section>
      </main>
    </div>
  )
}

const primary = { display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 8, background: '#6366f1', color: 'white', border: 'none', borderRadius: 8, padding: '0.62rem 1rem', textDecoration: 'none', fontWeight: 850 }
const ghost = { display: 'inline-flex', alignItems: 'center', justifyContent: 'center', gap: 8, background: 'transparent', border: '1px solid #2a2a4a', color: '#cbd5e1', borderRadius: 8, padding: '0.62rem 1rem', textDecoration: 'none', fontWeight: 800 }
const eyebrow = { display: 'inline-flex', alignItems: 'center', gap: 8, color: '#c7d2fe', background: 'rgba(99,102,241,0.12)', border: '1px solid rgba(99,102,241,0.28)', borderRadius: 999, padding: '0.32rem 0.8rem', fontSize: '0.84rem', fontWeight: 850 }
const card = { background: '#111128', border: '1px solid #1a1a35', borderRadius: 12, padding: '1.15rem' }
const cardTitle = { marginTop: 12, marginBottom: 8, fontWeight: 900, fontSize: '1rem' }
const cardText = { color: '#94a3b8', lineHeight: 1.6, fontSize: '0.92rem' }
const checkRow = { display: 'flex', gap: 8, alignItems: 'center', color: '#cbd5e1', padding: '0.55rem 0', borderBottom: '1px solid #1a1a35' }
const sectionTitle = { fontSize: 'clamp(1.6rem,3vw,2.2rem)', fontWeight: 950, textAlign: 'center' }
