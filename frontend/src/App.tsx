import { useEffect, useState } from 'react'
import { ArrowRight, CheckCircle2, Siren, FileText, LayoutDashboard, Menu, Monitor,
  RefreshCw, RotateCcw, ShieldAlert, Smartphone, Sparkles, Tablet, Server, Headset, Timer, Boxes, X, Zap } from 'lucide-react'
import { useWorkspace, screenType } from './stores/workspaceStore'
import { ComponentRenderer } from './engine/ComponentRenderer'
import type { Intent, Urgency } from './types/workspace'
import { words } from './utils/format'
import './App.css'

const pages = [
  ['Overview', 'GENERAL_OVERVIEW', 'Show IT operations overview', LayoutDashboard],
  ['Incidents', 'INCIDENT_ANALYSIS', 'Investigate critical incidents', Siren],
  ['Infrastructure', 'INFRASTRUCTURE_MONITORING', 'Check server performance', Server],
  ['Service desk', 'TICKET_ANALYSIS', 'Show pending tickets', Headset],
  ['Security', 'SECURITY_ANALYSIS', 'Find suspicious logins', ShieldAlert],
  ['SLA & performance', 'SLA_ANALYSIS', 'Analyze SLA breaches', Timer],
  ['Assets', 'ASSET_MANAGEMENT', 'Show IT asset inventory', Boxes],
  ['Reports', 'REPORT_GENERATION', 'Generate an IT report', FileText],
] as const
const reports = [
  ['incidents', 'Incidents'], ['tickets', 'Support tickets'], ['infrastructure', 'Latest host readings'],
  ['security', 'Security alerts'], ['sla', 'SLA outcomes'], ['assets', 'Asset register'],
] as const
const devices = [['desktop', Monitor], ['tablet', Tablet], ['mobile', Smartphone]] as const
const update = useWorkspace.setState

function Controls() {
  const { current, days, threshold, period, revision, dataset } = useWorkspace()
  const controls = current?.layout?.controls ?? []
  return <div className="row filters">
    {controls.includes('export') && <label>Dataset
      <select value={dataset} onChange={e => update({ dataset: e.target.value })}>
        {reports.map(([key, title]) => <option key={key} value={key}>{title}</option>)}
      </select>
    </label>}
    {controls.includes('date_range') && !(controls.includes('export') && ['assets', 'infrastructure'].includes(dataset)) &&
    <label>Date range
      <select value={days} onChange={e => update({ days: Number(e.target.value) })}>
        {[0, 1, 7, 30, 90].map(n => <option value={n} key={n}>
          {n ? n === 1 ? 'Latest day' : 'Last ' + n + ' days' : 'All time'}
        </option>)}
      </select>
    </label>}
    {controls.includes('period') && <label>Group by
      <select value={period} onChange={e => update({ period: e.target.value === 'day' ? 'day' : 'month' })}>
        <option value="day">Daily</option><option value="month">Monthly</option>
      </select>
    </label>}
    {controls.includes('risk_threshold') && <label>Risk score
      <select value={threshold} onChange={e => update({ threshold: Number(e.target.value) })}>
        {[70, 80, 85, 90, 95].map(n => <option key={n} value={n}>≥ {n}</option>)}
      </select>
    </label>}
    <button aria-label="Refresh data" title="Refresh data" onClick={() => update({ revision: revision + 1 })}><RefreshCw /></button>
  </div>
}

function App() {
  const state = useWorkspace()
  const { current, pending, draft, busy, open, error, device, urgency, feedback, reflow } = state
  const layout = current?.layout
  const [menu, setMenu] = useState(false)
  useEffect(() => {
    if (!useWorkspace.getState().current && !useWorkspace.getState().busy) void open(pages[0][2])
    let timer: number
    const resize = () => {
      clearTimeout(timer)
      timer = window.setTimeout(() => {
        const s = useWorkspace.getState()
        if (s.device === 'auto' && s.current && !s.busy && s.current.layout?.device_type !== screenType()) void s.reflow()
      }, 180)
    }
    const escape = (e: KeyboardEvent) => { if (e.key === 'Escape') setMenu(false) }
    window.addEventListener('resize', resize)
    window.addEventListener('keydown', escape)
    return () => {
      window.removeEventListener('resize', resize)
      window.removeEventListener('keydown', escape)
      clearTimeout(timer)
    }
  }, [open])
  function go(id: string) {
    setMenu(false)
    const card = document.getElementById(id)
    card?.focus({ preventScroll: true })
    card?.scrollIntoView({ behavior: window.matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth' })
  }
  function choose(intent: Intent, text: string) {
    setMenu(false)
    void open(text, intent)
  }

  return <>
    {menu && <button className="overlay" aria-label="Dismiss navigation" onClick={() => setMenu(false)} />}
    <aside className={menu ? 'shown' : ''}>
      <div className="row brand"><img width="38" src="/favicon.svg" alt="" />
        <div><strong>MorphIQ</strong><p>Adaptive Intelligence</p></div>
        <button className="toggle" aria-label="Close navigation" onClick={() => setMenu(false)}><X /></button>
      </div>
      <nav aria-label="Workspaces">
        <h4>Workspaces</h4>
        {pages.map(([name, intent, text, Icon]) => <button key={intent} disabled={busy}
          aria-current={layout?.intent === intent ? 'page' : undefined} onClick={() => choose(intent, text)}>
          <Icon />{name}</button>)}
      </nav>
      {layout && <nav aria-label="On this page">
        <h4>On this page</h4>
        {layout.navigation.map(n => <button key={n.target} onClick={() => go(n.target)}><ArrowRight />{n.label}</button>)}
      </nav>}
      <div className="side-bottom">
        <button disabled={busy || !current} onClick={() => {
          if (window.confirm('Reset all dashboard ranking preferences for the demo user?')) void feedback()
        }}><RotateCcw />Reset preferences</button>
        <p>IT Operations · Demo {current && '· ' + current.prediction.model_version.toUpperCase()}</p>
      </div>
    </aside>
    <main>
      <div className="row top">
        <button className="toggle" aria-label="Open navigation" onClick={() => setMenu(true)}><Menu /></button>
        <div><h1>MorphIQ Dashboard</h1><p className="snapshot">IT Operations · Synthetic snapshot · 23 Dec 2026</p></div>
        <div className="row modes" aria-label="Layout mode">
          <button disabled={busy} aria-pressed={device === 'auto'} onClick={() => { update({ device: 'auto' }); void reflow() }}>Auto</button>
          {devices.map(([mode, Icon]) => <button key={mode} disabled={busy} title={words(mode)}
            aria-label={words(mode)} aria-pressed={device === mode}
            onClick={() => { update({ device: mode }); void reflow() }}><Icon /></button>)}
        </div>
      </div>
      <form className="panel command" onSubmit={e => { e.preventDefault(); void open(draft) }}>
        <div className="row"><Sparkles /><label htmlFor="objective">What would you like to do?</label></div>
        <div className="row entry">
          <input id="objective" disabled={busy} autoComplete="off" value={draft} maxLength={500}
            onChange={e => update({ draft: e.target.value, pending: '', error: '', message: '' })}
            placeholder="Describe your IT operations objective…" />
          <button className="primary" disabled={busy}>{busy ? 'Adapting…' : 'Adapt Workspace'}<ArrowRight /></button>
        </div>
        <div className="row suggestions">
          {pages.slice(1, 5).map(([, intent, text]) => <button key={intent} type="button" disabled={busy}
            onClick={() => open(text)}>{text}</button>)}
          <label><Zap />Urgency<select value={urgency} disabled={busy}
            onChange={e => { update({ urgency: e.target.value as Urgency }); void reflow() }}>
            <option value="normal">Normal</option><option value="high">High priority</option>
          </select></label>
        </div>
      </form>
      {error && <div role="alert" className="panel warning">{error}</div>}
      {pending && <div className="panel warning">
        <strong>Which workspace did you mean?</strong> Choose one to continue. Your current dashboard stays open.
        <div className="row">{pages.map(([name, intent]) =>
          <button disabled={busy} key={intent} onClick={() => choose(intent, pending)}>{name}</button>)}</div>
      </div>}
      {layout && current && <>
        <div className="row decision" aria-live="polite">
          <CheckCircle2 /><strong>{words(layout.intent)}</strong>
          {current.selection_source === 'manual' ? <span>Manually selected</span> :
            <span>ML prediction · {(current.prediction.confidence * 100).toFixed(2)}% confidence</span>}
          <span className="counter">{words(layout.device_type)} · {layout.components.length} active · {layout.hidden_components.length} hidden</span>
        </div>
        <div className="row headline">
          <div><h2>{layout.title}</h2><p>{layout.description}</p></div>
          <Controls />
        </div>
        <div className="row steps">
          {layout.navigation.map((n, i) => <button key={n.target} onClick={() => go(n.target)}>
            <b>{i + 1}</b>{layout.workflow[i]}</button>)}
        </div>
        <div className={'cards ' + layout.density} style={{ fontSize: layout.font_scale + 'rem' }}>
          {layout.components.map(item => <ComponentRenderer key={item.id} item={item} />)}
        </div>
      </>}
      {state.message && <div className="toast row" role="status">{state.message}
        <button onClick={() => update({ message: '' })} aria-label="Dismiss notification"><X /></button></div>}
    </main>
  </>
}
export default App
